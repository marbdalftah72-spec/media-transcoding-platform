from dataclasses import dataclass
from .errors import UnsupportedFormatError
from .utils import extension_of
@dataclass(frozen=True)
class MediaFormat:
    name:str; kind:str; extensions:tuple; mime:str; supports_video:bool; supports_audio:bool; supports_image:bool=False
FORMATS={
 "mp4":MediaFormat("mp4","video",("mp4","m4v"),"video/mp4",True,True),
 "mov":MediaFormat("mov","video",("mov",),"video/quicktime",True,True),
 "mkv":MediaFormat("mkv","video",("mkv",),"video/x-matroska",True,True),
 "webm":MediaFormat("webm","video",("webm",),"video/webm",True,True),
 "mp3":MediaFormat("mp3","audio",("mp3",),"audio/mpeg",False,True),
 "aac":MediaFormat("aac","audio",("aac","m4a"),"audio/aac",False,True),
 "wav":MediaFormat("wav","audio",("wav",),"audio/wav",False,True),
 "flac":MediaFormat("flac","audio",("flac",),"audio/flac",False,True),
 "ogg":MediaFormat("ogg","audio",("ogg",),"audio/ogg",False,True),
 "jpg":MediaFormat("jpg","image",("jpg","jpeg"),"image/jpeg",False,False,True),
 "png":MediaFormat("png","image",("png",),"image/png",False,False,True),
 "webp":MediaFormat("webp","image",("webp",),"image/webp",False,False,True),
 "gif":MediaFormat("gif","image",("gif",),"image/gif",False,False,True),
}
def get_format(name):
    key=name.lower().lstrip(".")
    for f in FORMATS.values():
        if key==f.name or key in f.extensions: return f
    raise UnsupportedFormatError(f"unsupported format: {name}")
def format_for_file(filename): return get_format(extension_of(filename))
def list_formats(kind=None):
    return [f for f in FORMATS.values() if kind is None or f.kind==kind]
def is_supported(filename):
    try: format_for_file(filename); return True
    except UnsupportedFormatError: return False
