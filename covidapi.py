
import requests
import time
import aiohttp
import asyncio
import async_timeout

#  Synchronous version with timing 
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

def get_global_covid_data():
    start_time = time.time()

    url = "https://disease.sh/v3/covid-19/all"
    data = fetch_covid_data_with_retries(url)
    if data:
        print("Global COVID-19 Data:")
        print(f"Cases: {data.get('cases')}")
        print(f"Deaths: {data.get('deaths')}")
        print(f"Recovered: {data.get('recovered')}")
    else:
        print("Could not retrieve global data.")

    end_time = time.time()
    print(f"Execution Time for Global Data Fetch: {end_time - start_time:.2f} seconds\n")

def get_country_covid_data(country):
    start_time = time.time()

    url = f"https://disease.sh/v3/covid-19/countries/{country}"
    data = fetch_covid_data_with_retries(url)
    if data:
        print(f"COVID-19 Data for {country.capitalize()}:")
        print(f"Cases: {data.get('cases')}")
        print(f"Deaths: {data.get('deaths')}")
        print(f"Recovered: {data.get('recovered')}")
    else:
        print(f"Could not retrieve data for {country}.")

    end_time = time.time()
    print(f"Execution Time for {country} Data Fetch: {end_time - start_time:.2f} seconds\n")

#  Asynchronous version with timing 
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
                print(f"Retrying in {backoff} seconds...")
                await asyncio.sleep(backoff)
            else:
                print("All retries failed.")
                return None

async def get_global_covid_data_async(session):
    start_time = asyncio.get_event_loop().time()

    url = "https://disease.sh/v3/covid-19/all"
    data = await fetch_with_retries(session, url)
    if data:
        print("Global COVID-19 Data:")
        print(f"Cases: {data.get('cases')}")
        print(f"Deaths: {data.get('deaths')}")
        print(f"Recovered: {data.get('recovered')}")
    else:
        print("Could not retrieve global data.")

    end_time = asyncio.get_event_loop().time()
    print(f"Execution Time for Global Data Fetch: {end_time - start_time:.2f} seconds\n")

async def get_country_covid_data_async(session, country):
    start_time = asyncio.get_event_loop().time()

    url = f"https://disease.sh/v3/covid-19/countries/{country}"
    data = await fetch_with_retries(session, url)
    if data:
        print(f"COVID-19 Data for {country.capitalize()}:")
        print(f"Cases: {data.get('cases')}")
        print(f"Deaths: {data.get('deaths')}")
        print(f"Recovered: {data.get('recovered')}")
    else:
        print(f"Could not retrieve data for {country}.")

    end_time = asyncio.get_event_loop().time()
    print(f"Execution Time for {country} Data Fetch: {end_time - start_time:.2f} seconds\n")

async def main():
    async with aiohttp.ClientSession() as session:
        await asyncio.gather(
            get_global_covid_data_async(session),
            get_country_covid_data_async(session, "india")
        )

if __name__ == "__main__":
    print(" Running synchronous version \n")
    get_global_covid_data()
    get_country_covid_data("india")

    print("Running asynchronous version \n")
    asyncio.run(main())

