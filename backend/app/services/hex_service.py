"""Сервисы для бизнес-логики работы с гексагонами.

Модуль содержит use-case классы, инкапсулирующие правила обработки данных
гексагонов, независимые от фреймворка и инфраструктуры.
"""

import h3

from backend.app.domain.value_objects import H3Index


class HexAggregationService:
    """Сервис для агрегации гексагонов по иерархии H3.

    Отвечает за поиск дочерних гексагонов, принадлежащих заданному
    родительскому индексу, с сохранением бизнес-метрик (level, cell_id).

    Attributes:
        _dataset: Исходный список гексагонов формата [h3_index, level, cell_id].
    """

    def __init__(self, dataset: list[list]) -> None:
        """Инициализирует сервис с датасетом.

        Args:
            dataset: Список элементов вида [h3_index: str, level: int, cell_id: int].
        """
        self._dataset = dataset

    def find_children_by_parent_hex(self, parent_hex: str) -> list[list]:
        """Находит все гексагоны датасета, входящие в родительский гексагон.

        Метод проверяет иерархическую принадлежность через H3 API:
        дочерний гексагон принадлежит родительскому, если его предок
        на уровне разрешения родителя совпадает с родительским индексом.

        Args:
            parent_hex: H3-индекс родительского гексагона (строка).

        Returns:
            list[list]: Отфильтрованный список элементов датасета,
            принадлежащих родительскому гексагону.
        """
        parent = H3Index(parent_hex)
        target_resolution = parent.get_resolution()

        result = []
        for h3_index, level, cell_id in self._dataset:
            if self._is_descendant_of(h3_index, parent.value, target_resolution):
                result.append([h3_index, level, cell_id])

        return result

    def _is_descendant_of(
        self,
        child_hex: str,
        parent_hex: str,
        parent_resolution: int,
    ) -> bool:
        """Проверяет, является ли гексагон потомком родительского.

        Использует H3 API для получения предка дочернего гексагона
        на уровне разрешения родителя и сравнивает с целевым индексом.

        Почему используется try-except:
            - H3 API может выбросить исключение при некорректном индексе.
            - Лучше исключить проблемный элемент, чем прерывать обработку.

        Args:
            child_hex: H3-индекс проверяемого гексагона.
            parent_hex: H3-индекс предполагаемого родителя.
            parent_resolution: Разрешение родительского гексагона.

        Returns:
            bool: True если гексагон является потомком, иначе False.
        """
        try:
            ancestor = h3.cell_to_parent(child_hex, parent_resolution)
            return ancestor == parent_hex
        except h3.H3CellError:
            # Некорректный индекс — исключаем из результата
            return False
