import json
from pathlib import Path

import pytest

from app.iam import (
    ALLOW,
    EXPLICIT_DENY,
    IMPLICIT_DENY,
    Request,
    conditions_match,
    evaluate,
    substitute_variables,
    wildcard_match,
)

POLICIES = Path(__file__).resolve().parent.parent / "policies"
DEV = "arn:aws:iam::111122223333:user/alice"
TLS = {"aws:SecureTransport": "true", "aws:username": "alice"}


def load(name: str) -> dict:
    return json.loads((POLICIES / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def developer():
    return load("developer-orders-read.json")


def test_every_policy_file_is_valid_json_with_the_current_version():
    for path in POLICIES.glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert doc["Version"] == "2012-10-17", path.name
        assert doc["Statement"], path.name


@pytest.mark.parametrize(
    ("pattern", "value", "case_sensitive", "expected"),
    [
        ("s3:Get*", "s3:GetObject", False, True),
        ("s3:get*", "s3:GetObject", False, True),  # actions ignore case
        ("arn:aws:s3:::Bucket/*", "arn:aws:s3:::bucket/a", True, False),  # ARNs do not
        ("arn:aws:s3:::b/report-202?.csv", "arn:aws:s3:::b/report-2026.csv", True, True),
        ("arn:aws:s3:::b/*", "arn:aws:s3:::b/deep/nested/key", True, True),
        ("arn:aws:s3:::b.c/*", "arn:aws:s3:::bxc/key", True, False),  # dot is literal
    ],
)
def test_wildcards(pattern, value, case_sensitive, expected):
    assert wildcard_match(pattern, value, case_sensitive=case_sensitive) is expected


def test_policy_variables_are_substituted_and_missing_ones_stay():
    assert substitute_variables("home/${aws:username}/*", {"aws:username": "bob"}) == "home/bob/*"
    assert substitute_variables("home/${aws:username}/*", {}) == "home/${aws:username}/*"


def test_reads_reports_and_own_home_only(developer):
    ok = Request("s3:GetObject", "arn:aws:s3:::orders-prod/home/alice/notes.txt", DEV, TLS)
    other = Request("s3:GetObject", "arn:aws:s3:::orders-prod/home/bob/notes.txt", DEV, TLS)
    report = Request("s3:GetObject", "arn:aws:s3:::orders-prod/reports/q3.csv", DEV, TLS)
    assert evaluate(ok, [developer]).effect == ALLOW
    assert evaluate(report, [developer]).effect == ALLOW
    assert evaluate(other, [developer]).effect == IMPLICIT_DENY


def test_explicit_deny_beats_allow_when_tls_is_off(developer):
    req = Request("s3:GetObject", "arn:aws:s3:::orders-prod/reports/q3.csv", DEV,
                  {"aws:SecureTransport": "false"})
    decision = evaluate(req, [developer])
    assert decision.effect == EXPLICIT_DENY
    assert decision.sid == "DenyWithoutTls"


def test_list_bucket_needs_a_matching_prefix_condition(developer):
    bucket = "arn:aws:s3:::orders-prod"
    good = Request("s3:ListBucket", bucket, DEV, {**TLS, "s3:prefix": "reports/2026/"})
    bad = Request("s3:ListBucket", bucket, DEV, {**TLS, "s3:prefix": "home/bob/"})
    missing = Request("s3:ListBucket", bucket, DEV, TLS)
    assert evaluate(good, [developer]).allowed
    assert not evaluate(bad, [developer]).allowed
    assert not evaluate(missing, [developer]).allowed


def test_put_requires_kms_header(developer):
    key = "arn:aws:s3:::orders-prod/home/alice/upload.bin"
    with_kms = {**TLS, "s3:x-amz-server-side-encryption": "aws:kms"}
    assert evaluate(Request("s3:PutObject", key, DEV, with_kms), [developer]).allowed
    assert not evaluate(Request("s3:PutObject", key, DEV, TLS), [developer]).allowed


def test_negated_operator_is_true_when_key_is_missing():
    cond = {"StringNotEquals": {"aws:RequestedRegion": ["us-east-1"]}}
    assert conditions_match(cond, {}) is True
    assert conditions_match(cond, {"aws:RequestedRegion": "us-east-1"}) is False


def test_if_exists_and_null_operators():
    if_exists = {"StringEqualsIfExists": {"ec2:InstanceType": ["t4g.micro"]}}
    assert conditions_match(if_exists, {}) is True
    assert conditions_match(if_exists, {"ec2:InstanceType": "m7i.48xlarge"}) is False
    null = {"Null": {"aws:MultiFactorAuthAge": "true"}}
    assert conditions_match(null, {}) is True
    assert conditions_match(null, {"aws:MultiFactorAuthAge": "30"}) is False


def test_ip_and_numeric_conditions():
    cond = {"IpAddress": {"aws:SourceIp": "203.0.113.0/24"},
            "NumericLessThan": {"aws:MultiFactorAuthAge": "3600"}}
    assert conditions_match(cond, {"aws:SourceIp": "203.0.113.9", "aws:MultiFactorAuthAge": "60"})
    assert not conditions_match(cond, {"aws:SourceIp": "198.51.100.1",
                                       "aws:MultiFactorAuthAge": "60"})


def test_scp_region_guard_blocks_unapproved_regions_but_not_global_services():
    admin = {"Version": "2012-10-17",
             "Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    scps = [[load("scp-full-access.json"), load("scp-region-guard.json")]]
    role = "arn:aws:iam::111122223333:role/Deployer"
    tokyo = Request("ec2:RunInstances", "*", role, {"aws:RequestedRegion": "ap-northeast-1",
                                                     "aws:PrincipalArn": role})
    iam_call = Request("iam:CreateRole", "*", role, {"aws:RequestedRegion": "us-east-1",
                                                     "aws:PrincipalArn": role})
    dublin = Request("ec2:RunInstances", "*", role, {"aws:RequestedRegion": "eu-west-1",
                                                     "aws:PrincipalArn": role})
    assert evaluate(tokyo, [admin], scps=scps).effect == EXPLICIT_DENY
    assert evaluate(iam_call, [admin], scps=scps).allowed
    assert evaluate(dublin, [admin], scps=scps).allowed


def test_break_glass_role_is_exempt_from_region_guard():
    admin = {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    role = "arn:aws:iam::111122223333:role/OrgBreakGlass"
    req = Request("ec2:RunInstances", "*", role,
                  {"aws:RequestedRegion": "ap-northeast-1", "aws:PrincipalArn": role})
    scps = [[load("scp-full-access.json"), load("scp-region-guard.json")]]
    assert evaluate(req, [admin], scps=scps).allowed


def test_scp_levels_must_each_allow():
    allow_s3 = {"Statement": [{"Effect": "Allow", "Action": "s3:*", "Resource": "*"}]}
    allow_ec2 = {"Statement": [{"Effect": "Allow", "Action": "ec2:*", "Resource": "*"}]}
    admin = {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    req = Request("s3:GetObject", "arn:aws:s3:::b/k", DEV)
    decision = evaluate(req, [admin], scps=[allow_s3, allow_ec2])
    assert decision.effect == IMPLICIT_DENY
    assert "level 1" in decision.reason


def test_permissions_boundary_caps_an_admin_policy():
    admin = {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    boundary = load("boundary-app-team.json")
    sqs = Request("sqs:SendMessage", "arn:aws:sqs:us-east-1:111122223333:jobs", DEV)
    ec2 = Request("ec2:RunInstances", "*", DEV)
    iam_call = Request("iam:AttachRolePolicy", "*", DEV)
    assert evaluate(sqs, [admin], permissions_boundary=boundary).allowed
    assert evaluate(ec2, [admin], permissions_boundary=boundary).effect == IMPLICIT_DENY
    assert evaluate(iam_call, [admin], permissions_boundary=boundary).effect == EXPLICIT_DENY


def test_boundary_alone_grants_nothing():
    boundary = load("boundary-app-team.json")
    req = Request("s3:GetObject", "arn:aws:s3:::b/k", DEV)
    assert evaluate(req, [], permissions_boundary=boundary).effect == IMPLICIT_DENY


def test_session_policy_narrows_an_assumed_role():
    role_policy = {"Statement": [{"Effect": "Allow", "Action": "s3:*", "Resource": "*"}]}
    session = {"Statement": [{"Effect": "Allow", "Action": "s3:GetObject", "Resource": "*"}]}
    get = Request("s3:GetObject", "arn:aws:s3:::b/k", DEV)
    put = Request("s3:PutObject", "arn:aws:s3:::b/k", DEV)
    assert evaluate(get, [role_policy], session_policy=session).allowed
    assert not evaluate(put, [role_policy], session_policy=session).allowed


def test_cross_account_needs_both_sides():
    bucket_policy = load("bucket-orders-prod.json")
    analyst = "arn:aws:iam::222233334444:role/analytics"
    ctx = {"aws:PrincipalOrgID": "o-a1b2c3d4e5"}
    req = Request("s3:GetObject", "arn:aws:s3:::orders-prod/reports/q3.csv", analyst, ctx)
    reader = {"Statement": [{"Effect": "Allow", "Action": "s3:GetObject",
                             "Resource": "arn:aws:s3:::orders-prod/*"}]}
    assert evaluate(req, [reader], resource_policy=bucket_policy, same_account=False).allowed
    no_identity = evaluate(req, [], resource_policy=bucket_policy, same_account=False)
    assert no_identity.effect == IMPLICIT_DENY
    assert "identity" in no_identity.reason


def test_resource_policy_deny_for_principals_outside_the_org():
    bucket_policy = load("bucket-orders-prod.json")
    outsider = "arn:aws:iam::999988887777:user/mallory"
    reader = {"Statement": [{"Effect": "Allow", "Action": "s3:*", "Resource": "*"}]}
    req = Request("s3:GetObject", "arn:aws:s3:::orders-prod/reports/q3.csv", outsider,
                  {"aws:PrincipalOrgID": "o-zzzzzzzzzz"})
    decision = evaluate(req, [reader], resource_policy=bucket_policy, same_account=False)
    assert decision.effect == EXPLICIT_DENY
    assert decision.sid == "DenyOutsideOrg"


def test_same_account_resource_policy_is_enough_on_its_own():
    bucket_policy = {"Statement": [{"Effect": "Allow", "Principal": {"AWS": DEV},
                                    "Action": "s3:GetObject", "Resource": "arn:aws:s3:::b/*"}]}
    req = Request("s3:GetObject", "arn:aws:s3:::b/k", DEV)
    decision = evaluate(req, [], resource_policy=bucket_policy)
    assert decision.allowed
    assert "resource" in decision.reason


def test_oidc_trust_policy_pins_repository_and_branch():
    trust = load("trust-github-oidc.json")
    provider = "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
    role = "arn:aws:iam::111122223333:role/deploy"
    base = {"token.actions.githubusercontent.com:aud": "sts.amazonaws.com"}
    main = {**base, "token.actions.githubusercontent.com:sub":
            "repo:TheLearningHubOrg/learn-aws:ref:refs/heads/main"}
    fork = {**base, "token.actions.githubusercontent.com:sub":
            "repo:someone/learn-aws:ref:refs/heads/main"}
    ok = Request("sts:AssumeRoleWithWebIdentity", role, provider, main)
    bad = Request("sts:AssumeRoleWithWebIdentity", role, provider, fork)
    assert evaluate(ok, [], resource_policy=trust).allowed
    assert not evaluate(bad, [], resource_policy=trust).allowed


def test_unknown_operator_raises():
    with pytest.raises(ValueError, match="unsupported"):
        conditions_match({"DateGreaterThan": {"aws:CurrentTime": "2026-01-01"}},
                         {"aws:CurrentTime": "2026-06-01"})


def test_not_resource_matches_everything_except_the_listed_arns():
    policy = {"Statement": [{"Effect": "Allow", "Action": "s3:GetObject",
                             "NotResource": "arn:aws:s3:::secrets/*"}]}
    assert evaluate(Request("s3:GetObject", "arn:aws:s3:::public/a"), [policy]).allowed
    assert not evaluate(Request("s3:GetObject", "arn:aws:s3:::secrets/a"), [policy]).allowed
