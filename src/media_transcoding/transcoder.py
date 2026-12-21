import json
from .utils import checksum, stem_of
from .estimator import plan_estimate
from .pipeline import build_pipeline
def output_name(asset,profile):
    return f"{stem_of(asset.filename)}_{profile.name}.{profile.format}"
def transcode_bytes(data:bytes,asset,profile):
    """Deterministic simulated transcode: header + sampled payload."""
    header=json.dumps({"profile":profile.name,"format":profile.format,
        "width":profile.width,"height":profile.height,"source":asset.filename},
        sort_keys=True).encode()
    est=plan_estimate(asset,profile)
    target=max(64,min(est["output_bytes"] or 64, 10_000_000))
    payload=data or b"\x00"*1024
    body=(payload*((target//len(payload))+1))[:max(0,target-len(header)-16)]
    out=b"MTX1"+header+b"\n"+body
    return out, {"output_name":output_name(asset,profile),"output_bytes":len(out),
        "checksum":checksum(out),"steps":[s.to_dict() for s in build_pipeline(asset,profile)],
        "estimate":est}
def make_thumbnail(data:bytes,width=320,height=180):
    return b"THUMB"+f"{width}x{height}:".encode()+(data[:1024] if data else b"")
