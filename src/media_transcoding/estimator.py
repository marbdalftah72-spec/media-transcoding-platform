from .codecs import get_codec
def estimate_output_bytes(profile,duration_s):
    if profile.format in ("jpg","png","webp","gif"):
        return int((profile.width or 320)*(profile.height or 180)*0.25)
    return int(profile.total_bitrate_kbps*1000/8*max(duration_s,0))
def estimate_time_s(asset,profile,speed_factor=1.0):
    if profile.format in ("jpg","png","webp","gif"): return 0.5
    pixels=(profile.width or asset.width or 640)*(profile.height or asset.height or 360)
    base=asset.duration_s*(pixels/ (1280*720))*0.35
    eff=1.0
    if profile.video_codec:
        eff={"av1":3.0,"h265":2.0,"vp9":2.5}.get(profile.video_codec,1.0)
    return round(base*eff/max(speed_factor,0.01),3)
def estimate_cost_units(asset,profile):
    return round(estimate_time_s(asset,profile)*0.01 + estimate_output_bytes(profile,asset.duration_s)/1e9*0.5,4)
def bitrate_for_resolution(w,h,fps=30):
    return int(w*h*fps*0.1/1000)
def compression_ratio(input_bytes,output_bytes):
    return round(input_bytes/output_bytes,3) if output_bytes else 0.0
def plan_estimate(asset,profile):
    out=estimate_output_bytes(profile,asset.duration_s)
    return {"output_bytes":out,"eta_s":estimate_time_s(asset,profile),
            "cost_units":estimate_cost_units(asset,profile),
            "compression_ratio":compression_ratio(asset.size_bytes,out) if asset.size_bytes else None}
