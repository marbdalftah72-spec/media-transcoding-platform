import argparse, json, sys
from .api import TranscodingAPI
def build_parser():
    p=argparse.ArgumentParser(prog="media-transcode",description="Media Transcoding Platform")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("profiles"); sub.add_parser("formats"); sub.add_parser("codecs"); sub.add_parser("demo"); sub.add_parser("health")
    for name in ("plan","submit"):
        s=sub.add_parser(name); s.add_argument("--input",required=True); s.add_argument("--profile",default="hd720")
        s.add_argument("--duration",type=float,default=60); s.add_argument("--width",type=int,default=1920)
        s.add_argument("--height",type=int,default=1080); s.add_argument("--priority",type=int,default=5)
        s.add_argument("--run",action="store_true")
    r=sub.add_parser("report"); r.add_argument("--format",default="markdown",choices=["markdown","json","csv"])
    return p
def main(argv=None):
    args=build_parser().parse_args(argv); api=TranscodingAPI()
    if args.cmd=="profiles": print(json.dumps(api.profiles(),indent=2))
    elif args.cmd=="formats": print(json.dumps(api.formats(),indent=2))
    elif args.cmd=="codecs": print(json.dumps(api.codecs(),indent=2))
    elif args.cmd=="health": print(json.dumps(api.health(),indent=2))
    elif args.cmd in ("plan","submit"):
        kw=dict(duration_s=args.duration,width=args.width,height=args.height)
        if args.cmd=="plan": print(json.dumps(api.plan(args.input,args.profile,**kw),indent=2))
        else:
            job=api.submit(args.input,args.profile,priority=args.priority,**kw)
            if args.run: job=api.run_job(job["id"],b"demo-payload"*100)
            print(json.dumps(job,indent=2))
    elif args.cmd=="demo":
        for prof in ("fhd1080","hd720","audio_mp3","thumbnail"):
            j=api.submit("movie.mp4",prof,duration_s=120,width=1920,height=1080,size_bytes=200_000_000)
            print(api.run_job(j["id"],b"x"*4096)["output_name"],"completed")
        print(api.report("markdown"))
    elif args.cmd=="report": print(api.report(args.format))
    return 0
if __name__=="__main__": sys.exit(main())
