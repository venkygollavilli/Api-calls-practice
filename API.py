import requests

def fetch_data_from_apis():
    # Weather API URL to get current weather in London
    url_weather = 'https://api.open-meteo.com/v1/forecast?latitude=51.5074&longitude=-0.1278&current_weather=true'
    # Send GET request and get response
    response_weather = requests.get(url_weather)
    data_weather = response_weather.json()

    # Dog API URL to get  dog image
    url_dog = 'https://dog.ceo/api/breeds/image/random'
    response_dog = requests.get(url_dog)
    data_dog = response_dog.json()

    return data_weather, data_dog

# Calling function
weather_data, dog_data = fetch_data_from_apis()


print("Temperature in London:", weather_data['current_weather']['temperature'], "°C")
print("Wind speed in London:", weather_data['current_weather']['windspeed'], "km/h")
print("Random dog image URL:", dog_data['message'])
