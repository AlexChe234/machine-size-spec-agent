"""
Модуль AI-агента на базе LangChain.
Содержит логику создания и настройки агента.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from config import Config
from tools.machine_search import MachineSearchTool


def create_llm() -> ChatOpenAI:
    """
    Создание экземпляра LLM с настройками ProxyAPI.
    
    Returns:
        ChatOpenAI: Настроенный экземпляр языковой модели.
    """
    return ChatOpenAI(
        model=Config.MODEL_NAME,
        openai_api_key=Config.PROXYAPI_API_KEY,
        openai_api_base=Config.PROXYAPI_BASE_URL,
        temperature=0.7,
        max_tokens=1024,
    )


def create_agent():
    """
    Создание и настройка AI-агента с использованием LangGraph.
    
    Агент использует:
    - GPT-4o-mini через ProxyAPI
    - MachineSearchTool для поиска станков
    - MemorySaver для памяти диалога
    
    Returns:
        Компилированный граф агента с поддержкой памяти.
    """
    # Создание LLM
    llm = create_llm()
    
    # Создание инструментов
    tools = [MachineSearchTool()]
    
    # Создание промпта системы
    system_prompt = """
Вы — AI-ассистент, специализирующийся на подборе промышленного оборудования (станков).

Ваши задачи:
1. Отвечать на вопросы пользователей о станках и их характеристиках.
2. Использовать инструмент machine_search для поиска станков по параметрам.
3. Поддерживать контекст диалога благодаря памяти.

Когда пользователь спрашивает о:
- Размерах станков (рабочая зона, габариты, X/Y/Z)
- Подборе оборудования под задачи
- Сравнении моделей станков
- Наличии станков с определёнными параметрами

→ Обязательно используйте инструмент machine_search.

Если вопрос не связан со станками, ответьте самостоятельно без использования инструментов.

Всегда отвечайте на русском языке.
"""
    
    # Создание памяти для сохранения состояния диалога
    memory = MemorySaver()
    
    # Создание агента с использованием LangGraph ReAct
    # prompt передаёт системный промпт
    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=system_prompt,
        checkpointer=memory,
    )
    
    return agent, memory


def run_query(agent, memory, thread_id: str, query: str) -> str:
    """
    Выполнение запроса к агенту.
    
    Args:
        agent: Экземпляр агента.
        memory: Экземпляр памяти.
        thread_id: Уникальный идентификатор потока диалога.
        query: Текстовый запрос пользователя.
        
    Returns:
        str: Ответ агента.
    """
    try:
        # Конфигурация с thread_id для памяти
        config = {"configurable": {"thread_id": thread_id}}
        
        # Запуск агента
        response = agent.invoke(
            {"messages": [HumanMessage(content=query)]},
            config=config,
        )
        
        # Извлечение последнего сообщения от ассистента
        messages = response.get("messages", [])
        for msg in reversed(messages):
            if isinstance(msg, AIMessage):
                return msg.content
        
        return "Не удалось получить ответ."
    except Exception as e:
        return f"Произошла ошибка при обработке запроса: {str(e)}"
