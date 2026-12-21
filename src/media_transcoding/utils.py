import hashlib, re, time, uuid
def new_id(prefix="job"): return f"{prefix}_{uuid.uuid4().hex[:12]}"
def now_ts(): return time.time()
def checksum(data: bytes) -> str: return hashlib.sha256(data).hexdigest()
def human_bytes(n):
    for u in ["B","KB","MB","GB","TB"]:
        if abs(n)<1024: return f"{n:.1f} {u}"
        n/=1024
    return f"{n:.1f} PB"
def human_duration(s):
    s=int(s); h,r=divmod(s,3600); m,sec=divmod(r,60)
    return f"{h:02d}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"
def slugify(text): return re.sub(r"[^a-z0-9]+","-",text.lower()).strip("-")
def clamp(v,lo,hi): return max(lo,min(hi,v))
def extension_of(name):
    return name.rsplit(".",1)[-1].lower() if "." in name else ""
def stem_of(name):
    base=name.rsplit("/",1)[-1]
    return base.rsplit(".",1)[0] if "." in base else base
