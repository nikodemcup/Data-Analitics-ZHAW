"""Modeling utilities: classification and clustering wrappers (skeletons)."""
from typing import Tuple
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_validate
from sklearn.cluster import KMeans


def train_classifiers(X, y, cv=5):
    results = {}
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    rf = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=100))
    for name, model in [('logistic', lr), ('random_forest', rf)]:
        cv_res = cross_validate(model, X, y, cv=cv, scoring=['accuracy','precision','recall'], return_train_score=False)
        results[name] = cv_res
    return results


def run_kmeans(X, k=3, random_state=42) -> Tuple[KMeans, np.ndarray]:
    kmeans = KMeans(n_clusters=k, random_state=random_state)
    labels = kmeans.fit_predict(X)
    return kmeans, labels
