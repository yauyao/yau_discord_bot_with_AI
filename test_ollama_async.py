import aiohttp
import asyncio
import json

OLLAMA_HOST = "http://192.168.0.106:11434"

async def async_generate(prompt):
    """异步生成文本"""
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": "deepseek-r1",
                "prompt": prompt,
                "stream": True
            }
        ) as response:
            async for line in response.content:
                if line:
                    data = json.loads(line)
                    if 'response' in data:
                        print(data['response'], end='', flush=True)
                    if data.get('done', False):
                        print()

async def main():
    print("🚀 异步测试")
    await async_generate("写一首关于编程的诗")

if __name__ == "__main__":
    asyncio.run(main())