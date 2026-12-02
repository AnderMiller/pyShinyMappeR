from typing import Any

import numpy as np
from numpy._core.numeric import ndarray

from Helpers.param import SliderParam
from Helpers.results import DatasetResult, FilterResult, ProjectionLine
from umap import UMAP

LABEL = "UMAP"
OUTPUT_DIM = 1

DESCRIPTION = """
### Uniform Manifold Approximation (UMAP).
"""

# TODO: Add the rest of the parameters / metrics
PARAMS = [
    SliderParam(
        id="n_neighbors",
        label="Neighbors",
        min=5,
        max=100,
        value=15,
        step=1,
    ),
    SliderParam(
        id="output_dimension",
        label="Dimenison",
        min=1,
        max=1,
        value=1,
        step=1,
    ),
]


def filter(data: np.ndarray, params: dict) -> np.ndarray:
    umap = UMAP(
            n_neighbors=int(params["n_neighbors"]),
            n_components=int(params["output_dimension"]),
    )
    filtered_data = umap.fit_transform(data) 

    return filtered_data # type:ignore


def result(dataset: DatasetResult, params: dict, modules: Any, module_id: Any):
    filtered_data = filter(data=dataset.data, params=params)
    return FilterResult(
        params=params,
        module_id=module_id,
        modules=modules,
        label=LABEL,
        filtered_data=filtered_data,
        line=None,
        output_dim=int(params["output_dimension"]),
    )
