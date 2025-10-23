from __future__ import annotations

import json
from enum import Enum
from typing import Any

from CCAgT_utils.errors import FileTypeError
from CCAgT_utils.visualization import colors


class Categories(Enum):
    BACKGROUND = 0
    NUCLEUS = 1
    CLUSTER = 2
    SATELLITE = 3
    NUCLEUS_OUT_OF_FOCUS = 4
    OVERLAPPED_NUCLEI = 5
    NON_VIABLE_NUCLEUS = 6
    LEUKOCYTE_NUCLEUS = 7


class Helper:

    def __init__(self, raw_helper: list[dict[str, Any]]) -> None:
        """TODO: Implement this function"""
        self.raw_helper = raw_helper
        self._min_area_by_category_id = {}
        self._name_by_category_id = {}
        self._colors_by_category_id = {}
        
        # Process the raw helper data
        for category in raw_helper:
            category_id = category['id']
            self._name_by_category_id[category_id] = category['name']
            self._min_area_by_category_id[category_id] = category.get('min_area', 0)
            self._colors_by_category_id[category_id] = category.get('color', [0, 0, 0])
        
        self.__check_id_names()

    def __check_id_names(self) -> None:
        """TODO: Implement this function"""
        # Check that all expected categories from the enum are present
        expected_ids = {category.value for category in Categories}
        actual_ids = set(self._name_by_category_id.keys())
        
        if expected_ids != actual_ids:
            missing_ids = expected_ids - actual_ids
            extra_ids = actual_ids - expected_ids
            error_msg = []
            if missing_ids:
                error_msg.append(f"Missing category IDs: {missing_ids}")
            if extra_ids:
                error_msg.append(f"Unexpected category IDs: {extra_ids}")
            raise ValueError("; ".join(error_msg))
        
        # Check that category names match expected names
        for category in Categories:
            expected_name = category.name
            actual_name = self._name_by_category_id[category.value]
            if expected_name != actual_name:
                raise ValueError(f"Category ID {category.value} has name '{actual_name}' but expected '{expected_name}'")

    @property
    def min_area_by_category_id(self) -> dict[int, int]:
        """TODO: Implement this function"""
        return self._min_area_by_category_id.copy()

    @property
    def name_by_category_id(self) -> dict[int, str]:
        """TODO: Implement this function"""
        return self._name_by_category_id.copy()

    @property
    def colors_by_category_id(self) -> dict[int, list[int] | list[float]]:
        """TODO: Implement this function"""
        return self._colors_by_category_id.copy()


def read_json(filename: str, **kwargs: Any) -> Helper:
    if not filename.endswith('.json'):
        raise FileTypeError('The auxiliary file is not a JSON file.')

    with open(filename, **kwargs) as f:
        dataset_helper = json.load(f)

    categories_helpper = dataset_helper['categories']

    return Helper(categories_helpper)
