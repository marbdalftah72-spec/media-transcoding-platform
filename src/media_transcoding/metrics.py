from collections import Counter
class Metrics:
    def __init__(self): self.counters=Counter(); self.events=[]
    def inc(self,name,n=1): self.counters[name]+=n
    def record(self,job_id,kind,message):
        from .models import Event; ev=Event(job_id,kind,message); self.events.append(ev); self.inc(kind); return ev
    def snapshot(self): return {"counters":dict(self.counters),"events":len(self.events)}
    def health(self): return {"status":"ok","counters":dict(self.counters)}
