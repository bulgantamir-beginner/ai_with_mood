from datetime import datetime
from collections import deque
from typing import List, Dict, Any


class NPC:
    def __init__(self, name: str, role: str, personality: str, backstory: str):
        self.name = name
        self.role = role
        self.personality = personality
        self.backstory = backstory
        self.state = "idle"
        self.mood = "neutral" 
        self.memory_short = deque(maxlen=10)  
        self.memory_long = []  
        self.quest_stage = 0
    
    def add_memory(self, speaker: str, msg: str):
        entry = {
            "ts": datetime.utcnow().isoformat(),
            "speaker": speaker,
            "msg": msg
        }
        self.memory_short.append(entry)
        if speaker == "player":
            self.memory_long.append(entry)
    
    def context(self) -> Dict[str, Any]:
        return {
            "profile": f"{self.name} the {self.role}",
            "personality": self.personality,
            "backstory": self.backstory,
            "state": self.state,
            "mood": self.mood,
            "quest_stage": self.quest_stage,
            "recent": list(self.memory_short),
            "long_term_count": len(self.memory_long)
        }
    
    def set_state(self, new_state: str):
        self.state = new_state
    
    def set_mood(self, new_mood: str):

        if new_mood in ["friendly", "neutral", "annoyed", "fearful"]:
            self.mood = new_mood
    
    def advance_quest(self):
        self.quest_stage += 1
    
    def reset(self):
        self.state = "idle"
        self.mood = "neutral"
        self.memory_short.clear()
        self.memory_long.clear()
        self.quest_stage = 0