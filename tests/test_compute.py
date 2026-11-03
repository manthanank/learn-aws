import pytest

from app.compute import (
    lambda_concurrency,
    lambda_gb_seconds,
    parse_instance_type,
    target_tracking_capacity,
)


def test_parse_graviton_type():
    t = parse_instance_type("m7g.large")
    assert (t.family, t.generation, t.size, t.architecture) == ("m", 7, "large", "arm64")
    assert t.family_description == "general purpose"
    assert t.attributes == ["AWS Graviton (arm64) processor"]


def test_parse_multi_attribute_and_flex_types():
    gn = parse_instance_type("c7gn.16xlarge")
    assert gn.attributes == ["AWS Graviton (arm64) processor", "enhanced networking bandwidth"]
    flex = parse_instance_type("m7i-flex.xlarge")
    assert flex.flex is True
    assert flex.architecture == "x86_64"
    assert parse_instance_type("inf2.xlarge").family == "inf"
    assert parse_instance_type("trn1.32xlarge").family_description == "AWS Trainium training"


@pytest.mark.parametrize("bad", ["", "m7g", "large.m7g", "m.large"])
def test_parse_rejects_garbage(bad):
    with pytest.raises(ValueError):
        parse_instance_type(bad)


@pytest.mark.parametrize(
    ("current", "metric", "target", "expected"),
    [
        (4, 80, 50, 7),
        (4, 50, 50, 4),
        (10, 20, 50, 4),
        (10, 99, 50, 12),
        (2, 1, 50, 2),
    ],
)
def test_target_tracking(current, metric, target, expected):
    # (4, 80, 50): ceil(4 * 80 / 50) = ceil(6.4) = 7; the last two hit max and min.
    assert target_tracking_capacity(current, metric, target, minimum=2, maximum=12) == expected


def test_target_tracking_from_zero_and_bad_input():
    assert target_tracking_capacity(0, 10, 50, minimum=0, maximum=5) == 1
    assert target_tracking_capacity(0, 0, 50, minimum=0, maximum=5) == 0
    with pytest.raises(ValueError):
        target_tracking_capacity(1, 1, 0, minimum=0, maximum=1)
    with pytest.raises(ValueError):
        target_tracking_capacity(1, 1, 1, minimum=3, maximum=1)


def test_lambda_concurrency_is_littles_law():
    assert lambda_concurrency(500, 200) == 100
    assert lambda_concurrency(1, 1) == 1
    assert lambda_concurrency(0, 300) == 0
    with pytest.raises(ValueError):
        lambda_concurrency(-1, 10)


def test_gb_seconds():
    # 1M invocations x 120 ms x 512 MB = 60,000 GB-s
    assert lambda_gb_seconds(1_000_000, 120, 512) == pytest.approx(60_000)
    # durations round up to the next millisecond
    assert lambda_gb_seconds(1000, 0.4, 1024) == pytest.approx(1.0)
    with pytest.raises(ValueError):
        lambda_gb_seconds(1, 1, 64)
