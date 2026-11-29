from typing import Any, Callable

import numpy as np

from Helpers.param import NumericParam, SelectParam, SliderParam
from Helpers.results import DatasetResult

LABEL = "Edge"

DESCRIPTION = """
This dataset takes as argument two points $v_0$ and $v_1 \\in \\mathbb{R}^2$ which will
be endpoints to an edge. Additionally, we take as an argument a parameterization
function, $f(t)$, which should satisfy $f(0)=0$ and $f(1)=1$. One can then specify
a distribution (normal, uniform, laplace, etc.).

We then sample $t$ values uniformly in the interval $[0,1]$ which determines the point:
$$
v_t = (1 - f(t))*v_0 + f(t)*v_1
$$

We then sample a point from $N(v_t, \\sigma)$ where $N$ is noise via the selected distribution (normal in this case).

The data set is built from points sampled in this manner.

---

**Noise type** controls the distribution of the additive noise.

TODO: Complete desc.
"""

PARAMS = [
    SliderParam(
        id="n_points",
        label="Number of Points $ ( N ) $ ",
        min=10,
        max=1000,
        value=500,
        step=10,
    ),
    SliderParam(
        id="v0_x",
        label="$ v_0 $ X-coordinate",
        min=-5.0,
        max=5.0,
        value=-1.0,
        step=0.01,
    ),
    SliderParam(
        id="v0_y",
        label="$ v_0 $ Y-coordinate",
        min=-5.0,
        max=5.0,
        value=0.0,
        step=0.01,
    ),
    SliderParam(
        id="v1_x",
        label="$ v_1 $ X-coordinate",
        min=-5.0,
        max=5.0,
        value=1.0,
        step=0.01,
    ),
    SliderParam(
        id="v1_y",
        label="$ v_1 $ Y-coordinate",
        min=-5.0,
        max=5.0,
        value=0.0,
        step=0.01,
    ),
    SelectParam(
        id="parameterization",
        label="Parameterization $ f(t) $",
        choices=("t", "t^2", "sqrt(t)"),
        selected="t",
    ),
    SelectParam(
        id="noise_type",
        label="Noise Type",
        choices=("gaussian", "uniform", "laplace"),
        selected="gaussian",
    ),
    SliderParam(
        id="noise_scale",
        label=" $ \\text{Noise Scale }( \\sigma ) $ ",
        min=0.0,
        max=2.0,
        value=1.0,
        step=0.01,
    ),
    NumericParam(
        id="seed",
        label="Random Seed",
        value=42,
        min=0,
        max=99999,
        step=1,
    ),
]


def _get_parameterization_func(expr: str) -> Callable[[np.ndarray], np.ndarray]:
    match expr:
        case "t":
            return lambda t: t
        case "t^2":
            return lambda t: t ** 2
        case "sqrt(t)":
            return np.sqrt
        case _:
            raise ValueError(f"Unknown parameterization: '{expr}'")


def _sample_noise(
    rng: np.random.Generator,
    n: int,
    sigma: float,
    method: str,
) -> np.ndarray:
    match method:
        case "gaussian":
            return rng.normal(0, sigma, (n, 2))
        case "uniform":
            return rng.uniform(-sigma, sigma, (n, 2))
        case "laplace":
            return rng.laplace(0, sigma, (n, 2))
        case _:
            raise ValueError(f"Unknown noise type: '{method}'")


def generate(params: dict) -> np.ndarray:
    rng = np.random.default_rng(int(params["seed"]))

    n = params["n_points"]
    v0 = np.array([params["v0_x"], params["v0_y"]], dtype=float)
    v1 = np.array([params["v1_x"], params["v1_y"]], dtype=float)

    f = _get_parameterization_func(params["parameterization"])

    t = rng.uniform(0, 1, n)
    f_t = f(t)
    
    v_t = (1 - f_t)[:, np.newaxis] * v0 + f_t[:, np.newaxis] * v1

    noise = _sample_noise(rng, n, params["noise_scale"], params["noise_type"])
    return v_t + noise


def result(params: dict, modules: Any = None, module_id: Any = None):
    return DatasetResult(
        params=params,
        module_id=module_id,
        modules=modules,
        label=LABEL,
        data=generate(params),
    )

