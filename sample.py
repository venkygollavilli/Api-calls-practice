
#13API from each 1 request!
import requests
import aiohttp
import asyncio
import time

# List of working free APIs (13 endpoints)
URLS = [
    "https://api.github.com",  
    "https://dog.ceo/api/breeds/image/random",  
    "https://catfact.ninja/fact",  
    "https://jsonplaceholder.typicode.com/todos/1",  
    "https://jsonplaceholder.typicode.com/posts/1",  
    "https://jsonplaceholder.typicode.com/comments/1",  
    "https://jsonplaceholder.typicode.com/albums/1",  
    "https://jsonplaceholder.typicode.com/photos/1",  
    "https://jsonplaceholder.typicode.com/users/1",
    "https://official-joke-api.appspot.com/random_joke",
    "https://api.agify.io/?name=venkatesh",  
    "https://api.genderize.io/?name=venkatesh",  
    "https://api.nationalize.io/?name=venkatesh"
]

# Helper function to extract sample info

def extract_sample_data(url, data):
    """Return a small summary depending on API"""
    try:
        if "dog.ceo" in url:
            return data.get("message", " (dog image url)")
        elif "catfact" in url:
            return data.get("fact", "(cat fact)")
        elif "joke" in url:
            return f"{data.get('setup')} - {data.get('punchline')}"
        elif "agify" in url:
            return f"Predicted Age: {data.get('age')}"
        elif "genderize" in url:
            return f"Predicted Gender: {data.get('gender')}"
        elif "nationalize" in url:
            countries = [c['country_id'] for c in data.get("country", [])]
            return f"Countries: {countries}"
        elif "jsonplaceholder" in url:
            return str(data)[:80] + "..."
        elif "github" in url:
            return f"GitHub API current_user_url: {data.get('current_user_url')}"
        else:
            return str(data)[:80] + "..."
    except:
        return "No preview available"


# Synchronous (sequential) version

def fetch_sync(url):
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            try:
                data = response.json()
                sample = extract_sample_data(url, data)
                return f"{response.status_code} | {url} | {sample}"
            except:
                return f" {response.status_code} | {url} | [Non-JSON response]"
        else:
            return f"{response.status_code} | {url}"
    except Exception as e:
        return f"Error: {e} | {url}"

def run_sync():
    start = time.time()
    results = [fetch_sync(url) for url in URLS]
    end = time.time()
    print("\n--- Sequential (sync) requests ---")
    for r in results:
        print(r)
    print("Total time (sync):", round(end - start, 2), "seconds")


#  Asynchronous (concurrent) version

async def fetch_async(session, url):
    try:
        async with session.get(url, timeout=5) as response:
            if response.status == 200:
                try:
                    data = await response.json()
                    sample = extract_sample_data(url, data)
                    return f"{response.status} | {url} | {sample}"
                except:
                    return f"{response.status} | {url} | [Non-JSON response]"
            else:
                return f"{response.status} | {url}"
    except Exception as e:
        return f"Error: {e} | {url}"

async def run_async():
    start = time.time()
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_async(session, url) for url in URLS]
        results = await asyncio.gather(*tasks)
    end = time.time()
    print("\n--- Concurrent (async) requests ---")
    for r in results:
        print(r)
    print("Total time (async):", round(end - start, 2), "seconds")

# Main program
if __name__ == "__main__":
    run_sync()               # Run sync
    asyncio.run(run_async())  # Run async




#13 APIS mutliple requests
import requests
import aiohttp
import asyncio
import time

# List of working free APIs (13 endpoints)
URLS = [
    "https://api.github.com",  
    "https://dog.ceo/api/breeds/image/random",  
    "https://catfact.ninja/fact",  
    "https://jsonplaceholder.typicode.com/todos/1",  
    "https://jsonplaceholder.typicode.com/posts/1",  
    "https://jsonplaceholder.typicode.com/comments/1",  
    "https://jsonplaceholder.typicode.com/albums/1",  
    "https://jsonplaceholder.typicode.com/photos/1",  
    "https://jsonplaceholder.typicode.com/users/1",
    "https://official-joke-api.appspot.com/random_joke",
    "https://api.agify.io/?name=venkatesh",  
    "https://api.genderize.io/?name=venkatesh",  
    "https://api.nationalize.io/?name=venkatesh"
]

MAX_CONCURRENT = 10  # Limit concurrent async requests
semaphore = asyncio.Semaphore(MAX_CONCURRENT)

# ---------------- Helper ----------------
def extract_sample_data(url, data):
    try:
        if "dog.ceo" in url:
            return data.get("message", " (dog image url)")
        elif "catfact" in url:
            return data.get("fact", "(cat fact)")
        elif "joke" in url:
            return f"{data.get('setup')} - {data.get('punchline')}"
        elif "agify" in url:
            return f"Predicted Age: {data.get('age')}"
        elif "genderize" in url:
            return f"Predicted Gender: {data.get('gender')}"
        elif "nationalize" in url:
            countries = [c['country_id'] for c in data.get("country", [])]
            return f"Countries: {countries}"
        elif "jsonplaceholder" in url:
            return str(data)[:80] + "..."
        elif "github" in url:
            return f"GitHub API current_user_url: {data.get('current_user_url')}"
        else:
            return str(data)[:80] + "..."
    except:
        return "No preview available"

# ---------------- SYNC ----------------
def fetch_sync(url):
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            try:
                data = response.json()
                sample = extract_sample_data(url, data)
                return f"{response.status_code} | {url} | {sample}"
            except:
                return f"{response.status_code} | {url} | [Non-JSON response]"
        else:
            return f"{response.status_code} | {url}"
    except Exception as e:
        return f"Error: {e} | {url}"

def run_sync():
    start = time.time()
    results = []
    for _ in range(5):                  # Repeat n times
        for url in URLS:
            results.append(fetch_sync(url))
    end = time.time()
    print("\n--- Sequential (sync) requests ---")
    for r in results:
        print(r)
    print("Total time (sync):", round(end - start, 2), "seconds")

# ---------------- ASYNC ----------------
async def fetch_async(session, url):
    async with semaphore:  # Limit concurrent requests
        try:
            async with session.get(url, timeout=5) as response:
                if response.status == 200:
                    try:
                        data = await response.json()
                        sample = extract_sample_data(url, data)
                        return f"{response.status} | {url} | {sample}"
                    except:
                        return f"{response.status} | {url} | [Non-JSON response]"
                else:
                    return f"{response.status} | {url}"
        except Exception as e:
            return f"Error: {e} | {url}"

async def run_async():
    start = time.time()
    async with aiohttp.ClientSession() as session:
        tasks = []
        for _ in range(5):                # Repeat n times
            for url in URLS:
                tasks.append(fetch_async(session, url))
        results = await asyncio.gather(*tasks)
    end = time.time()
    print("\n--- Concurrent (async) requests ---")
    for r in results:
        print(r)
    print("Total time (async):", round(end - start, 2), "seconds")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    run_sync()               # Run sync first
    asyncio.run(run_async())  # Run async second

