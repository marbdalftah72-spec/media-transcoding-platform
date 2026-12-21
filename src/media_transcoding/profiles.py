from dataclasses import dataclass, asdict
from .errors import NotFoundError
@dataclass(frozen=True)
class Profile:
    name:str; format:str; video_codec:str|None; audio_codec:str|None
    width:int|None; height:int|None; video_bitrate_kbps:int; audio_bitrate_kbps:int
    fps:float=30.0; description:str=""
    def to_dict(self): return asdict(self)
    @property
    def total_bitrate_kbps(self): return self.video_bitrate_kbps+self.audio_bitrate_kbps
PROFILES={p.name:p for p in [
 Profile("uhd2160","mp4","h265","aac",3840,2160,16000,192,30,"4K UHD"),
 Profile("fhd1080","mp4","h264","aac",1920,1080,8000,160,30,"Full HD"),
 Profile("hd720","mp4","h264","aac",1280,720,4500,128,30,"HD"),
 Profile("sd480","mp4","h264","aac",854,480,1800,96,30,"SD"),
 Profile("mobile360","mp4","h264","aac",640,360,900,64,30,"Mobile"),
 Profile("webm720","webm","vp9","opus",1280,720,3500,128,30,"WebM HD"),
 Profile("av1_1080","mp4","av1","aac",1920,1080,4500,160,30,"AV1 Full HD"),
 Profile("audio_mp3","mp3",None,"mp3",None,None,0,192,0,"MP3 audio"),
 Profile("audio_aac","aac",None,"aac",None,None,0,128,0,"AAC audio"),
 Profile("podcast","mp3",None,"mp3",None,None,0,96,0,"Podcast"),
 Profile("lossless_flac","flac",None,"flac",None,None,0,900,0,"Lossless"),
 Profile("thumbnail","jpg","jpeg",None,320,180,0,0,0,"Thumbnail"),
 Profile("poster","jpg","jpeg",None,1280,720,0,0,0,"Poster frame"),
 Profile("preview_gif","gif","jpeg",None,480,270,0,0,12,"Animated preview"),
]}
def get_profile(name):
    try: return PROFILES[name]
    except KeyError: raise NotFoundError(f"unknown profile: {name}")
def list_profiles(): return list(PROFILES.values())
def profiles_for_format(fmt): return [p for p in PROFILES.values() if p.format==fmt]
class ProfileRegistry:
    def __init__(self): self._p=dict(PROFILES)
    def register(self,profile): self._p[profile.name]=profile; return profile
    def get(self,name):
        try: return self._p[name]
        except KeyError: raise NotFoundError(f"unknown profile: {name}")
    def list(self): return list(self._p.values())
    def remove(self,name): return self._p.pop(name,None) is not None
