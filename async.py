#COVID data(disease.sh)
import requests
import time
import aiohttp
import asyncio
import async_timeout

#  Sync Helper 
def fetch_covid_data_with_retries(url, retries=3, backoff=5):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except (requests.exceptions.RequestException) as e:
            print(f"Attempt {attempt} failed: {e}")
            if attempt < retries:
                print(f"Retrying in {backoff} seconds...")
                time.sleep(backoff)
            else:
                print("All retries failed.")
                return None

#  Sync 100 Countries 
def run_100_sync_requests(countries):
    start = time.time()
    for i, country in enumerate(countries, start=1):
        url = f"https://disease.sh/v3/covid-19/countries/{country}"
        data = fetch_covid_data_with_retries(url)
        if data:
            print(f"{i}. {country}: Cases={data.get('cases')}, Deaths={data.get('deaths')}")
    end = time.time()
    print(f"\nTotal time for 100 sync requests: {end - start:.2f} seconds\n")

# ---------------- Async Helper ----------------
async def fetch_with_retries(session, url, retries=3, backoff=5):
    for attempt in range(1, retries + 1):
        try:
            async with async_timeout.timeout(10):
                async with session.get(url) as response:
                    response.raise_for_status()
                    return await response.json()
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(f"Attempt {attempt} failed: {e}")
            if attempt < retries:
                await asyncio.sleep(backoff)
            else:
                return None

# ---------------- Async 100 Countries ----------------
async def run_100_async_requests(countries):
    start = asyncio.get_event_loop().time()
    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_with_retries(session, f"https://disease.sh/v3/covid-19/countries/{country}")
            for country in countries
        ]
        results = await asyncio.gather(*tasks)

        for i, (country, data) in enumerate(zip(countries, results), start=1):
            if data:
                print(f"{i}. {country}: Cases={data.get('cases')}, Deaths={data.get('deaths')}")
    end = asyncio.get_event_loop().time()
    print(f"\nTotal time for 100 async requests: {end - start:.2f} seconds\n")

# ---------------- Main ----------------
if __name__ == "__main__":
    # Example: Pick 100 countries
    countries = [
        "india", "usa", "brazil", "russia", "france", "uk", "italy", "germany", "spain", "china",
        "japan", "canada", "mexico", "argentina", "colombia", "chile", "peru", "south-africa", "australia", "new-zealand",
        "pakistan", "indonesia", "bangladesh", "iran", "iraq", "turkey", "israel", "saudi-arabia", "uae", "egypt",
        "nigeria", "kenya", "ethiopia", "sudan", "morocco", "algeria", "tunisia", "greece", "poland", "ukraine",
        "sweden", "norway", "finland", "denmark", "iceland", "switzerland", "austria", "belgium", "netherlands", "portugal",
        "thailand", "vietnam", "philippines", "malaysia", "singapore", "sri-lanka", "nepal", "afghanistan", "myanmar", "cambodia",
        "venezuela", "ecuador", "bolivia", "paraguay", "uruguay", "honduras", "guatemala", "cuba", "haiti", "jamaica",
        "kazakhstan", "uzbekistan", "azerbaijan", "armenia", "georgia", "qatar", "kuwait", "oman", "yemen", "lebanon",
        "jordan", "palestine", "luxembourg", "slovakia", "slovenia", "croatia", "serbia", "bosnia", "montenegro", "north-macedonia",
        "estonia", "latvia", "lithuania", "belarus", "moldova", "czechia", "hungary", "romania", "bulgaria", "turkmenistan"
    ]

    print("Running synchronous version (100 countries)\n")
    run_100_sync_requests(countries)

    print("Running asynchronous version (100 countries)\n")
    asyncio.run(run_100_async_requests(countries))


#public API
import aiohttp
import asyncio
import time
from datetime import datetime

BASE_URL = "https://jsonplaceholder.typicode.com/posts"
MAX_CONCURRENT = 10   # limit concurrent requests
semaphore = asyncio.Semaphore(MAX_CONCURRENT)

# -- Utility --
def timestamp():
    return datetime.now().strftime("%H:%M:%S")

# --------------- GET -------------------
async def get_post(session, index):
    async with semaphore:
        async with session.get(f"{BASE_URL}/{index}") as response:
            data = await response.json()
            print(f"[{timestamp()}] GET #{index} -> {response.status}, title: {data.get('title')}")
            return data

# --------------- POST ------------------
async def create_post(session, index):
    async with semaphore:
        new_post = {
            "title": f"My Post #{index}",
            "body": f"This is async post #{index}",
            "userId": 1
        }
        async with session.post(BASE_URL, json=new_post) as response:
            data = await response.json()
            print(f"[{timestamp()}] POST #{index} -> {response.status}, id: {data.get('id')}")
            return data

# --------------- PUT -------------------
async def update_post(session, index):
    async with semaphore:
        updated_post = {
            "id": index,
            "title": f"Updated Post #{index}",
            "body": f"This post #{index} was updated using PUT",
            "userId": 1
        }
        async with session.put(f"{BASE_URL}/{index}", json=updated_post) as response:
            data = await response.json()
            print(f"[{timestamp()}] PUT #{index} -> {response.status}")
            return data

# --------------- PATCH -----------------
async def patch_post(session, index):
    async with semaphore:
        patch_data = {"title": f"Patched Title #{index}"}
        async with session.patch(f"{BASE_URL}/{index}", json=patch_data) as response:
            data = await response.json()
            print(f"[{timestamp()}] PATCH #{index} -> {response.status}")
            return data

# --------------- DELETE ----------------
async def delete_post(session, index):
    async with semaphore:
        async with session.delete(f"{BASE_URL}/{index}") as response:
            print(f"[{timestamp()}] DELETE #{index} -> {response.status}")
            return {"id": index, "status": response.status}

# --------------- Runner ----------------
async def run_batch(operation_name, task_func):
    async with aiohttp.ClientSession() as session:
        start = time.time()
        tasks = [task_func(session, i) for i in range(1, 101)]  # 100 requests
        results = await asyncio.gather(*tasks)
        end = time.time()
        print(f"\n' Completed 100 {operation_name} requests in {end - start:.2f} seconds\n")
        return results

async def main():
    await run_batch("GET", get_post)
    await run_batch("POST", create_post)
    await run_batch("PUT", update_post)
    await run_batch("PATCH", patch_post)
    await run_batch("DELETE", delete_post)

if __name__ == "__main__":
    asyncio.run(main())

