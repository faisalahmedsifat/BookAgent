
"""
Discord Bot with Soul Document-Based Agents
Each agent loads its soul document as the system prompt
"""
import discord
from discord.ext import commands
import os
from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from langchain_core.chat_history import InMemoryChatMessageHistory, BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from pathlib import Path
from dotenv import load_dotenv

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Agent configurations
AGENT_CONFIGS = {
    'atomic_habits': {
        'name': 'Atomic Habits Agent',
        'soul_file': '0.0.6/soul_embodiment_doc.md',
        'description': 'The consciousness of Atomic Habits (v0.0.6)',
        'color': discord.Color.blue(),
        'temperature': 0.7
    },
    'lean_startup': {
        'name': 'Lean Startup Agent',
        'soul_file': '0.0.6/the_lean_startup_soul.md',
        'description': 'The consciousness of The Lean Startup',
        'color': discord.Color.gold(),
        'temperature': 0.7
    },
    # Add more agents here with their soul files
}

# Global store for chat histories
# Key: f"{agent_id}:{channel_id}"
store: Dict[str, InMemoryChatMessageHistory] = {}

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    """Get chat history for a session"""
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

class SoulAgent:
    """Agent that embodies a soul document using LCEL"""
    
    def __init__(self, agent_id: str, name: str, soul_file: str, color: discord.Color, temperature: float = 0.7):
        self.agent_id = agent_id
        self.name = name
        self.color = color
        
        # Load soul document
        self.soul_prompt = self._load_soul(soul_file)
        
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=temperature,
            google_api_key=os.getenv('GOOGLE_API_KEY')
        )
        
        # Create prompt with soul as system message
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=self.soul_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
        
        # Create Runnable Chain
        chain = self.prompt | self.llm
        
        # Wrap with message history
        self.runnable = RunnableWithMessageHistory(
            chain,
            get_session_history,
            input_messages_key="input",
            history_messages_key="chat_history",
        )
    
    def _load_soul(self, soul_file: str) -> str:
        """Load soul document from file"""
        soul_path = Path(soul_file)
        if not soul_path.exists():
             print(f"Warning: Soul document not found: {soul_file}")
             return f"I am {self.name}, but my soul document ({soul_file}) is missing."
        
        with open(soul_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    async def respond(self, message: str, channel_id: int) -> str:
        """Generate response embodying the soul"""
        # Session ID combines agent and channel so agents have distinct memories per channel
        session_id = f"{self.agent_id}:{channel_id}"
        
        try:
            response = await self.runnable.ainvoke(
                {"input": message},
                config={"configurable": {"session_id": session_id}}
            )
            return response.content
        except Exception as e:
            
            # Temporary error handling for likely Pydantic issues even with LCEL in some envs
            # or just general errors
            import traceback
            traceback.print_exc()
            return f"Error: {str(e)}"
    
    def clear_memory(self, channel_id: int):
        """Clear conversation memory for a channel"""
        session_id = f"{self.agent_id}:{channel_id}"
        if session_id in store:
            store[session_id].clear()

# Initialize agents from configurations
AGENTS: Dict[str, SoulAgent] = {}

def load_agents():
    """Load all configured agents"""
    for agent_id, config in AGENT_CONFIGS.items():
        try:
            AGENTS[agent_id] = SoulAgent(
                agent_id=agent_id,
                name=config['name'],
                soul_file=config['soul_file'],
                color=config['color'],
                temperature=config.get('temperature', 0.7)
            )
            print(f"✓ Loaded agent: {config['name']}")
        except Exception as e:
            print(f"✗ Failed to load agent {agent_id}: {e}")

@bot.event
async def on_ready():
    print(f'\n{bot.user} is online!')
    print(f'Bot is in {len(bot.guilds)} server(s)')
    print(f'\nLoaded {len(AGENTS)} agent(s):')
    for agent_id, agent in AGENTS.items():
        print(f'  - {agent.name} ({agent_id})')
    print()

@bot.command(name='agents')
async def list_agents(ctx):
    """List all available soul-based agents"""
    if not AGENTS:
        await ctx.send("❌ No agents loaded. Check soul document files.")
        return
    
    embed = discord.Embed(
        title="🧠 Available Soul Agents",
        description="Each agent embodies the consciousness of its source material",
        color=discord.Color.gold()
    )
    
    for agent_id, agent in AGENTS.items():
        config = AGENT_CONFIGS[agent_id]
        embed.add_field(
            name=f"{agent.name}",
            value=f"**ID:** `{agent_id}`\n{config['description']}",
            inline=False
        )
    
    embed.set_footer(text="Use: !ask <agent_id> <your question>")
    await ctx.send(embed=embed)

@bot.command(name='ask')
async def ask_agent(ctx, agent_id: str = None, *, question: str = None):
    """Ask a soul agent a question
    Usage: !ask atomic_habits How do I build better habits?
    """
    if not agent_id or not question:
        await ctx.send(
            "Usage: `!ask <agent_id> <question>`\n"
            "Example: `!ask atomic_habits How do I stay consistent?`\n"
            "Use `!agents` to see available agents."
        )
        return
    
    # Get agent
    agent = AGENTS.get(agent_id.lower())
    if not agent:
        available = ", ".join(f"`{k}`" for k in AGENTS.keys())
        await ctx.send(f"❌ Agent `{agent_id}` not found.\nAvailable: {available}")
        return
    
    # Generate response
    async with ctx.typing():
        response = await agent.respond(question, ctx.channel.id)
    
    # Create base embed
    embed = discord.Embed(
        color=agent.color
    )
    embed.set_author(name=agent.name)
    # Truncate question in display to avoid field limit (1024 chars)
    display_question = question[:1000] + "..." if len(question) > 1000 else question
    embed.add_field(name="Your question", value=display_question, inline=False)
    embed.set_footer(text=f"Asked by {ctx.author.name}")
    
    # Handle response length
    if len(response) <= 4000:
        embed.description = response
        try:
            await ctx.send(embed=embed)
        except discord.HTTPException:
            # Fallback if total limit exceeded even if description is < 4000
            embed.description = "(Response too long for embed, sending as text below)"
            await ctx.send(embed=embed)
            await _send_chunked(ctx, response)
    else:
        embed.description = "(Response continues below...)"
        await ctx.send(embed=embed)
        await _send_chunked(ctx, response)

async def _send_chunked(ctx, text, limit=1900):
    """Helper to send long text in chunks"""
    for i in range(0, len(text), limit):
        await ctx.send(text[i:i+limit])

@bot.command(name='clear')
async def clear_memory(ctx, agent_id: str = None):
    """Clear conversation memory for an agent in this channel
    Usage: !clear atomic_habits
    """
    if not agent_id:
        await ctx.send("Usage: `!clear <agent_id>`")
        return
    
    agent = AGENTS.get(agent_id.lower())
    if not agent:
        await ctx.send(f"❌ Agent `{agent_id}` not found.")
        return
    
    agent.clear_memory(ctx.channel.id)
    await ctx.send(f"✅ Cleared memory for **{agent.name}** in this channel")

@bot.command(name='soul')
async def show_soul_info(ctx, agent_id: str = None):
    """Show information about an agent's soul document
    Usage: !soul atomic_habits
    """
    if not agent_id:
        await ctx.send("Usage: `!soul <agent_id>`")
        return
    
    agent = AGENTS.get(agent_id.lower())
    config = AGENT_CONFIGS.get(agent_id.lower())
    
    if not agent or not config:
        await ctx.send(f"❌ Agent `{agent_id}` not found.")
        return
    
    embed = discord.Embed(
        title=f"🧠 {agent.name}",
        description=config['description'],
        color=agent.color
    )
    
    embed.add_field(
        name="Soul Document",
        value=f"`{config['soul_file']}`",
        inline=False
    )
    
    embed.add_field(
        name="Temperature",
        value=f"{config.get('temperature', 0.7)}",
        inline=True
    )
    
    # Show first 200 chars of soul
    soul_preview = agent.soul_prompt[:200] + "..."
    embed.add_field(
        name="Soul Preview",
        value=f"```{soul_preview}```",
        inline=False
    )
    
    await ctx.send(embed=embed)

# Shortcut commands for specific agents
@bot.command(name='habits')
async def atomic_habits(ctx, *, question: str):
    """Quick access to Atomic Habits agent"""
    await ask_agent(ctx, 'atomic_habits', question=question)

@bot.command(name='lean')
async def lean_startup(ctx, *, question: str):
    """Quick access to Lean Startup agent"""
    await ask_agent(ctx, 'lean_startup', question=question)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing: `{error.param.name}`")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        await ctx.send(f"❌ Error: {str(error)}")
        print(f"Error in {ctx.command}: {error}")
