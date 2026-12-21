from dataclasses import dataclass, field, asdict
from enum import Enum
from .utils import new_id, now_ts
class JobStatus(str,Enum):
    QUEUED="queued"; RUNNING="running"; COMPLETED="completed"; FAILED="failed"; CANCELLED="cancelled"
@dataclass
class MediaAsset:
    filename:str; duration_s:float=0; width:int|None=None; height:int|None=None
    size_bytes:int=0; video_codec:str|None=None; audio_codec:str|None=None; fps:float|None=None
    def to_dict(self): return asdict(self)
    @property
    def megapixels(self): return round((self.width or 0)*(self.height or 0)/1e6,3)
@dataclass
class Job:
    input_asset:MediaAsset; profile_name:str; output_name:str=""
    id:str=field(default_factory=lambda:new_id("job")); status:JobStatus=JobStatus.QUEUED
    priority:int=5; progress:float=0.0; created_at:float=field(default_factory=now_ts)
    started_at:float|None=None; finished_at:float|None=None; attempts:int=0
    error:str|None=None; result:dict|None=None; tags:list=field(default_factory=list)
    def to_dict(self):
        d=asdict(self); d["status"]=self.status.value; return d
    @classmethod
    def from_dict(cls,d):
        d=dict(d); d["input_asset"]=MediaAsset(**d["input_asset"]); d["status"]=JobStatus(d["status"]); return cls(**d)
    @property
    def is_terminal(self): return self.status in (JobStatus.COMPLETED,JobStatus.FAILED,JobStatus.CANCELLED)
    @property
    def runtime_s(self):
        return (self.finished_at-self.started_at) if self.started_at and self.finished_at else None
@dataclass
class Event:
    job_id:str; kind:str; message:str; ts:float=field(default_factory=now_ts)
    def to_dict(self): return asdict(self)
