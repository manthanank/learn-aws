import pytest

from app.network import overlaps, plan_subnets, reserved_addresses, usable_addresses

AZS = ["us-east-1a", "us-east-1b", "us-east-1c"]


@pytest.mark.parametrize(
    ("cidr", "usable"),
    [("10.0.0.0/16", 65531), ("10.0.0.0/20", 4091), ("10.0.0.0/24", 251), ("10.0.0.0/28", 11)],
)
def test_usable_addresses_subtract_the_five_aws_reserves(cidr, usable):
    assert usable_addresses(cidr) == usable


@pytest.mark.parametrize("cidr", ["10.0.0.0/15", "10.0.0.0/29", "10.0.0.1/24", "not-a-cidr"])
def test_rejects_sizes_aws_does_not_accept_and_host_bits(cidr):
    with pytest.raises(ValueError):
        usable_addresses(cidr)


def test_reserved_addresses_in_a_slash_24():
    assert reserved_addresses("10.0.1.0/24") == {
        "network": "10.0.1.0",
        "vpc_router": "10.0.1.1",
        "dns": "10.0.1.2",
        "reserved": "10.0.1.3",
        "broadcast": "10.0.1.255",
    }


def test_three_tier_plan_matches_the_terraform_module():
    plan = plan_subnets("10.0.0.0/16", AZS, new_prefix=20)
    assert [s.cidr for s in plan] == [
        "10.0.0.0/20", "10.0.16.0/20", "10.0.32.0/20",
        "10.0.48.0/20", "10.0.64.0/20", "10.0.80.0/20",
        "10.0.96.0/20", "10.0.112.0/20", "10.0.128.0/20",
    ]
    assert [s.tier for s in plan[:3]] == ["public"] * 3
    assert plan[3].az == "us-east-1a"
    assert plan[3].usable == 4091
    assert "NAT" in plan[4].default_route
    assert plan[8].default_route == "local VPC route only"


def test_no_two_planned_subnets_overlap():
    plan = plan_subnets("10.20.0.0/16", AZS, new_prefix=22)
    cidrs = [s.cidr for s in plan]
    for i, a in enumerate(cidrs):
        for b in cidrs[i + 1:]:
            assert not overlaps(a, b)


def test_plan_fails_when_the_vpc_is_too_small():
    with pytest.raises(ValueError, match="holds 4"):
        plan_subnets("10.0.0.0/24", AZS, new_prefix=26)


@pytest.mark.parametrize(
    ("azs", "prefix", "message"),
    [
        ([], 20, "at least one"),
        (["a", "a"], 20, "unique"),
        (AZS, 16, "between"),
        (AZS, 29, "between"),
    ],
)
def test_plan_input_validation(azs, prefix, message):
    with pytest.raises(ValueError, match=message):
        plan_subnets("10.0.0.0/16", azs, new_prefix=prefix)


def test_unknown_tier_is_rejected():
    with pytest.raises(ValueError, match="unknown tier"):
        plan_subnets("10.0.0.0/16", AZS, tiers=("public", "dmz"))


def test_overlap_detection():
    assert overlaps("10.0.0.0/16", "10.0.128.0/17")
    assert not overlaps("10.0.0.0/16", "10.1.0.0/16")
