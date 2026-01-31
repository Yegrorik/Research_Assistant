import json
from typing import Dict, List, Any
from ..memory.session_memory import SessionMemory
from ..memory.vector_db import KnowledgeBase
from ..mcp.web_search import WebSearchTool
from ..mcp.wikipedia import WikipediaTool
from ..mcp.weather import WeatherTool
from ..config import config


class ResearchAgent:
    def __init__(self):
        # Инициализация инструментов
        self.web_search = WebSearchTool()
        self.wikipedia = WikipediaTool()
        self.weather = WeatherTool()
        self.session_memory = SessionMemory()
        self.knowledge_base = KnowledgeBase()

        # Инициализация Groq клиента
        self.llm_client = None
        self.setup_groq_client()

    def setup_groq_client(self):
        """Настройка Groq клиента"""
        try:
            if config.GROQ_API_KEY:
                from groq import Groq
                self.llm_client = Groq(api_key=config.GROQ_API_KEY)
                print("✅ Groq LLM подключен и готов к работе!")
            else:
                print("ℹ️ GROQ_API_KEY не найден, использую простые ответы")
                self.llm_client = None
        except Exception as e:
            print(f"⚠️ Ошибка настройки Groq: {e}")
            self.llm_client = None

    async def process_message(self, user_id: int, message: str) -> str:
        session_id = self.session_memory.get_session_id(user_id=user_id)
        print("\n", session_id, "\n")

        if not session_id:
            session_id = self.session_memory.create_session(user_id=user_id)
            print("DFGHYUJ")

        # Сохраняем сообщение пользователя
        self.session_memory.add_message(session_id, "user", message)

        # Получаем контекст диалога
        context = self.session_memory.get_session_context(session_id)
        print("\n", context, "\n")

        result = await self._select_tools(message, context)
        self.session_memory.add_message(session_id, "assistant", result)


        return result

    async def _select_tools(self, message: str, context) -> List[str]:
        """Выбор инструментов для запроса"""
        tools = {}
        message_lower = message.lower()

        response = self.llm_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # Быстрая и качественная модель
            messages=[
                {"role": "system", "content":
                 """
                 Ты - исследовательский агент. У тебя есть 2 инструмента для использования:
                 1. Search.
                 2. Weather.
                 3. Dialogue
                 
                 ЗАДАЧА:
                    В зависимости от запроса пользователя обязательно определить инструмент из данных.
                    
                ФОРМАТ ОТВЕТА:
                    Тебе нужно выдать только название инструмента.
                 """},
                {"role": "user", "content": message_lower}
            ],
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9
        )

        results = response.choices[0].message.content.split()
        print(results)

        response = None

        if results[0] == "Weather":
            response_lm = self.llm_client.chat.completions.create(
                model="openai/gpt-oss-120b",  # Быстрая и качественная модель
                messages=[
                    {"role": "system", "content":
                        """
                        Тебе дан запрос погоды.
                        
                        ЗАДАЧА:
                            Найти место, в котором пользователь хочет увидеть погоду.
                            Попытаться привести это место в существующее и поставить его в именительный падеж.
                            
                        ФОРМАТ ОТВЕТА:
                            Тебе нужно выдать только найденное место.
                        """},
                    {"role": "user", "content": message_lower}
                ],
                temperature=0.7,
                max_tokens=1024,
                top_p=0.9
            )

            city = response_lm.choices[0].message.content.split()[0]

            response = await self._weather_response(city, message_lower, context)

        if results[0] == "Dialogue":
            response = await self._casual_response(message_lower, context)

        if results[0] == "Search":
            response_lm = self.llm_client.chat.completions.create(
                model="openai/gpt-oss-120b",  # Быстрая и качественная модель
                messages=[
                    {"role": "system", "content":
                        f"""
                        Тебе дан запрос пользователя и контекст диалога.
                        
                        КОНТЕКСТ ДИАЛОГА:
                        {context}

                        ЗАДАЧА:
                            Выделить основную тему запроса с учетом контекста диалога.
                            
                        ФОРМАТ ОТВЕТА:
                            Только основная тема.
                        """},
                    {"role": "user", "content": message_lower}
                ],
                temperature=0.7,
                max_tokens=1024,
                top_p=0.9
            )

            print(response_lm.choices[0].message.content.split("\n")[0])

            response = await self._search_response(context, response_lm.choices[0].message.content.split("\n")[0])

        return response

    async def _weather_response(self, city : str, message : str, context):
        weather_result = await self.weather.get_weather(city)

        response = self.llm_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # Быстрая и качественная модель
            messages=[
                {"role": "system", "content":
                    f"""
                     У тебя есть данные о погоде в виде словаря в месте, которое задал пользователь. Также у тебя есть контекст диалога.
                     
                     КОНТЕКСТ ДИАЛОГА:
                     {context}
                     
                     МЕСТО:
                        {city}
                        
                    ДАННЫЕ О ПОГОДЕ:
                        {weather_result}
                        
                    ЗАДАЧА:
                        Дать четкий красивый ответ по всем ключам данных.
                        В конце ответа дать короткий совет что лучше делать в такую погоду.
                        Используй эмоджи по смыслу в своём ответе.
                    """},
                {"role": "user", "content": message}
            ],
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9
        )

        return response.choices[0].message.content

    async def _casual_response(self, message : str, context):
        response = self.llm_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # Быстрая и качественная модель
            messages=[
                {"role": "system", "content":
                    f"""
                    Ты Research Assistant. Ты помогаешь искать информацию в интернете. У тебя есть сообщение от пользователя. Также у тебя есть контекст диалога.
                    Для нахождения информации ты используешь инструменты:
                        1. Wikipedia.
                        2. OpenWeatherMap.
                        3. Свою векторную базу знаний.
                        
                    КОНТЕКСТ ДИАЛОГА:
                    {context}
                    
                    ЗАДАЧА:
                        Ответь на вопрос пользователя максимально информативно и кратко.
                        Ответь максимально дружелюбно.
                    """},
                {"role": "user", "content": message}
            ],
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9
        )

        return response.choices[0].message.content

    async def _search_response(self, context, tittle):
        results = await self.web_search.search(tittle)

        response = self.llm_client.chat.completions.create(
            model="openai/gpt-oss-120b",  # Быстрая и качественная модель
            messages=[
                {"role": "system", "content":
                    f"""
                    Ты Research Assistant. Ты помогаешь искать информацию в интернете. У тебя есть результаты поиска от запроса пользователя и основная тема запроса. Также у тебя есть контекст диалога.
                    
                    ТЕМА ЗАПРОСА:
                    {tittle}
                    
                    КОНТЕКСТ ДИАЛОГА:
                    {context}
                    
                    РЕЗУЛЬТАТЫ ПОИСКА:
                    {results}

                    ЗАДАЧА:
                        Сформируй максимально полезный и структуированный ответ, используя данные, которые у тебя есть.
                        
                    ОТВЕТ:
                        Не используй таблицы в ответах.
                        Выдавай ссылки на источники если они есть в результатах поиска.
                    """}
            ],
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9
        )

        return response.choices[0].message.content


    async def _gather_information(self, query: str, tools: List[str]) -> Dict[str, Any]:
        """Сбор информации с помощью инструментов"""
        research_data = {}

        for tool in tools:
            try:
                if tool == "web_search":
                    research_data["web_search"] = await self.web_search.search(query)
                elif tool == "wikipedia":
                    research_data["wikipedia"] = await self.wikipedia.get_summary(query)
                elif tool == "weather":
                    city = tools[tool] or "Москва"
                    research_data["weather"] = await self.weather.get_weather(city)
                    print(research_data["weather"] )
            except Exception as e:
                print(f"❌ Ошибка инструмента {tool}: {e}")
                research_data[tool] = f"Ошибка: {str(e)}"

        return research_data

    def _extract_city(self, text: str) -> str:
        """Извлечение города из текста"""
        cities = ["москва", "лондон", "париж", "нью-йорк", "токио", "берлин"]
        text_lower = text.lower()

        for city in cities:
            if city in text_lower:
                return city
        return None

    async def _generate_simple_response(self, query: str, research_data: Dict) -> str:
        """Простая генерация ответа без LLM"""
        response_parts = [f"🔍 Результаты по запросу: '{query}'"]

        if "weather" in research_data:
            weather = research_data["weather"]
            response_parts.append(f"🌤️ Погода: {weather}")

        if "wikipedia" in research_data and research_data["wikipedia"]:
            wiki = research_data["wikipedia"]
            response_parts.append(f"📚 Wikipedia: {wiki.get('extract', 'Информация не найдена')}")

        if "web_search" in research_data:
            search_results = research_data["web_search"]
            if search_results:
                response_parts.append("🌐 Веб-поиск:")
                for i, result in enumerate(search_results[:2], 1):
                    response_parts.append(f"{i}. {result.get('snippet', '')}")

        if len(response_parts) == 1:
            response_parts.append(
                "ℹ️ Используйте ключевые слова: 'погода', 'википедия', 'поиск' для лучших результатов")

        return "\n\n".join(response_parts)