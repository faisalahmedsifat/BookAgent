# Soul Agents Discord Bot

This bot embodies "Soul Documents" as agents that you can chat with in Discord.

## Setup

1.  **Configure Environment**:
    Ensure your `../.env` file has:
    ```bash
    DISCORD_BOT_TOKEN=your_token_here
    GOOGLE_API_KEY=your_gemini_key
    ```

2.  **Discord Developer Portal**:
    - Create an Application.
    - Create a Bot.
    - **Enable "Message Content Intent"** under the Bot settings (Required!).
    - Invite the bot with `Read Messages`, `Send Messages`, `Embed Links`, `Read Message History`.

## specific commands
- `!agents`: List available agents.
- `!ask <agent_id> <question>`: Ask a specific agent.
- `!habits <question>`: Quick ask Atomic Habits agent.
- `!war <question>`: Quick ask Art of War agent.
- `!soul <agent_id>`: View soul info.
- `!clear <agent_id>`: Clear memory.
