from typing import Any

import numpy as np

from Helpers.param import SliderParam
from Helpers.results import DatasetResult, FilterResult, ProjectionLine

LABEL = "Eccentricity"
OUTPUT_DIM = 1

DESCRIPTION = """
### Eccentricity

This filter function maps each point to its distance from the dataset mean.
"""

PARAMS = []


def filter(data: np.ndarray, params: dict) -> np.ndarray:
    mean = np.mean(data)
    filtered_data = np.array([np.linalg.vector_norm(x - mean) for x in data ])
    print(filtered_data)
    return filtered_data



def result(dataset: DatasetResult, params: dict, modules: Any, module_id: Any):
    return FilterResult(
        params=params,
        modules=modules,
        module_id=module_id,
        label=LABEL,
        filtered_data=filter(data=dataset.data, params=params),
        line=None,
    )
