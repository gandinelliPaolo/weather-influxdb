from dataclasses import dataclass


@dataclass(frozen=True)
class ClusteringResult:
    """One cluster found in one batch: a group of similar values.

    A value object: four numbers with a name each, instead of a dictionary or
    a tuple. It works for any measurement (temperature, humidity, ...).

    Attributes:
        centroid: the recurring value the cluster is built around.
        mean: average of the values in the cluster.
        maximum: highest value in the cluster.
        minimum: lowest value in the cluster.
    """

    centroid: float
    mean: float
    maximum: float
    minimum: float
