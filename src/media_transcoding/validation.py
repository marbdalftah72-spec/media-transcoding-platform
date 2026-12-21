from dataclasses import dataclass
from .formats import format_for_file, get_format
from .codecs import compatible
from .errors import TranscodingError
@dataclass
class Issue:
    level:str; code:str; message:str
    def to_dict(self): return {"level":self.level,"code":self.code,"message":self.message}
def validate_asset(asset):
    issues=[]
    try: fmt=format_for_file(asset.filename)
    except TranscodingError as e: return [Issue("error","bad_format",str(e))]
    if fmt.kind in ("video","audio") and asset.duration_s<=0:
        issues.append(Issue("error","duration","duration_s must be > 0 for audio/video"))
    if fmt.kind=="video" and (not asset.width or not asset.height):
        issues.append(Issue("warning","dimensions","video dimensions unknown"))
    if asset.width and asset.width%2: issues.append(Issue("warning","odd_width","width is odd; many codecs need even"))
    if asset.height and asset.height%2: issues.append(Issue("warning","odd_height","height is odd; many codecs need even"))
    if asset.size_bytes<0: issues.append(Issue("error","size","size_bytes cannot be negative"))
    if asset.fps and not (1<=asset.fps<=240): issues.append(Issue("warning","fps","unusual fps"))
    return issues
def validate_job(asset,profile):
    issues=validate_asset(asset)
    out=get_format(profile.format)
    if profile.video_codec and not compatible(profile.format,profile.video_codec):
        issues.append(Issue("error","codec_compat",f"{profile.video_codec} not compatible with {profile.format}"))
    if profile.audio_codec and not compatible(profile.format,profile.audio_codec):
        issues.append(Issue("error","codec_compat",f"{profile.audio_codec} not compatible with {profile.format}"))
    if profile.width and asset.width and profile.width>asset.width:
        issues.append(Issue("warning","upscale","output wider than input (upscale)"))
    if out.kind=="audio" and format_for_file(asset.filename).kind=="image":
        issues.append(Issue("error","kind","cannot extract audio from image"))
    return issues
def has_errors(issues): return any(i.level=="error" for i in issues)
def summarize(issues): return {"errors":sum(i.level=="error" for i in issues),"warnings":sum(i.level=="warning" for i in issues)}
