import csv, io, json
from collections import Counter
def summarize(jobs):
    by_status=Counter(j.status.value for j in jobs); by_profile=Counter(j.profile_name for j in jobs)
    total_out=sum((j.result or {}).get("output_bytes",0) for j in jobs)
    done=by_status.get("completed",0)
    return {"total":len(jobs),"by_status":dict(by_status),"by_profile":dict(by_profile),
        "completed":done,"success_rate":round(done/len(jobs),3) if jobs else 0.0,
        "total_output_bytes":total_out}
def to_json(jobs): return json.dumps(summarize(jobs),indent=2)
def to_csv(jobs):
    buf=io.StringIO(); w=csv.writer(buf); w.writerow(["id","input","profile","status","priority","progress","output"])
    for j in jobs: w.writerow([j.id,j.input_asset.filename,j.profile_name,j.status.value,j.priority,j.progress,j.output_name])
    return buf.getvalue()
def to_markdown(jobs):
    s=summarize(jobs); lines=["# Transcoding Report","",f"- Total jobs: {s['total']}",
        f"- Completed: {s['completed']}",f"- Success rate: {s['success_rate']}",
        f"- Output bytes: {s['total_output_bytes']}","","## By status"]
    lines+=[f"- {k}: {v}" for k,v in sorted(s["by_status"].items())]
    lines+=["","## By profile"]+[f"- {k}: {v}" for k,v in sorted(s["by_profile"].items())]
    return "\n".join(lines)+"\n"
