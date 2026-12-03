from typing import Any, Tuple

import numpy as np
from pandas import Interval

from Helpers.param import SliderParam
from Helpers.results import CovererResult, DatasetResult, FilterResult

from scipy.stats import anderson
from sklearn.mixture import GaussianMixture
from dataclasses import dataclass, field

import heapq

LABEL = "G-Mapper"
DESCRIPTION = """
The cover adapted from Alvarado et. al.

This cover splits intervals using the Anderson-Darling criterion.
"""
ACCEPTS_DIM = 1
PARAMS = [
    SliderParam(
        id="max_intervals",
        label="Max Intervals",
        min=1,
        max=100,
        value=10,
        step=1,
    ),
    SliderParam(
        id="g_overlap",
        label="g-overlap",
        min=0.0,
        max=1,
        value=0.2,
        step=0.01,
    ),
    SliderParam(
        id="ad_threshold",
        label="Anderson-Darling threshold",
        min=0,
        max=50,
        value=4.5,
        step=0.1
    ),
]



class GInterval(Interval):
    """A G-Mapper interval."""

    __slots__ = ("members", "filtered_data", "ad_score")

    def __init__(self, members, left, right, filtered_data, closed="both"):
        super().__init__(left, right, 'both')   # talk to pandas Interval
        self.members = np.asarray(members)
        self.filtered_data = np.asarray(filtered_data)
        self.ad_score = self._ad_statistic()

    def _ad_statistic(self, min_size: int = 10) -> float:
        n = len(self.members)
        if n < min_size:
            return 0.0
        a2 = anderson(self.filtered_data[self.members], method="interpolate")
        return float(a2.statistic * (1 + 4 / n - 25 / n**2)) #type: ignore

    def __lt__(self, other):
        if not isinstance(other, GInterval):
            return NotImplemented

        # reversed on purpose so the min-heap pops the biggest
        return self.ad_score > other.ad_score

    def __reduce__(self):
        return (type(self),
                (self.members, self.left, self.right,
                 self.filtered_data, self.closed))



def _split(interval: GInterval, filtered_data: np.ndarray, g_overlap: float, seed: int = 137) -> tuple[GInterval, GInterval] | None:
    member_data = filtered_data[np.flatnonzero(interval.members)]
    mean, std = np.mean(member_data), np.std(member_data)
    m = np.sqrt(2 / np.pi) * std
    c1, c2 = mean + m, mean - m

    gmm = GaussianMixture(
        n_components=2,
        means_init=[[c1], [c2]],
        random_state=seed,
    )

    gmm_result = gmm.fit(member_data.reshape(-1,1))


    # assumes 1D
    means: np.ndarray = gmm_result.means_.flatten() #type: ignore
    covariances: np.ndarray = gmm_result.covariances_.flatten() #type: ignore

    index = np.argsort(means)
    left_mean, right_mean = means[index]
    left_std, right_std = np.sqrt(covariances[index])



    # ========== left, new lower, new upper, right ==========

    new_upper_bound = min(
                            left_mean
                            + (1 + g_overlap)
                            * left_std
                            / (left_std + right_std)
                            * (right_mean - left_mean),
                            right_mean
                        )

    new_lower_bound = max(
                            right_mean
                            - (1 + g_overlap)
                            * right_std
                            / (left_std + right_std)
                            * (right_mean - left_mean),
                            left_mean
                        )

    if new_upper_bound >= interval.right:
        return None

    if new_lower_bound <= interval.left:
        return None


    left_mask = (filtered_data >= interval.left) & (filtered_data <= new_upper_bound) 

    right_mask = (filtered_data >= new_lower_bound) & (filtered_data <= interval.right)

    # make new intervals

    new_left_interval = GInterval(
            left=interval.left,
            right=new_upper_bound,
            members=left_mask,
            filtered_data=filtered_data
            )

    new_right_interval = GInterval(
            left=new_lower_bound, 
            right=interval.right,
            members=right_mask,
            filtered_data=filtered_data
            )

    return new_left_interval, new_right_interval


def cover(
    data: DatasetResult,
    filtered: FilterResult,
    params: dict,
    modules: Any,
    module_id: Any,
    cluster_params: dict,
):

    data = data.data #type: ignore
    filtered_data = filtered.filtered_data.flatten() #type: ignore
    max_intervals = params["max_intervals"]
    g_overlap = params["g_overlap"]
    ad_threshold = params["ad_threshold"]


    # initial interval
    cover: list[GInterval] = []
    initial_interval = GInterval(
            left=np.min(filtered_data),
            right=np.max(filtered_data), 
            members=[True]*len(filtered_data), 
            filtered_data=filtered_data
        )

    heapq.heappush(cover, initial_interval)
    
    while True:
        if len(cover) >= max_intervals:
            break

        if float(cover[0].ad_score) < ad_threshold:
            # largest ad_score is below threshold
            break

        interval = heapq.heappop(cover)

        new_intervals = _split(interval, filtered_data, g_overlap)
        if new_intervals is None:
            interval.ad_score = -np.inf
            heapq.heappush(cover, interval)
            continue

        for i in new_intervals:
            heapq.heappush(cover, i)

    # cover is now populated
    intervals = cover
    cover_elements = [np.flatnonzero(interval.members) for interval in cover]
    ad_scores = [float(x.ad_score) for x in intervals]
    print(f"ad scores: {ad_scores}")
        

    return cover_elements, intervals, ad_scores

    # for xmeans we need the clusterer so we would use context to define clusterer=ctx.clusterer.clusterer


def result(
    data: DatasetResult,
    filtered: FilterResult,
    params: dict,
    modules: Any,
    module_id: Any,
    cluster_params: dict,
):
    cover_elements, intervals, ad_scores = cover(data, filtered, params, modules, module_id, cluster_params)

    return CovererResult(
        params=params,
        module_id=module_id,
        modules=modules,
        label=LABEL,
        cover=cover_elements,
        intervals=intervals, #type:ignore
        ad_scores=ad_scores,
    )
