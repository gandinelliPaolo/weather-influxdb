import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans

from .clustering_result import ClusteringResult


class IncrementalClusterer:
    """Groups values into recurring values, one batch of data at a time.

    *Wrapper* of scikit-learn's ``MiniBatchKMeans``: callers only call
    :meth:`update`, without knowing about ``fit`` and ``partial_fit``.

    It keeps one model across calls. The first :meth:`update` fits the model;
    each later one refines it with the new data (``partial_fit``), so the
    centroids move gradually instead of starting from scratch. Comparing the
    centroids after each batch shows how the recurring values change.

    Args:
        num_clusters: how many recurring values to look for.
        batch_size: mini-batch size of the underlying k-means.
        max_iter: iterations of the first fit.
        random_state: seed, so that runs are reproducible.
    """

    def __init__(
        self,
        num_clusters: int = 4,
        batch_size: int = 50,
        max_iter: int = 300,
        random_state: int = 2025,
    ) -> None:
        self.model = MiniBatchKMeans(
            n_clusters=num_clusters,
            batch_size=batch_size,
            max_iter=max_iter,
            random_state=random_state,
        )
        self._fitted = False

    def update(self, values: pd.Series) -> list[ClusteringResult]:
        """Learn from a new batch and describe the clusters of that batch.

        Returns:
            The clusters of this batch, sorted from the lowest centroid to the
            highest; an empty list if the batch is empty (the model is then
            left unchanged).
        """
        if values.empty:
            return []

        data = values.to_numpy(dtype=float).reshape(-1, 1)
        if self._fitted:
            self.model.partial_fit(data)
        else:
            self.model.fit(data)
            self._fitted = True

        labels = self.model.predict(data)
        centroids = self.model.cluster_centers_.reshape(-1)
        clusters = []
        for cluster_id in np.unique(labels):
            members = data[labels == cluster_id, 0]
            clusters.append(ClusteringResult(
                centroid=float(centroids[cluster_id]),
                mean=float(members.mean()),
                maximum=float(members.max()),
                minimum=float(members.min()),
            ))
        return sorted(clusters, key=lambda cluster: cluster.centroid)
