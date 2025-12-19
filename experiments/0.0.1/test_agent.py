import os
import json
from datetime import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# Load environment variables from .env if present
load_dotenv()

def save_chat_log(messages, session_id):
    """Saves the chat history to a JSON file in chat-logs/ directory."""
    log_dir = os.path.join(os.path.dirname(__file__), "chat-logs")
    os.makedirs(log_dir, exist_ok=True)
    
    filename = f"session_{session_id}.json"
    log_path = os.path.join(log_dir, filename)
    
    # Convert messages to serializable format
    serializable_messages = []
    for m in messages:
        if isinstance(m, SystemMessage):
            role = "system"
        elif isinstance(m, HumanMessage):
            role = "user"
        elif isinstance(m, AIMessage):
            role = "agent"
        else:
            role = "unknown"
        serializable_messages.append({"role": role, "content": m.content})
    
    with open(log_path, "w") as f:
        json.dump(serializable_messages, f, indent=2)
    return log_path

def run_habit_architect():
    # Generate a unique session ID based on timestamp
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. Load the Soul Document
    soul_doc_path = os.path.join(os.path.dirname(__file__), "soul_document_atomic_habits_automated.md")
    if not os.path.exists(soul_doc_path):
        print(f"Error: Soul document not found at {soul_doc_path}")
        return
        
    with open(soul_doc_path, "r") as f:
        soul_document = f.read()

    # 2. Initialize Gemini
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found. Please set it in your environment or a .env file.")
        return

    # Use the model the user preferred
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    # 3. Create the System Message
    system_message = SystemMessage(content=soul_document)

    print(f"--- The Habit Architect is Online (Session: {session_id}) ---")
    print("Type 'exit' to quit.")
    
    chat_history = [system_message]

    try:
        while True:
            user_input = input("\nYou: ")
            if user_input.lower() in ["exit", "quit"]:
                break

            chat_history.append(HumanMessage(content=user_input))
            
            try:
                response = llm.invoke(chat_history)
                print(f"\nHabit Architect: {response.content}")
                chat_history.append(response)
                
                # Update log after each exchange
                save_chat_log(chat_history, session_id)
                
            except Exception as e:
                print(f"\nError during LLM call: {e}")
                break
    except KeyboardInterrupt:
        print("\nSession ended by user.")
    finally:
        log_path = save_chat_log(chat_history, session_id)
        print(f"\n--- Session Logged to: {log_path} ---")

if __name__ == "__main__":
    run_habit_architect()
