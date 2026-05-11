"""Сервисы для агрегации статистических метрик гексагонов.

Модуль содержит бизнес-логику вычисления агрегированных показателей
(медиана, среднее) по группам гексагонов.
"""

import math
import statistics
from collections import defaultdict
from typing import Dict, List, Tuple

import h3
import numpy as np


class HexagonAggregationService:
    """Сервис для вычисления агрегированных метрик по группам гексагонов.

    Группирует гексагоны по родительскому индексу и cell_id,
    вычисляя медианное значение level для каждой группы.

    Почему используется статистика:
        - Медиана устойчива к выбросам в данных.
        - Округление вниз (floor) соответствует требованиям ТЗ.

    Attributes:
        _dataset: Исходный список гексагонов для агрегации.
    """

    def __init__(self, dataset: list[list]) -> None:
        """Инициализирует сервис с датасетом.

        Args:
            dataset: Список элементов [h3_index: str, level: int, cell_id: int].
        """
        self._dataset = dataset

    def compute_median_levels_by_resolution(self, target_resolution: int) -> list[list]:
        """Вычисляет медианные значения level, сгруппированные по parent_hex и cell_id.

        Алгоритм:
            1. Группирует гексагоны по (parent_hex, cell_id).
            2. Для каждой группы вычисляет медиану level.
            3. Округляет медиану вниз до целого (floor).
            4. Формирует результат в требуемом формате.

        Почему используется defaultdict:
            - Упрощает код группировки без проверок на существование ключа.
            - Эффективнее ручной инициализации словаря.

        Args:
            target_resolution: Целевое разрешение для вычисления родительских индексов.

        Returns:
            list[list]: Список [parent_hex: str, median_level: int, cell_id: int].
        """
        groups = self._group_by_parent_and_cell_id(target_resolution)
        return self._compute_medians_for_groups(groups)

    def _group_by_parent_and_cell_id(
        self,
        target_resolution: int,
    ) -> Dict[Tuple[str, int], List[int]]:
        """Группирует гексагоны по родительскому индексу и cell_id.

        Args:
            target_resolution: Разрешение для вычисления родительских индексов.

        Returns:
            Dict[Tuple[str, int], List[int]]: Словарь групп {ключ: [уровни]}.
        """
        groups: Dict[Tuple[str, int], List[int]] = defaultdict(list)

        for child_hex, level, cell_id in self._dataset:
            parent_hex = h3.cell_to_parent(child_hex, target_resolution)
            group_key = (parent_hex, cell_id)
            groups[group_key].append(level)

        return groups

    def _compute_medians_for_groups(
        self,
        groups: Dict[Tuple[str, int], List[int]],
    ) -> list[list]:
        """Вычисляет медианы для каждой группы и формирует результат.

        Почему используется math.floor:
            - statistics.median возвращает float для чётного количества элементов.
            - ТЗ требует округления вниз до целого.

        Args:
            groups: Словарь групп {ключ: [уровни]}.

        Returns:
            list[list]: Список результатов агрегации.
        """
        result = []

        for (parent_hex, cell_id), levels in groups.items():
            if not levels:
                continue

            median_value = statistics.median(levels)
            # median_value = np.median(levels)
            median_floored = math.floor(median_value)
            # median_floored = int(math.floor(median_value))
            result.append([parent_hex, median_floored, cell_id])

        return result
