import json, sqlite3, pathlib
from .models import Job
from .errors import NotFoundError, StorageError
class InMemoryRepository:
    def __init__(self): self._jobs={}
    def save(self,job): self._jobs[job.id]=job; return job
    def get(self,job_id):
        try: return self._jobs[job_id]
        except KeyError: raise NotFoundError(f"job not found: {job_id}")
    def list(self,status=None):
        return [j for j in self._jobs.values() if status is None or j.status.value==status]
    def delete(self,job_id): return self._jobs.pop(job_id,None) is not None
    def count(self): return len(self._jobs)
class JsonRepository(InMemoryRepository):
    def __init__(self,path): super().__init__(); self.path=pathlib.Path(path); self.load()
    def load(self):
        if self.path.exists():
            for d in json.loads(self.path.read_text() or "[]"):
                job=Job.from_dict(d); self._jobs[job.id]=job
    def flush(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.path.write_text(json.dumps([j.to_dict() for j in self._jobs.values()],indent=2))
    def save(self,job): super().save(job); self.flush(); return job
    def delete(self,job_id):
        ok=super().delete(job_id)
        if ok: self.flush()
        return ok
class SqliteRepository:
    def __init__(self,path=":memory:"):
        self.conn=sqlite3.connect(path)
        self.conn.execute("CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,status TEXT,profile TEXT,payload TEXT)")
        self.conn.commit()
    def save(self,job):
        self.conn.execute("INSERT OR REPLACE INTO jobs VALUES(?,?,?,?)",
            (job.id,job.status.value,job.profile_name,json.dumps(job.to_dict()))); self.conn.commit(); return job
    def get(self,job_id):
        row=self.conn.execute("SELECT payload FROM jobs WHERE id=?",(job_id,)).fetchone()
        if not row: raise NotFoundError(f"job not found: {job_id}")
        return Job.from_dict(json.loads(row[0]))
    def list(self,status=None):
        q="SELECT payload FROM jobs"+(" WHERE status=?" if status else "")
        rows=self.conn.execute(q,(status,) if status else ()).fetchall()
        return [Job.from_dict(json.loads(r[0])) for r in rows]
    def delete(self,job_id):
        cur=self.conn.execute("DELETE FROM jobs WHERE id=?",(job_id,)); self.conn.commit(); return cur.rowcount>0
    def count(self): return self.conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
