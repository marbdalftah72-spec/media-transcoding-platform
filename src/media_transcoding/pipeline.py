from dataclasses import dataclass, asdict
@dataclass
class Step:
    name:str; detail:str; order:int
    def to_dict(self): return asdict(self)
def build_pipeline(asset,profile):
    steps=[Step("probe",f"inspect {asset.filename}",1),Step("decode","decode streams",2)]
    if profile.width and asset.width and (profile.width!=asset.width or profile.height!=asset.height):
        steps.append(Step("scale",f"{asset.width}x{asset.height} -> {profile.width}x{profile.height}",len(steps)+1))
    if profile.video_codec: steps.append(Step("encode_video",profile.video_codec,len(steps)+1))
    if profile.audio_codec: steps.append(Step("encode_audio",profile.audio_codec,len(steps)+1))
    steps.append(Step("mux",f"package as {profile.format}",len(steps)+1))
    steps.append(Step("verify","checksum + probe output",len(steps)+1))
    return steps
def pipeline_names(asset,profile): return [s.name for s in build_pipeline(asset,profile)]
