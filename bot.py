import os
import random
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.voice_states = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Add your MP3 filenames here
SONGS = [
    "song1.mp3",
    "song2.mp3",
    "song3.mp3",
    "song4.mp3",
    "song5.mp3",
    "song6.mp3",
    "song7.mp3",
]

# Stores the active shuffled queue per server
queues = {}

def play_next(guild_id, voice_client):
    # Stop if the bot is no longer connected
    if not voice_client or not voice_client.is_connected():
        queues.pop(guild_id, None)
        return

    # Refill and reshuffle after all songs finish
    if not queues.get(guild_id):
        shuffled = SONGS.copy()
        random.shuffle(shuffled)
        queues[guild_id] = shuffled

    next_song = queues[guild_id].pop(0)
    print(f"Playing test beep (instead of {next_song})", flush=True)

    # TEMPORARY TEST: Plays a 5-second 440Hz beep to verify audio output
    raw_source = discord.FFmpegPCMAudio(
        "sine=frequency=440:duration=5",
        before_options="-f lavfi"
    )
    source = discord.PCMVolumeTransformer(raw_source, volume=0.5)

    # Automatically trigger the next song when this one finishes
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

    # User joined a voice channel
    if before.channel != after.channel and after.channel is not None:
        channel = after.channel
        voice_client = discord.utils.get(bot.voice_clients, guild=member.guild)
        human_members = [m for m in channel.members if not m.bot]

        # CASE 1: First person joined -> Start shuffled playlist loop
        if len(human_members) == 1:
            if voice_client is None:
                voice_client = await channel.connect()
            elif voice_client.channel != channel:
                await voice_client.move_to(channel)

            if not voice_client.is_playing():
                queues[guild_id] = []  # Reset queue so it starts fresh
                play_next(guild_id, voice_client)

        # CASE 2: Second person joined -> Clear queue, stop, and leave
        elif len(human_members) >= 2:
            if voice_client and voice_client.channel == channel:
                queues.pop(guild_id, None)
                voice_client.stop()
                await voice_client.disconnect()

    # User left a voice channel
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
