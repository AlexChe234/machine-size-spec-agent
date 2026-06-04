"""
Инструмент для поиска станков в локальной базе данных.
"""

from typing import Type, List, Dict, Any
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


# Тестовая база данных станков
MACHINE_DATABASE = [
    {"id": 1, "name": "Haas VF-2", "x": 762, "y": 406, "z": 508},
    {"id": 2, "name": "DMG MORI CMX 1100", "x": 1100, "y": 560, "z": 510},
    {"id": 3, "name": "Mazak VCN-530C", "x": 1050, "y": 530, "z": 510},
]


class MachineSearchInput(BaseModel):
    """Схема входных данных для инструмента поиска станков."""
    
    query: str = Field(
        ...,
        description="Текстовый запрос пользователя для поиска станков. "
                    "Например: 'найди станок с рабочей зоной более 1000 мм', "
                    "'какие станки имеют X более 700', "
                    "'подбери модель для обработки деталей до 1 метра'"
    )


class MachineSearchTool(BaseTool):
    """
    Инструмент для поиска станков по параметрам рабочей зоны.
    
    Назначение: поиск размеров станков в локальной базе данных.
    Обрабатывает естественные языковые запросы и возвращает подходящие станки.
    """
    
    name: str = "machine_search"
    description: str = (
        "Инструмент для поиска станков по параметрам рабочей зоны (X, Y, Z). "
        "Используйте этот инструмент, когда пользователь спрашивает о станках, "
        "их размерах, рабочей зоне или нуждается в подборе оборудования. "
        "Принимает текстовый запрос на естественном языке."
    )
    args_schema: Type[BaseModel] = MachineSearchInput
    
    def _parse_query(self, query: str) -> Dict[str, Any]:
        """
        Парсинг текстового запроса для извлечения критериев поиска.
        
        Args:
            query: Текстовый запрос пользователя.
            
        Returns:
            Dict с критериями поиска (min_x, min_y, min_z, max_x, max_y, max_z).
        """
        import re
        
        criteria = {
            "min_x": None,
            "min_y": None,
            "min_z": None,
            "max_x": None,
            "max_y": None,
            "max_z": None,
        }
        
        query_lower = query.lower()
        
        # Поиск числовых значений с указанием оси
        x_matches = re.findall(r'x[:\s]*(\d+)', query_lower)
        y_matches = re.findall(r'y[:\s]*(\d+)', query_lower)
        z_matches = re.findall(r'z[:\s]*(\d+)', query_lower)
        
        if x_matches:
            criteria["min_x"] = int(x_matches[0])
        if y_matches:
            criteria["min_y"] = int(y_matches[0])
        if z_matches:
            criteria["min_z"] = int(z_matches[0])
        
        # Поиск общих числовых значений (мм, см, м)
        mm_matches = re.findall(r'(\d+)\s*мм', query_lower)
        cm_matches = re.findall(r'(\d+)\s*см', query_lower)
        m_matches = re.findall(r'(\d+(?:\.\d+)?)\s*м(?:етр)?', query_lower)
        
        # Конвертация в мм
        values_mm = [int(v) for v in mm_matches]
        values_cm = [int(v) * 10 for v in cm_matches]
        values_m = [int(float(v) * 1000) for v in m_matches]
        
        all_values = values_mm + values_cm + values_m
        
        # Определение контекста (минимальные или максимальные значения)
        if any(word in query_lower for word in ["более", "больше", "свыше", "от", "минимум"]):
            if all_values and criteria["min_x"] is None:
                criteria["min_x"] = max(all_values)
        elif any(word in query_lower for word in ["менее", "меньше", "до", "максимум", "не более"]):
            if all_values and criteria["max_x"] is None:
                criteria["max_x"] = max(all_values)
        
        return criteria
    
    def _run(self, query: str) -> str:
        """
        Выполнение поиска станков по запросу.
        
        Args:
            query: Текстовый запрос пользователя.
            
        Returns:
            Строка с результатами поиска в формате JSON.
        """
        criteria = self._parse_query(query)
        
        # Если критерии не извлечены, возвращаем все станки
        has_criteria = any(v is not None for v in criteria.values())
        
        if not has_criteria:
            # Возвращаем все станки с кратким описанием
            results = []
            for machine in MACHINE_DATABASE:
                results.append(
                    f"Станок: {machine['name']}, "
                    f"Рабочая зона: X={machine['x']}мм, Y={machine['y']}мм, Z={machine['z']}мм"
                )
            return "\n".join(results) if results else "Станки не найдены."
        
        # Фильтрация станков по критериям
        filtered_machines = []
        for machine in MACHINE_DATABASE:
            match = True
            
            if criteria["min_x"] is not None and machine["x"] < criteria["min_x"]:
                match = False
            if criteria["min_y"] is not None and machine["y"] < criteria["min_y"]:
                match = False
            if criteria["min_z"] is not None and machine["z"] < criteria["min_z"]:
                match = False
            if criteria["max_x"] is not None and machine["x"] > criteria["max_x"]:
                match = False
            if criteria["max_y"] is not None and machine["y"] > criteria["max_y"]:
                match = False
            if criteria["max_z"] is not None and machine["z"] > criteria["max_z"]:
                match = False
            
            if match:
                filtered_machines.append(machine)
        
        # Форматирование результатов
        if not filtered_machines:
            return "По заданным критериям станки не найдены."
        
        results = []
        for machine in filtered_machines:
            results.append(
                f"Станок: {machine['name']}, "
                f"Рабочая зона: X={machine['x']}мм, Y={machine['y']}мм, Z={machine['z']}мм"
            )
        
        return "\n".join(results)
    
    async def _arun(self, query: str) -> str:
        """
        Асинхронная версия выполнения поиска.
        
        Args:
            query: Текстовый запрос пользователя.
            
        Returns:
            Строка с результатами поиска.
        """
        return self._run(query)
