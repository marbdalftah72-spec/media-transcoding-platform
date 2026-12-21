import heapq, itertools
from .models import JobStatus
from .errors import JobStateError
class JobQueue:
    def __init__(self): self._heap=[]; self._counter=itertools.count(); self._jobs={}
    def push(self,job):
        if job.status!=JobStatus.QUEUED: raise JobStateError("only queued jobs can be enqueued")
        self._jobs[job.id]=job
        heapq.heappush(self._heap,(-job.priority,next(self._counter),job.id)); return job
    def pop(self):
        while self._heap:
            _,_,jid=heapq.heappop(self._heap); job=self._jobs.pop(jid,None)
            if job and job.status==JobStatus.QUEUED: return job
        return None
    def peek(self):
        for _,_,jid in sorted(self._heap):
            if jid in self._jobs: return self._jobs[jid]
        return None
    def remove(self,job_id): return self._jobs.pop(job_id,None) is not None
    def __len__(self): return len(self._jobs)
    def list(self): return sorted(self._jobs.values(),key=lambda j:(-j.priority,j.created_at))
