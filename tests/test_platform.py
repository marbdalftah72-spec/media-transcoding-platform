import sys, pathlib, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from media_transcoding.api import TranscodingAPI
from media_transcoding.formats import get_format, format_for_file, list_formats, is_supported
from media_transcoding.codecs import get_codec, compatible, list_codecs
from media_transcoding.profiles import get_profile, list_profiles, ProfileRegistry, Profile, profiles_for_format
from media_transcoding.models import MediaAsset, Job, JobStatus
from media_transcoding.validation import validate_asset, validate_job, has_errors, summarize as vsum
from media_transcoding.estimator import estimate_output_bytes, estimate_time_s, plan_estimate, compression_ratio, bitrate_for_resolution
from media_transcoding.pipeline import build_pipeline, pipeline_names
from media_transcoding.transcoder import transcode_bytes, output_name, make_thumbnail
from media_transcoding.queueing import JobQueue
from media_transcoding.scheduler import backoff_delay, should_retry, Scheduler
from media_transcoding.storage import InMemoryRepository, JsonRepository, SqliteRepository
from media_transcoding.reporting import summarize, to_csv, to_markdown, to_json
from media_transcoding.metrics import Metrics
from media_transcoding.utils import human_bytes, human_duration, slugify, checksum, clamp, extension_of
from media_transcoding.errors import *
from media_transcoding.config import Config
from media_transcoding.cli import main

def asset(**kw):
    d=dict(filename="movie.mp4",duration_s=120,width=1920,height=1080,size_bytes=200_000_000); d.update(kw); return MediaAsset(**d)

class TestFormats(unittest.TestCase):
    def test_mp4(self): self.assertEqual(get_format("mp4").kind,"video")
    def test_ext_jpeg(self): self.assertEqual(get_format("jpeg").name,"jpg")
    def test_for_file(self): self.assertEqual(format_for_file("a/b.MOV").name,"mov")
    def test_bad(self):
        with self.assertRaises(UnsupportedFormatError): get_format("xyz")
    def test_list_video(self): self.assertTrue(all(f.kind=="video" for f in list_formats("video")))
    def test_supported(self): self.assertTrue(is_supported("x.mp3")); self.assertFalse(is_supported("x.zzz"))
    def test_mime(self): self.assertEqual(get_format("mp3").mime,"audio/mpeg")
class TestCodecs(unittest.TestCase):
    def test_h264(self): self.assertEqual(get_codec("h264").kind,"video")
    def test_bad(self):
        with self.assertRaises(UnsupportedCodecError): get_codec("nope")
    def test_compat(self): self.assertTrue(compatible("mp4","h264")); self.assertFalse(compatible("webm","h264"))
    def test_list_audio(self): self.assertTrue(list_codecs("audio"))
    def test_lossless(self): self.assertTrue(get_codec("flac").lossless)
class TestProfiles(unittest.TestCase):
    def test_hd(self): self.assertEqual(get_profile("hd720").width,1280)
    def test_bad(self):
        with self.assertRaises(NotFoundError): get_profile("nope")
    def test_list(self): self.assertGreaterEqual(len(list_profiles()),10)
    def test_bitrate(self): self.assertEqual(get_profile("hd720").total_bitrate_kbps,4628)
    def test_for_format(self): self.assertTrue(profiles_for_format("mp4"))
    def test_registry(self):
        r=ProfileRegistry(); r.register(Profile("custom","mp4","h264","aac",640,360,800,64))
        self.assertEqual(r.get("custom").width,640); self.assertTrue(r.remove("custom"))
class TestValidation(unittest.TestCase):
    def test_ok(self): self.assertFalse(has_errors(validate_job(asset(),get_profile("hd720"))))
    def test_duration(self): self.assertTrue(has_errors(validate_asset(asset(duration_s=0))))
    def test_odd(self): self.assertTrue(any(i.code=="odd_width" for i in validate_asset(asset(width=1919))))
    def test_upscale(self): self.assertTrue(any(i.code=="upscale" for i in validate_job(asset(width=640,height=360),get_profile("fhd1080"))))
    def test_bad_format(self): self.assertTrue(has_errors(validate_asset(asset(filename="x.zzz"))))
    def test_summary(self): self.assertIn("errors",vsum(validate_asset(asset())))
class TestEstimatorPipeline(unittest.TestCase):
    def test_output_bytes(self): self.assertGreater(estimate_output_bytes(get_profile("hd720"),120),0)
    def test_thumb_bytes(self): self.assertGreater(estimate_output_bytes(get_profile("thumbnail"),0),0)
    def test_eta(self): self.assertGreater(estimate_time_s(asset(),get_profile("hd720")),0)
    def test_plan(self): self.assertIn("cost_units",plan_estimate(asset(),get_profile("hd720")))
    def test_ratio(self): self.assertEqual(compression_ratio(100,50),2.0)
    def test_bitrate_res(self): self.assertGreater(bitrate_for_resolution(1920,1080),0)
    def test_pipeline(self): self.assertIn("scale",pipeline_names(asset(),get_profile("hd720")))
    def test_pipeline_audio(self): self.assertNotIn("encode_video",pipeline_names(asset(),get_profile("audio_mp3")))
class TestTranscoder(unittest.TestCase):
    def test_output_name(self): self.assertEqual(output_name(asset(),get_profile("hd720")),"movie_hd720.mp4")
    def test_bytes(self):
        out,r=transcode_bytes(b"x"*1000,asset(duration_s=2),get_profile("mobile360"))
        self.assertTrue(out.startswith(b"MTX1")); self.assertEqual(r["checksum"],checksum(out))
    def test_thumbnail(self): self.assertTrue(make_thumbnail(b"abc").startswith(b"THUMB"))
