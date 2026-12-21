from dataclasses import dataclass
@dataclass
class Config:
    max_attempts:int=3; default_priority:int=5; speed_factor:float=1.0; storage:str="memory"
    def validate(self):
        if self.max_attempts<1: raise ValueError("max_attempts >= 1")
        if not 1<=self.default_priority<=10: raise ValueError("priority 1..10")
        return True
