import uuid
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
import json

# Load policy documents (list of paragraphs/sections)
with open("policy_documents.json") as f:
    POLICY_DOCS = json.load(f)

app = FastAPI()
SESSIONS: Dict[str, List[Dict]] = {}

class QARequest(BaseModel):
    session_id: str = None
    question: str

class QAResponse(BaseModel):
    session_id: str
    answer: str
    memory: List[Dict]
    retrieved_context: List[str]

def retrieve_context(question: str, top_k: int = 3) -> List[str]:
    scores = []
    q_words = set(question.lower().split())
    for doc in POLICY_DOCS:
        doc_words = set(doc["text"].lower().split())
        score = len(q_words & doc_words)
        scores.append((score, doc["text"]))
    scores.sort(reverse=True)
    return [text for score, text in scores[:top_k] if score > 0]

def build_prompt(question: str, context: List[str], memory: List[Dict], role: str = "employee") -> str:
    prompt = (
        f"You are a helpful HR assistant answering as a {role}.\n"
        "Use the following policy context to answer the user's question as accurately as possible.\n"
        f"Policy Context:\n{chr(10).join(context) if context else 'N/A'}\n"
        "Conversation History:\n"
        + "\n".join([f"Q: {m['question']} A: {m['answer']}" for m in memory])
        + f"\nUser Question: {question}\n"
        "Answer:"
    )
    return prompt

# Mock LLM response for development
def ollama_chat(prompt: str, model: str = "gemma:2b") -> str:
    return "[MOCK] This is a simulated answer. (LLM not available due to memory limits.)"

@app.post("/policy_qa", response_model=QAResponse)
async def policy_qa(req: QARequest):
    session_id = req.session_id or str(uuid.uuid4())
    memory = SESSIONS.get(session_id, [])
    context = retrieve_context(req.question)
    prompt = build_prompt(req.question, context, memory)
    answer = ollama_chat(prompt)
    memory.append({"question": req.question, "answer": answer})
    SESSIONS[session_id] = memory
    return QAResponse(session_id=session_id, answer=answer, memory=memory, retrieved_context=context)
