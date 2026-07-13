import yaml
import discord
from discord import app_commands
from discord.ext import commands
import httpx

# 讀取 config.yaml
with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

# 從設定檔取值
TOKEN = config["discord"]["bot_token"]
OLLAMA_HOST = config["ollama"]["host"]
OLLAMA_PORT = config["ollama"]["port"]
OLLAMA_URL = f"{OLLAMA_HOST}:{OLLAMA_PORT}"
MODEL = config["ollama"]["model"]

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=config["discord"].get("command_prefix", "!"), intents=intents)

# 分離：純 API 呼叫函數（不要裝飾器）
async def call_deepseek(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=120) as http:
        resp = await http.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": MODEL, "prompt": prompt, "stream": False}
        )
        resp.raise_for_status()
        return resp.json().get("response", "").strip()

# 斜線指令 /ask prompt:
@bot.tree.command(name="ask", description="向本機 DeepSeek (Ollama) 提問")
@app_commands.describe(prompt="請輸入你想問的問題")
async def slash_ask(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer(thinking=True)  # 延遲回應，避免超時
    try:
        answer = await call_deepseek(prompt)
        if answer:
            await interaction.followup.send(answer[:1900])
        else:
            await interaction.followup.send("沒有收到回覆")
    except Exception as e:
        await interaction.followup.send(f"發生錯誤：{e}")

# 傳統前綴指令 !ask
@bot.command()
async def ask(ctx, *, prompt: str):
    async with ctx.typing():  # 顯示打字中狀態
        try:
            answer = await call_deepseek(prompt)
            if answer:
                await ctx.send(answer[:1900])
            else:
                await ctx.send("沒有收到回覆")
        except Exception as e:
            await ctx.send(f"發生錯誤：{e}")

# 啟動時同步斜線指令
@bot.event
async def on_ready():
    # 如果要立即生效，指定你的伺服器 ID
    # guild = discord.Object(id=你的伺服器ID)
    # await bot.tree.sync(guild=guild)
    
    # 全域同步（約1小時後所有伺服器生效）
    await bot.tree.sync()
    print(f"{bot.user} 已上線！")
    print(f"可用指令：/ask prompt:[你的問題] 或 !ask [你的問題]")

bot.run(TOKEN)