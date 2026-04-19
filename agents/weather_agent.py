import requests
import os


class WeatherAgent:
    def __init__(self):
        self.api_key = os.getenv('weather_api_key')

    def get_weather(self, location, date):
        # Use current weather since we're dealing with same-day recommendations
        url = "http://api.weatherapi.com/v1/current.json"
        params = {
            "key": self.api_key,
            "q": location,
            "aqi": "no"
        }
        if date is not None:
            url = "http://api.weatherapi.com/v1/forecast.json"
            params['days'] = 1
            params['dt'] = date

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            response = self.format(response.json())
            return response
        except requests.exceptions.RequestException as e:
            raise Exception(f"Weather API error: {str(e)}")

    def format(self, weather_data):
        # Handle both current and forecast data
        if weather_data and 'current' in weather_data:
            weather_condition = weather_data['current']['condition']['text']
            temperature = weather_data['current']['temp_c']
            context = f"Weather: {weather_condition}, Temperature: {temperature}°C\n\n"
        elif weather_data and 'forecast' in weather_data:
            weather_condition = weather_data['forecast']['forecastday'][0]['condition']['text']
            temperature = weather_data['forecast']['forecastday'][0]['avgtemp_c']
            context = f"Weather: {weather_condition}, Temperature: {temperature}°C\n\n"
        else:
            context = "Weather data unavailable\n\n"
        return context
