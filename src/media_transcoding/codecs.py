from dataclasses import dataclass
from .errors import UnsupportedCodecError
@dataclass(frozen=True)
class Codec:
    name:str; kind:str; efficiency:float; lossless:bool=False
CODECS={c.name:c for c in [
 Codec("h264","video",1.0),Codec("h265","video",0.55),Codec("vp9","video",0.6),
 Codec("av1","video",0.45),Codec("mpeg4","video",1.4),
 Codec("aac","audio",1.0),Codec("mp3","audio",1.1),Codec("opus","audio",0.7),
 Codec("flac","audio",3.0,True),Codec("pcm","audio",8.0,True),
 Codec("jpeg","image",1.0),Codec("png","image",2.5,True),Codec("webp","image",0.7),
]}
COMPAT={"mp4":{"h264","h265","av1","aac","mp3"},"mov":{"h264","h265","aac","pcm"},
"mkv":{"h264","h265","vp9","av1","aac","opus","flac"},"webm":{"vp9","av1","opus"},
"mp3":{"mp3"},"aac":{"aac"},"wav":{"pcm"},"flac":{"flac"},"ogg":{"opus"},
"jpg":{"jpeg"},"png":{"png"},"webp":{"webp"},"gif":{"jpeg"}}
def get_codec(name):
    try: return CODECS[name.lower()]
    except KeyError: raise UnsupportedCodecError(f"unsupported codec: {name}")
def compatible(fmt,codec): return codec.lower() in COMPAT.get(fmt.lower(),set())
def list_codecs(kind=None): return [c for c in CODECS.values() if kind is None or c.kind==kind]