class TestQueueScheduler(unittest.TestCase):
    def test_priority(self):
        q=JobQueue(); a=Job(asset(),"hd720",priority=1); b=Job(asset(),"hd720",priority=9)
        q.push(a); q.push(b); self.assertEqual(q.pop().id,b.id); self.assertEqual(len(q),1)
    def test_peek_remove(self):
        q=JobQueue(); a=Job(asset(),"hd720"); q.push(a); self.assertEqual(q.peek().id,a.id); self.assertTrue(q.remove(a.id))
    def test_backoff(self): self.assertEqual(backoff_delay(1),1.0); self.assertEqual(backoff_delay(3),4.0); self.assertLessEqual(backoff_delay(99),60)
    def test_retry(self): self.assertTrue(should_retry(Job(asset(),"hd720")))
    def test_scheduler_plan(self): self.assertEqual(len(Scheduler().plan([Job(asset(),"hd720")])),1)
class TestStorage(unittest.TestCase):
    def test_memory(self):
        r=InMemoryRepository(); j=Job(asset(),"hd720"); r.save(j); self.assertEqual(r.get(j.id).id,j.id); self.assertEqual(r.count(),1)
    def test_memory_missing(self):
        with self.assertRaises(NotFoundError): InMemoryRepository().get("nope")
    def test_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=f"{d}/jobs.json"; r=JsonRepository(p); j=Job(asset(),"hd720"); r.save(j)
            self.assertEqual(JsonRepository(p).get(j.id).profile_name,"hd720")
    def test_sqlite(self):
        r=SqliteRepository(); j=Job(asset(),"hd720"); r.save(j); self.assertEqual(r.count(),1)
        self.assertEqual(r.get(j.id).id,j.id); self.assertTrue(r.delete(j.id))
    def test_job_roundtrip(self):
        j=Job(asset(),"hd720"); self.assertEqual(Job.from_dict(j.to_dict()).id,j.id)
class TestReportingUtils(unittest.TestCase):
    def test_summarize(self):
        api=TranscodingAPI(); j=api.submit("movie.mp4","hd720",duration_s=10,width=1920,height=1080); api.run_job(j["id"])
        s=api.report(); self.assertEqual(s["completed"],1); self.assertEqual(s["success_rate"],1.0)
    def test_csv_md_json(self):
        api=TranscodingAPI(); api.submit("movie.mp4","hd720",duration_s=10,width=1920,height=1080)
        self.assertIn("id,input",api.report("csv")); self.assertIn("# Transcoding",api.report("markdown")); self.assertIn("total",api.report("json"))
    def test_human(self): self.assertIn("KB",human_bytes(2048)); self.assertEqual(human_duration(65),"01:05")
    def test_slug(self): self.assertEqual(slugify("Hello World!"),"hello-world")
    def test_clamp_ext(self): self.assertEqual(clamp(9,0,5),5); self.assertEqual(extension_of("a.MP4"),"mp4")
    def test_metrics(self):
        m=Metrics(); m.inc("x"); self.assertEqual(m.snapshot()["counters"]["x"],1); self.assertEqual(m.health()["status"],"ok")
    def test_config(self): self.assertTrue(Config().validate())
class TestAPI(unittest.TestCase):
    def setUp(self): self.api=TranscodingAPI()
    def test_profiles(self): self.assertGreaterEqual(len(self.api.profiles()),10)
    def test_formats_codecs(self): self.assertTrue(self.api.formats("video")); self.assertTrue(self.api.codecs("audio"))
    def test_plan(self):
        p=self.api.plan("movie.mp4","hd720",duration_s=60,width=1920,height=1080)
        self.assertEqual(p["output_name"],"movie_hd720.mp4"); self.assertTrue(p["steps"])
    def test_submit_run(self):
        j=self.api.submit("movie.mp4","hd720",duration_s=10,width=1920,height=1080)
        r=self.api.run_job(j["id"],b"x"*500); self.assertEqual(r["status"],"completed"); self.assertEqual(r["progress"],1.0)
    def test_submit_invalid(self):
        with self.assertRaises(ValidationError): self.api.submit("movie.mp4","hd720",duration_s=0,width=1920,height=1080)
    def test_cancel(self):
        j=self.api.submit("movie.mp4","hd720",duration_s=10,width=1920,height=1080)
        self.assertEqual(self.api.cancel(j["id"])["status"],"cancelled")
    def test_cancel_terminal(self):
        j=self.api.submit("movie.mp4","hd720",duration_s=10,width=1920,height=1080); self.api.run_job(j["id"])
        with self.assertRaises(JobStateError): self.api.cancel(j["id"])
    def test_run_all(self):
        for p in ("hd720","sd480"): self.api.submit("movie.mp4",p,duration_s=5,width=1920,height=1080)
        self.assertEqual(len(self.api.run_all()),2)
    def test_run_next_empty(self): self.assertIsNone(self.api.run_next())
    def test_list_filter(self):
        self.api.submit("movie.mp4","hd720",duration_s=5,width=1920,height=1080)
        self.assertEqual(len(self.api.list_jobs("queued")),1); self.assertEqual(len(self.api.list_jobs("completed")),0)
    def test_health(self): self.assertEqual(self.api.health()["status"],"ok")
    def test_audio_extract(self):
        j=self.api.submit("song.wav","audio_mp3",duration_s=180); self.assertEqual(self.api.run_job(j["id"])["status"],"completed")
    def test_cli_demo(self): self.assertEqual(main(["demo"]),0)
    def test_cli_profiles(self): self.assertEqual(main(["profiles"]),0)
    def test_cli_plan(self): self.assertEqual(main(["plan","--input","movie.mp4","--profile","hd720"]),0)
if __name__=="__main__": unittest.main()
