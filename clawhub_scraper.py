import aiohttp
import asyncio
import os
from tqdm import tqdm

BASE_URL = "https://clawhub.ai/api/v1"

async def fetch_skills(session, cursor=None):
    params = {"limit": 200}
    if cursor:
        params["cursor"] = cursor
    async with session.get(f"{BASE_URL}/skills", params=params) as resp:
        if resp.status != 200:
            raise Exception(f"Failed to fetch skills: {resp.status}")
        data = await resp.json()
        if "items" in data:
            return data["items"], data.get("nextCursor")
        else:
            print("Unexpected data keys:", list(data.keys()))
            return [], None

async def fetch_skill_md(session, slug):
    params = {"path": "SKILL.md"}
    async with session.get(f"{BASE_URL}/skills/{slug}/file", params=params) as resp:
        if resp.status != 200:
            return None
        return await resp.text()

async def main():
    os.makedirs("clawhub_skills", exist_ok=True)
    async with aiohttp.ClientSession() as session:
        all_slugs = set()
        cursor = None
        while True:
            page, cursor = await fetch_skills(session, cursor)
            for item in page:
                all_slugs.add(item["slug"])
            if not cursor:
                break
        print(f"Found {len(all_slugs)} skills")
        for slug in tqdm(all_slugs):
            dir_path = f"clawhub_skills/{slug}"
            file_path = f"{dir_path}/SKILL.md"
            if os.path.exists(file_path):
                continue
            os.makedirs(dir_path, exist_ok=True)
            md_content = await fetch_skill_md(session, slug)
            if md_content:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(md_content)
            await asyncio.sleep(0.1)  # rate limit

if __name__ == "__main__":
    asyncio.run(main())