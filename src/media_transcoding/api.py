from .models import MediaAsset, Job, JobStatus
from .profiles import get_profile, list_profiles, ProfileRegistry
from .formats import list_formats
from .codecs import list_codecs
from .validation import validate_job, has_errors
from .estimator import plan_estimate
from .pipeline import build_pipeline
from .transcoder import transcode_bytes, output_name
from .queueing import JobQueue
from .storage import InMemoryRepository
from .reporting import summarize, to_csv, to_markdown, to_json
from .metrics import Metrics
from .errors import ValidationError, JobStateError
from .utils import now_ts
class TranscodingAPI:
    """API-like facade (in-process)."""
    def __init__(self,repository=None):
        self.repo=repository or InMemoryRepository(); self.queue=JobQueue()
        self.metrics=Metrics(); self.registry=ProfileRegistry()
    def profiles(self): return [p.to_dict() for p in self.registry.list()]
    def formats(self,kind=None): return [{"name":f.name,"kind":f.kind,"mime":f.mime} for f in list_formats(kind)]
    def codecs(self,kind=None): return [{"name":c.name,"kind":c.kind} for c in list_codecs(kind)]
    def plan(self,filename,profile_name,**kw):
        asset=MediaAsset(filename,**kw); profile=self.registry.get(profile_name)
        issues=validate_job(asset,profile)
        return {"asset":asset.to_dict(),"profile":profile.to_dict(),
            "issues":[i.to_dict() for i in issues],"estimate":plan_estimate(asset,profile),
            "steps":[s.to_dict() for s in build_pipeline(asset,profile)],
            "output_name":output_name(asset,profile)}
    def submit(self,filename,profile_name,priority=5,tags=None,**kw):
        asset=MediaAsset(filename,**kw); profile=self.registry.get(profile_name)
        issues=validate_job(asset,profile)
        if has_errors(issues): raise ValidationError("; ".join(i.message for i in issues if i.level=="error"))
        job=Job(asset,profile_name,output_name(asset,profile),priority=priority,tags=tags or [])
        self.repo.save(job); self.queue.push(job); self.metrics.record(job.id,"submitted",filename)
        return job.to_dict()
    def get_job(self,job_id): return self.repo.get(job_id).to_dict()
    def list_jobs(self,status=None): return [j.to_dict() for j in self.repo.list(status)]
    def cancel(self,job_id):
        job=self.repo.get(job_id)
        if job.is_terminal: raise JobStateError("job already terminal")
        job.status=JobStatus.CANCELLED; job.finished_at=now_ts(); self.queue.remove(job_id); self.repo.save(job)
        self.metrics.record(job_id,"cancelled",""); return job.to_dict()
    def run_job(self,job_id,data=b""):
        job=self.repo.get(job_id)
        if job.is_terminal: raise JobStateError("job already terminal")
        self.queue.remove(job_id); profile=self.registry.get(job.profile_name)
        job.status=JobStatus.RUNNING; job.started_at=now_ts(); job.attempts+=1; job.progress=0.5
        try:
            out,result=transcode_bytes(data,job.input_asset,profile)
            job.result=result; job.progress=1.0; job.status=JobStatus.COMPLETED
        except Exception as e:
            job.status=JobStatus.FAILED; job.error=str(e)
        job.finished_at=now_ts(); self.repo.save(job); self.metrics.record(job_id,job.status.value,"")
        return job.to_dict()
    def run_next(self,data=b""):
        job=self.queue.pop()
        return self.run_job(job.id,data) if job else None
    def run_all(self,data=b""):
        results=[]
        while True:
            r=self.run_next(data)
            if r is None: break
            results.append(r)
        return results
    def report(self,fmt="dict"):
        jobs=self.repo.list()
        return {"dict":summarize,"json":to_json,"csv":to_csv,"markdown":to_markdown}[fmt](jobs)
    def health(self): return {**self.metrics.health(),"queued":len(self.queue),"jobs":self.repo.count()}
