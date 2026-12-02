from logging import getLogger

import numpy as np
import plotly.graph_objects as go
from zen_mapper.types import MapperResult
from scipy.stats import gaussian_kde

from Helpers.param import SliderParam
from Helpers.results import (
    Context,
)

logger = getLogger(__name__)

DESCRIPTION = """
We plot an approximation of the datasets lens pdf.
"""

LABEL = "Filter PDF"
PARAMS = [
            SliderParam(
                id="resolution",
                label="PDF Resolution",
                min=10,
                max=500,
                value=100,
                step=1,
            ),
        ]
SUPPORTED_FILTER_MOD_IDS = [
    "pca_projection",
]


def render_plotly(ctx: Context, mapper_result: MapperResult, params: dict):
    assert ctx.filter is not None
    assert ctx.coverer is not None

    data = ctx.filter.filtered_data.flatten()
    kde = gaussian_kde(data)
    gap = data.min() - data.max()
    x = np.linspace(data.min() - 1, data.max() + 1, params["resolution"])
    y = kde(x)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            line=dict(shape="spline"),
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(70,130,180,0.3)",
            name=f"{ctx.dataset.label} through {ctx.filter.label}-Filter PDF",
        ),
    )
    fig.update_layout(
        title_text=f"{LABEL}",
        yaxis=dict(scaleanchor="x", scaleratio=1),
    )

    return fig
