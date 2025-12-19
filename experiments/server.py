import os
import uvicorn
import asyncio
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from datetime import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import json

# Load environment variables
load_dotenv()

app = FastAPI(title="Habit Architect API")

# Add CORS Support
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Reusing the logging logic
def save_chat_log(messages, session_id):
    log_dir = os.path.join(os.path.dirname(__file__), "chat-logs")
    os.makedirs(log_dir, exist_ok=True)
    
    filename = f"session_{session_id}.json"
    log_path = os.path.join(log_dir, filename)
    
    serializable_messages = []
    for m in messages:
        if isinstance(m, SystemMessage): role = "system"
        elif isinstance(m, HumanMessage): role = "user"
        elif isinstance(m, AIMessage): role = "agent"
        else: role = "unknown"
        serializable_messages.append({"role": role, "content": m.content})
    
    with open(log_path, "w") as f:
        json.dump(serializable_messages, f, indent=2)

# Agent Map
AGENT_MAP = {
    'atomic_habits': '0.0.6/soul_embodiment_doc.md',
    'lean_startup': '0.0.6/the_lean_startup_soul.md',
    '48_laws': '0.0.6/the_48_laws_of_power_soul.md'
}

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str, agent_id: str = "atomic_habits"):
    await websocket.accept()
    
    # Init LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    
    # Load Soul Document
    soul_filename = AGENT_MAP.get(agent_id, AGENT_MAP['atomic_habits'])
    soul_doc_path = os.path.join(os.path.dirname(__file__), soul_filename)
    
    if not os.path.exists(soul_doc_path):
        print(f"Warning: Soul document not found: {soul_doc_path}")
        await websocket.send_json({"type": "error", "content": f"Soul document not found for {agent_id}"})
        await websocket.close()
        return

    with open(soul_doc_path, "r") as f:
        soul_document = f.read()

    # Initial context
    chat_history = [SystemMessage(content=soul_document)]

    try:
        while True:
            # Wait for message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_text = message_data.get("content", "")
            
            if not user_text:
                continue
                
            # Add user message to history
            chat_history.append(HumanMessage(content=user_text))
            
            # Start streaming response
            full_response = ""
            async for chunk in llm.astream(chat_history):
                content = chunk.content
                full_response += content
                await websocket.send_json({
                    "type": "chunk",
                    "content": content
                })
            
            # After stream completes
            chat_history.append(AIMessage(content=full_response))
            
            # Save log
            save_chat_log(chat_history, session_id)
            
            # Send completion event
            await websocket.send_json({
                "type": "done",
                "content": ""
            })

    except WebSocketDisconnect:
        print(f"Client disconnected from session {session_id}")
    except Exception as e:
        print(f"Error in websocket: {e}")
        await websocket.send_json({"type": "error", "content": str(e)})

# Keeping the legacy /chat for compatibility temporarily
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    session_id: str = None

@app.post("/chat")
async def chat(request: ChatRequest):
    if not os.getenv("GOOGLE_API_KEY"):
        raise HTTPException(status_code=500, detail="GOOGLE_API_KEY not configured")

    soul_doc_path = os.path.join(os.path.dirname(__file__), "soul_document_atomic_habits.md")
    with open(soul_doc_path, "r") as f:
        soul_document = f.read()

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    langchain_messages = [SystemMessage(content=soul_document)]
    for msg in request.messages:
        if msg.role == "user": langchain_messages.append(HumanMessage(content=msg.content))
        elif msg.role == "agent": langchain_messages.append(AIMessage(content=msg.content))

    try:
        response = llm.invoke(langchain_messages)
        content = response.content
        session_id = request.session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        langchain_messages.append(response)
        save_chat_log(langchain_messages, session_id)
        return {"content": content, "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
