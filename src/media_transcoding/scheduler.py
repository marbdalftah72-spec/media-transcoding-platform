def backoff_delay(attempt,base=1.0,cap=60.0): return min(cap,base*(2**max(0,attempt-1)))
def should_retry(job,max_attempts=3): return job.attempts<max_attempts
class Scheduler:
    def __init__(self,max_attempts=3): self.max_attempts=max_attempts
    def plan(self,jobs):
        return sorted([j for j in jobs if not j.is_terminal],key=lambda j:(-j.priority,j.created_at))
    def retry_delay(self,job): return backoff_delay(job.attempts)
