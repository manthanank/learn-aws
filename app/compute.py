"""Capacity arithmetic for EC2, Auto Scaling and Lambda."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

# Letters after the generation number in an instance type name.
ATTRIBUTES = {
    "a": "AMD processor",
    "g": "AWS Graviton (arm64) processor",
    "i": "Intel processor",
    "d": "local NVMe instance storage",
    "n": "enhanced networking bandwidth",
    "e": "extra memory or storage",
    "z": "high single-core frequency",
    "b": "higher EBS bandwidth",
    "q": "Qualcomm inference accelerators",
}

FAMILIES = {
    "t": "burstable general purpose",
    "m": "general purpose",
    "c": "compute optimized",
    "r": "memory optimized",
    "x": "memory optimized (very large memory)",
    "i": "storage optimized (NVMe)",
    "d": "dense HDD storage",
    "p": "GPU training",
    "g": "GPU graphics and inference",
    "inf": "AWS Inferentia inference",
    "trn": "AWS Trainium training",
}

_TYPE = re.compile(
    r"^(?P<family>[a-z]+?)(?P<gen>\d+)(?P<attrs>[a-z]*)(?P<flex>-flex)?\.(?P<size>[a-z0-9]+)$"
)


@dataclass(frozen=True)
class InstanceType:
    name: str
    family: str
    family_description: str
    generation: int
    attributes: list[str]
    flex: bool
    size: str
    architecture: str


def parse_instance_type(name: str) -> InstanceType:
    """Split a name such as ``m7g.large`` or ``c7i-flex.xlarge`` into its parts."""
    match = _TYPE.match(name.strip().lower())
    if not match:
        raise ValueError(f"{name!r} does not look like an EC2 instance type")
    attrs = match["attrs"]
    family = match["family"]
    return InstanceType(
        name=name,
        family=family,
        family_description=FAMILIES.get(family, "specialised"),
        generation=int(match["gen"]),
        attributes=[ATTRIBUTES.get(ch, f"attribute '{ch}'") for ch in attrs],
        flex=match["flex"] is not None,
        size=match["size"],
        architecture="arm64" if "g" in attrs else "x86_64",
    )


def target_tracking_capacity(
    current: int, metric: float, target: float, *, minimum: int, maximum: int
) -> int:
    """Capacity a target-tracking policy aims for: keep metric/instance near target.

    The real service also applies warm-up time and scales in more slowly than
    it scales out; this function shows only the proportional core.
    """
    if target <= 0:
        raise ValueError("target must be positive")
    if not 0 <= minimum <= maximum:
        raise ValueError("need 0 <= minimum <= maximum")
    if current == 0:
        return max(minimum, 1 if metric > 0 else 0)
    wanted = math.ceil(current * metric / target)
    return max(minimum, min(maximum, wanted))


def lambda_concurrency(requests_per_second: float, avg_duration_ms: float) -> int:
    """Little's law: environments busy at once = arrival rate x time in system."""
    if requests_per_second < 0 or avg_duration_ms < 0:
        raise ValueError("inputs must be non-negative")
    return math.ceil(requests_per_second * avg_duration_ms / 1000)


def lambda_gb_seconds(invocations: int, avg_duration_ms: float, memory_mb: int) -> float:
    """Billed compute in GB-seconds (Lambda bills duration per millisecond)."""
    if not 128 <= memory_mb <= 10240:
        raise ValueError("Lambda memory is 128-10240 MB")
    billed_ms = math.ceil(avg_duration_ms)
    return invocations * (billed_ms / 1000) * (memory_mb / 1024)
