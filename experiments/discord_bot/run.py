import os
import sys
from dotenv import load_dotenv

# Add the parent directory to sys.path to allow imports from experiments
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from discord_bot.bot import bot, load_agents, AGENTS

def main():
    load_dotenv()
    
    # Load agents
    load_agents()
    
    token = os.getenv('DISCORD_BOT_TOKEN')
    google_key = os.getenv('GOOGLE_API_KEY')
    
    if not token:
        print("❌ Error: DISCORD_BOT_TOKEN not found in environment variables")
        return
        
    if not google_key:
        print("❌ Error: GOOGLE_API_KEY not found in environment variables")
        return
        
    if not AGENTS:
        print("❌ Error: No agents loaded. Check configuration.")
        return

    print(f"Starting bot with {len(AGENTS)} agent(s)...")
    bot.run(token)

if __name__ == "__main__":
    main()
