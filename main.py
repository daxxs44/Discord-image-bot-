import discord
from discord.ext import commands
import os

# ====== CONFIG ======
IMAGE_ONLY_CHANNEL_ID = 1449263092214005873  # image-only channel ID
LOG_CHANNEL_ID = 1449274221829034035        # log channel ID
TOKEN = os.environ["DISCORD_TOKEN"]

# ====================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

def is_mod(member: discord.Member):
    return (
        member.guild_permissions.administrator
        or member.guild_permissions.manage_messages
        or member.guild_permissions.moderate_members
    )

@bot.event
async def on_ready():
    print(f"Bot online as {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.id != IMAGE_ONLY_CHANNEL_ID:
        return

    # Mods/admins bypass
    if isinstance(message.author, discord.Member) and is_mod(message.author):
        return

    # Check for image attachments
    has_image = any(
        a.content_type and a.content_type.startswith("image/")
        for a in message.attachments
    )

    if not has_image:
        await message.delete()

        log_channel = message.guild.get_channel(LOG_CHANNEL_ID)
        if log_channel:
            await log_channel.send(
                f"🗑️ **Message Deleted**\n"
                f"User: {message.author.mention}\n"
                f"Channel: {message.channel.mention}"
            )

    await bot.process_commands(message)

bot.run(TOKEN)
