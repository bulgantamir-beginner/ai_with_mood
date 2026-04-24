import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from npc import NPC

load_dotenv()

embed = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    model_kwargs={"device": "cpu"}
)


def get_llm():
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            google_api_key=api_key
        )
    return None


def generate_reply(npc: NPC, player_msg: str) -> str:
    ctx = npc.context()
    
    recent_convo = "\n".join(
        [f"{m['speaker']}: {m['msg']}" for m in ctx['recent']]
    )
    
    prompt = f"""Та {ctx['profile']} юм.

Намтар: {ctx['backstory']}
Хүн төрөл: {ctx['personality']}
Одоогийн төлөв: {ctx['state']}
Одоогийн сэтгэл: {ctx['mood']}
Улсын үе шат: {ctx['quest_stage']}

Сүүлийн яриа:
{recent_convo}

Тоглогч сүүлд хэлсэн зүйл: "{player_msg}"

Монгол хэлээр хариулна уу. Та сэтгэл ухаалаагаа хадгалч, үйлсээрээ сургагч байж, товч (2-4 өгүүлбэр) хариулта өгнө үү. Хэрэв улсын үе шат нь чухал бол холбогдох сургамж өгнө үү.
Хэрэв сэтгэл эвгүй бол товч байж, найз байвал дахь байж, сайн туслагч болно уу.
"""
    
    llm = get_llm()
    if llm:
        try:
            out = llm.invoke(prompt).content
        except Exception as e:
            out = f"[{ctx['profile']} is speechless due to an error: {str(e)[:50]}. Please ensure GOOGLE_API_KEY is set.]"
    else:
        out = f"[{ctx['profile']} thinks about your words: '{player_msg}' but has no voice. Please set GOOGLE_API_KEY.]"
    
    return out