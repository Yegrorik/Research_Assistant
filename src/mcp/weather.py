import aiohttp

class WeatherTool:
    def __init__(self):
        self.api_key = "c416d948ccd6d0edc1d9bbf1f36c7d18"
        self.base_url = "https://api.openweathermap.org/data/2.5"  # ← ИЗМЕНИТЬ НА 2.5

    async def get_weather(self, city: str) -> dict:
        print(f"🌤️ Запрос погоды для: {city}")

        # Правильный URL для версии 2.5
        url = f"{self.base_url}/weather?q={city}&appid={self.api_key}&units=metric&lang=ru"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            'city': data['name'],
                            'temperature': data['main']['temp'],
                            'description': data['weather'][0]['description'],
                            'humidity': data['main']['humidity'],
                            'pressure': data['main']['pressure'],
                            'wind_speed': data['wind']['speed'],
                            'feels_like': data['main']['feels_like']
                        }
                    else:
                        error_data = await response.json()
                        return {'error': f"Ошибка: {error_data.get('message', 'Город не найден')}"}

        except Exception as e:
            return {'error': f"Ошибка запроса: {str(e)}"}