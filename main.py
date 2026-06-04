"""
Точка входа в приложение AI-агента.
Запускает демонстрационную сессию с примерами запросов.
"""

import uuid
from config import Config
from agent import create_agent, run_query


def main():
    """
    Основная функция запуска AI-агента.
    
    Выполняет:
    1. Проверку конфигурации
    2. Создание агента
    3. Демонстрацию работы с примерами запросов
    """
    print("=" * 60)
    print("AI-Агент для подбора станков (LangChain + ProxyAPI)")
    print("=" * 60)
    
    # Проверка конфигурации
    if not Config.validate():
        print("\nОшибка конфигурации! Проверьте файл .env")
        print("Скопируйте .env.example в .env и заполните PROXYAPI_API_KEY")
        return
    
    print("[OK] Конфигурация загружена успешно")
    print(f"[OK] Модель: {Config.MODEL_NAME}")
    print(f"[OK] ProxyAPI URL: {Config.PROXYAPI_BASE_URL}")
    
    # Создание агента
    print("\n-> Инициализация агента...")
    try:
        agent, memory = create_agent()
        print("[OK] Агент успешно создан\n")
    except Exception as e:
        print(f"[ERROR] Ошибка при создании агента: {e}")
        return
    
    # Уникальный ID для сессии диалога (память)
    thread_id = str(uuid.uuid4())
    
    # Демонстрационные запросы
    demo_queries = [
        "Привет! Какие станки у тебя есть в базе?",
        "Найди станок с рабочей зоной более 1000 мм по оси X",
        "Какие станки имеют X более 700 мм?",
        "Подбери модель для обработки деталей до 1 метра",
        "Спасибо за помощь!",
    ]
    
    print("=" * 60)
    print("Демонстрация работы агента")
    print("=" * 60)
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\nЗапрос {i}: {query}")
        print("-" * 40)
        
        response = run_query(agent, memory, thread_id, query)
        
        print(f"Ответ агента:\n{response}")
        print("-" * 40)
    
    print("\n" + "=" * 60)
    print("Демонстрация завершена!")
    print("=" * 60)
    
    # Интерактивный режим
    print("\nХотите продолжить диалог? (введите 'quit' для выхода)")
    
    while True:
        try:
            user_input = input("\nВы: ").strip()
            
            if user_input.lower() in ["quit", "exit", "выход"]:
                print("\n[OK] Завершение работы агента. До свидания!")
                break
            
            if not user_input:
                continue
            
            response = run_query(agent, memory, thread_id, user_input)
            print(f"\nАгент: {response}")
            
        except KeyboardInterrupt:
            print("\n\n[OK] Завершение работы агента. До свидания!")
            break
        except Exception as e:
            print(f"\nОшибка: {e}")


if __name__ == "__main__":
    main()
