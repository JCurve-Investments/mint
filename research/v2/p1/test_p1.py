"""V2-P1 helper tests. Run: python3 -m pytest research/v2/p1 -q"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, vol as V, shock as S


def test_classify_boundaries():
    assert S.classify(2.0, -0.002) == "hawkish" and S.classify(2.0, 0.002) == "growth"
    assert S.classify(-2.0, 0.002) == "dovish" and S.classify(-2.0, -0.002) == "riskoff"
    assert S.classify(0.5, 0.01) == "unclassified" and S.classify(3.0, 0.0005) == "unclassified"


def test_holm():
    a = C.holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": float("nan")})
    assert math.isclose(a["a"], 0.03) and math.isclose(a["c"], 0.06) and math.isclose(a["b"], 0.06) and math.isnan(a["d"])


def test_walk_forward_uses_only_the_past():
    rng = np.random.default_rng(0)
    y = np.abs(rng.normal(size=600)); X = V.har_design(y); ok = np.isfinite(X).all(1)
    f1 = V.walk_forward(X, y, ok)
    y2 = y.copy(); y2[400:] = 99.0  # change the future: forecasts up to day 400 must not move
    X2 = V.har_design(y2); f2 = V.walk_forward(X2, y2, np.isfinite(X2).all(1))
    assert np.allclose(f1[:401], f2[:401], equal_nan=True)


def test_logistic_recovers_sign():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(2000, 1)); y = (rng.random(2000) < 1 / (1 + np.exp(-2 * X[:, 0]))).astype(float)
    w = C.logistic_fit(X, y, C=10.0)
    assert w[1] > 1.5


def test_bootstrap_p_direction():
    assert C.block_boot_p(np.full(100, 0.01) + np.random.default_rng(2).normal(0, 0.001, 100), 10)[0] < 0.01
