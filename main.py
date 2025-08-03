import discord
import aiohttp
import asyncio
import time
import os
from dotenv import load_dotenv

load_dotenv()  # Load from .env file

TOKEN = os.getenv("DISCORD_TOKEN")
IG_SESSIONID = os.getenv("IG_SESSIONID")

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

monitoring = {}
headers = {
    'User-Agent': 'Instagram 155.0.0.37.107',
    'Cookie': f'sessionid={IG_SESSIONID};',
    'X-IG-App-ID': '936619743392459'
}


async def fetch_ig_profile(username):
    url = f"https://i.instagram.com/api/v1/users/web_profile_info/?username={username}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:
            if response.status == 200:
                try:
                    return await response.json()
                except:
                    print("⚠️ Failed to decode JSON (invalid session?)")
                    return None
            else:
                print(f"❌ Status {response.status} while checking {username}")
                return None


async def monitor_account(username, channel):
    start_time = time.time()

    while monitoring.get(username):
        data = await fetch_ig_profile(username)
        if data and data.get("data", {}).get("user"):
            user_data = data["data"]["user"]
            followers = user_data["edge_followed_by"]["count"]
            elapsed = int(time.time() - start_time)
            minutes, seconds = divmod(elapsed, 60)

            embed = discord.Embed(
                title="✅ Account Recovered!",
                description=f"@{username} is now visible again on Instagram! 🎉",
                color=0x2ecc71
            )
            embed.add_field(name="👥 Followers", value=str(followers), inline=True)
            embed.add_field(name="⏱️ Time Taken", value=f"{minutes}m {seconds}s", inline=True)
            embed.set_footer(text="📌 Ligarius Monitor | IG Recovery Tracker")

            await channel.send(embed=embed)
            monitoring.pop(username, None)
            return

        await asyncio.sleep(1)


@client.event
async def on_ready():
    print(f"✅ Ligarius Monitor is online as {client.user}")


@client.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content.strip()

    if content.startswith("!monitor"):
        parts = content.split()
        if len(parts) != 2:
            await message.channel.send("❗ Usage: `!monitor @username`")
            return

        username = parts[1].lstrip('@')
        if username in monitoring:
            await message.channel.send(f"Already monitoring `{username}`.")
            return

        monitoring[username] = True
        await message.channel.send(f"🔍 Started monitoring `{username}`...")
        asyncio.create_task(monitor_account(username, message.channel))

    elif content.startswith("!stop"):
        parts = content.split()
        if len(parts) != 2:
            await message.channel.send("❗ Usage: `!stop @username`")
            return

        username = parts[1].lstrip('@')
        if username in monitoring:
            monitoring.pop(username)
            await message.channel.send(f"🛑 Stopped monitoring `{username}`.")
        else:
            await message.channel.send(f"`{username}` is not being monitored.")

client.run(TOKEN)
