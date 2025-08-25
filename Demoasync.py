
import aiohttp  #library for making HTTP requests
import asyncio  #python built-in Frameworks for async & await

#Define asyncronous function
async def get_astronauts():
    url = "http://api.open-notify.org/astros.json"

 # Open a reusable HTTP session.
    # "async with" is like "with", but for async code—it makes sure things are cleaned up properly.
    async with aiohttp.ClientSession() as session:
                 # Send an HTTP GET request to the URL.
        # We "await" because the program must pause until the server replies.
     async with session.get(url) as response:
            if response.status == 200:# Check we got a normal "OK" response (HTTP status 200).
                # Read the response body and decode it as JSON (also async, so we await).
                # After this line, 'data' is a normal Python dict.
                data = await response.json()
                # Print how many astronauts ("number" is a key in the JSON).
                print(f"There are {data['number']} astronauts in space right now:\n")
                 # "people" is a list of dicts, each with "name" and "craft" keys.
                for person in data['people']:
                    print(f" - {person['name']} on {person['craft']}")
            else:
                print("Failed to fetch data. Status code:", response.status)

if __name__ == "__main__":# It makes sure the following runs only if you execute this file directly
    asyncio.run(get_astronauts()) # Start the asyncio event loop and run our coroutine until it finishes.
  







