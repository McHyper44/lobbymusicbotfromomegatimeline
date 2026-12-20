import os
import random
import discord
from discord.ext import commands

try:
    import davey
    print(f"DAVEY LOADED: {davey.__version__}", flush=True)
except Exception as e:
    print(f"DAVEY FAILED: {e}", flush=True)

intents = discord.Intents.default()
intents.voice_states = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

SONGS = [
    "song1.mp3",
    "song2.mp3",
    "song3.mp3",
    "song4.mp3",
    "song5.mp3",
    "song6.mp3",
    "song7.mp3",
]

queues = {}

def play_next(guild_id, voice_client):
    if not voice_client or not voice_client.is_connected():
        queues.pop(guild_id, None)
        return

    if not queues.get(guild_id):
        shuffled = SONGS.copy()
        random.shuffle(shuffled)
        queues[guild_id] = shuffled

    next_song = queues[guild_id].pop(0)
    print(f"Playing: {next_song} | Mode: {voice_client.mode}", flush=True)

    raw_source = discord.FFmpegPCMAudio(next_song, options="-vn")
    source = discord.PCMVolumeTransformer(raw_source, volume=0.3)

    voice_client.play(
        source,
        after=lambda err: play_next(guild_id, voice_client) if not err else print(f"Player error: {err}", flush=True)
    )

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}", flush=True)

@bot.event
async def on_voice_state_update(member, before, after):
    if member.bot:
        return

    guild_id = member.guild.id

    if before.channel != after.channel and after.channel is not None:
        channel = after.channel
        voice_client = discord.utils.get(bot.voice_clients, guild=member.guild)
        human_members = [m for m in channel.members if not m.bot]

        if len(human_members) == 1:
            if voice_client is None:
                voice_client = await channel.connect()
            elif voice_client.channel != channel:
                await voice_client.move_to(channel)

            if not voice_client.is_playing():
                queues[guild_id] = []
                play_next(guild_id, voice_client)

        elif len(human_members) >= 2:
            if voice_client and voice_client.channel == channel:
                queues.pop(guild_id, None)
                voice_client.stop()
                await voice_client.disconnect()

    elif before.channel is not None and after.channel != before.channel:
        voice_client = discord.utils.get(bot.voice_clients, guild=member.guild)
        if voice_client and voice_client.channel == before.channel:
            human_members = [m for m in before.channel.members if not m.bot]
            if len(human_members) == 0:
                queues.pop(guild_id, None)
                voice_client.stop()
                await voice_client.disconnect()

TOKEN = os.getenv("DISCORD_TOKEN") or "YOUR_ACTUAL_TOKEN"
bot.run(TOKEN)
