from fastapi import FastAPI
from pydantic import BaseModel
from npc import NPC
from dialog import generate_reply

app = FastAPI(
    title="NPC Agent Service",
    description="An interactive NPC with memory, mood, and quest stages",
    version="1.0.0"
)

npc = NPC(
    name="Баяраа",
    role="Хөдөөны малчин",
    personality="ухаалаг, тэвэгтэй, бүрхэвч өндөр сэтгэлсэтгэлийн арга, үйлсээр сургадаг, Монголын уламжлалт соёлыг хадгалдаг, зүйр үг их хэрэглэдэг.",
    backstory="Баяраа 20 жилийн туршид Монголын тал хөдөө мал маллаж ирсэн. Залуудаа дайнд оролцож, олон адал явдал туулсан. Одоо тэрээр амьдралынхаа эцэст ирээдүйд үлдээх сургамжийг түгээхийг хүсдэг. Тэрээр өөрийн амьдралын туршлагаас олж авсан ухаалаг үгсийг ашиглан залуу үеийг сургадаг."
)


class TalkIn(BaseModel):
    msg: str


class SetMoodIn(BaseModel):
    mood: str 


class SetStateIn(BaseModel):
    state: str


@app.post("/talk")
def talk(req: TalkIn):
    npc.add_memory("player", req.msg)
    reply = generate_reply(npc, req.msg)
    npc.add_memory("npc", reply)
    return {
        "npc": npc.name,
        "reply": reply,
        "state": npc.state,
        "mood": npc.mood,
        "quest_stage": npc.quest_stage
    }


@app.get("/state")
def state():
    return npc.context()


@app.post("/reset")
def reset():
    npc.reset()
    return {
        "ok": True,
        "msg": f"{npc.name} has been reset to initial state.",
        "state": npc.context()
    }


@app.post("/mood")
def set_mood(req: SetMoodIn):
    npc.set_mood(req.mood)
    return {
        "ok": True,
        "msg": f"{npc.name} is now {npc.mood}.",
        "mood": npc.mood
    }


@app.post("/state_set")
def set_state(req: SetStateIn):
    npc.set_state(req.state)
    return {
        "ok": True,
        "msg": f"{npc.name} is now {npc.state}.",
        "state": npc.state
    }


@app.post("/quest/advance")
def advance_quest():
    npc.advance_quest()
    return {
        "ok": True,
        "msg": f"{npc.name}'s quest progresses to stage {npc.quest_stage}.",
        "quest_stage": npc.quest_stage
    }


@app.get("/memory")
def get_memory():
    return {
        "npc": npc.name,
        "short_term": list(npc.memory_short),
        "long_term_entries": len(npc.memory_long),
        "long_term_sample": npc.memory_long[-5:] if npc.memory_long else []
    }


@app.get("/")
def root():
    return {
        "service": "NPC Agent",
        "name": npc.name,
        "role": npc.role,
        "endpoints": {
            "POST /talk": "Converse with NPC",
            "GET /state": "Get NPC state",
            "GET /memory": "Get memory details",
            "POST /mood": "Set NPC mood",
            "POST /state_set": "Set NPC state",
            "POST /quest/advance": "Advance quest stage",
            "POST /reset": "Reset NPC"
        }
    }


if __name__ == "main":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8110)


#  curl -s -X POST localhost:8111/talk -H 'content-type: application/json' \ -d '{"msg":"сайн ууь баяраа чи юу хийдэг вэ?"}' | jq

# uvicorn Lab9.app:app --reload --port 8111