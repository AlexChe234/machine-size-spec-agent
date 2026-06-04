"""
Модуль конфигурации проекта.
Загружает настройки из переменных окружения.
"""

import os
from dotenv import load_dotenv

# Загрузка переменных окружения из файла .env
load_dotenv()


class Config:
    """Класс конфигурации приложения."""
    
    # Настройки ProxyAPI
    PROXYAPI_API_KEY = os.getenv("PROXYAPI_API_KEY", "")
    PROXYAPI_BASE_URL = os.getenv("PROXYAPI_BASE_URL", "https://api.proxyapi.ru/openai/v1")
    
    # Название модели для LLM
    MODEL_NAME = "gpt-4o-mini"
    
    # Настройки памяти
    MEMORY_KEY = "chat_history"
    
    @classmethod
    def validate(cls) -> bool:
        """
        Проверка наличия необходимых настроек.
        
        Returns:
            bool: True если все настройки присутствуют, иначе False.
        """
        if not cls.PROXYAPI_API_KEY:
            print("Ошибка: PROXYAPI_API_KEY не настроен в .env файле")
            return False
        return True
