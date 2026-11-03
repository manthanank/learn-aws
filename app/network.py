"""VPC address planning with the rules AWS applies to every subnet."""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass

AWS_RESERVED_PER_SUBNET = 5
MIN_PREFIX = 16  # largest VPC or subnet AWS accepts (/16)
MAX_PREFIX = 28  # smallest VPC or subnet AWS accepts (/28)

TIER_ROUTES = {
    "public": "0.0.0.0/0 -> internet gateway",
    "private": "0.0.0.0/0 -> NAT gateway in the same AZ",
    "isolated": "local VPC route only",
}


@dataclass(frozen=True)
class Subnet:
    tier: str
    az: str
    cidr: str
    usable: int
    default_route: str


def _network(cidr: str) -> ipaddress.IPv4Network:
    try:
        net = ipaddress.IPv4Network(cidr, strict=True)
    except ValueError as exc:
        raise ValueError(f"{cidr!r} is not a valid IPv4 network address: {exc}") from exc
    if not MIN_PREFIX <= net.prefixlen <= MAX_PREFIX:
        raise ValueError(f"AWS accepts /{MIN_PREFIX} to /{MAX_PREFIX}, got /{net.prefixlen}")
    return net


def usable_addresses(cidr: str) -> int:
    """Addresses you can assign in an AWS subnet: the block size minus five."""
    return _network(cidr).num_addresses - AWS_RESERVED_PER_SUBNET


def reserved_addresses(cidr: str) -> dict[str, str]:
    """The five addresses AWS keeps in every subnet, and what each one is for."""
    net = _network(cidr)
    return {
        "network": str(net.network_address),
        "vpc_router": str(net.network_address + 1),
        "dns": str(net.network_address + 2),
        "reserved": str(net.network_address + 3),
        "broadcast": str(net.broadcast_address),
    }


def overlaps(a: str, b: str) -> bool:
    return ipaddress.IPv4Network(a).overlaps(ipaddress.IPv4Network(b))


def plan_subnets(
    vpc_cidr: str,
    azs: list[str],
    *,
    new_prefix: int = 20,
    tiers: tuple[str, ...] = ("public", "private", "isolated"),
) -> list[Subnet]:
    """Carve ``vpc_cidr`` into one subnet per tier per AZ.

    Subnets are taken in order, tier by tier, so index ``t * len(azs) + a``
    belongs to tier ``t`` in AZ ``a``. The Terraform module in
    ``infra/terraform/vpc`` uses the same ordering with ``cidrsubnet()``,
    so both produce identical plans.
    """
    vpc = _network(vpc_cidr)
    if not azs:
        raise ValueError("at least one Availability Zone is required")
    if len(set(azs)) != len(azs):
        raise ValueError("Availability Zones must be unique")
    if not vpc.prefixlen < new_prefix <= MAX_PREFIX:
        raise ValueError(f"subnet prefix must be between /{vpc.prefixlen + 1} and /{MAX_PREFIX}")
    unknown = [t for t in tiers if t not in TIER_ROUTES]
    if unknown:
        raise ValueError(f"unknown tier(s): {', '.join(unknown)}")

    needed = len(tiers) * len(azs)
    blocks = vpc.subnets(new_prefix=new_prefix)
    available = 2 ** (new_prefix - vpc.prefixlen)
    if needed > available:
        raise ValueError(
            f"{vpc_cidr} holds {available} /{new_prefix} subnets, but {needed} are needed"
        )

    plan: list[Subnet] = []
    for tier in tiers:
        for az in azs:
            block = next(blocks)
            plan.append(
                Subnet(
                    tier=tier,
                    az=az,
                    cidr=str(block),
                    usable=block.num_addresses - AWS_RESERVED_PER_SUBNET,
                    default_route=TIER_ROUTES[tier],
                )
            )
    return plan
