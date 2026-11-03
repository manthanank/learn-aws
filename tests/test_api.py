import json
from pathlib import Path

import boto3
import pytest
from botocore.exceptions import NoCredentialsError
from botocore.stub import Stubber
from fastapi.testclient import TestClient

from app.main import app, get_sts_client

POLICIES = Path(__file__).resolve().parent.parent / "policies"


@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_simulate_explicit_deny(client):
    policy = json.loads((POLICIES / "developer-orders-read.json").read_text(encoding="utf-8"))
    body = {
        "action": "s3:GetObject",
        "resource": "arn:aws:s3:::orders-prod/reports/q3.csv",
        "principal": "arn:aws:iam::111122223333:user/alice",
        "context": {"aws:SecureTransport": "false"},
        "identity_policies": [policy],
    }
    resp = client.post("/iam/simulate", json=body)
    assert resp.status_code == 200
    assert resp.json() == {
        "decision": "ExplicitDeny",
        "reason": "explicit deny in identity policy",
        "sid": "DenyWithoutTls",
    }


def test_simulate_with_scp_levels(client):
    admin = {"Statement": [{"Effect": "Allow", "Action": "*", "Resource": "*"}]}
    full = json.loads((POLICIES / "scp-full-access.json").read_text(encoding="utf-8"))
    guard = json.loads((POLICIES / "scp-region-guard.json").read_text(encoding="utf-8"))
    body = {
        "action": "ec2:RunInstances",
        "resource": "*",
        "principal": "arn:aws:iam::111122223333:role/Deployer",
        "context": {"aws:RequestedRegion": "sa-east-1",
                    "aws:PrincipalArn": "arn:aws:iam::111122223333:role/Deployer"},
        "identity_policies": [admin],
        "scps": [[full, guard]],
    }
    assert client.post("/iam/simulate", json=body).json()["decision"] == "ExplicitDeny"


def test_simulate_unsupported_operator_is_422(client):
    body = {
        "action": "s3:GetObject",
        "resource": "*",
        "context": {"aws:CurrentTime": "x"},
        "identity_policies": [{"Statement": [{
            "Effect": "Allow", "Action": "*", "Resource": "*",
            "Condition": {"DateLessThan": {"aws:CurrentTime": "y"}}}]}],
    }
    assert client.post("/iam/simulate", json=body).status_code == 422


def test_vpc_plan_default_and_custom(client):
    default = client.get("/vpc/plan").json()
    assert len(default["subnets"]) == 9
    two = client.get(
        "/vpc/plan", params={"cidr": "10.1.0.0/20", "az": ["a", "b"], "prefix": 24}
    ).json()
    assert [s["cidr"] for s in two["subnets"]][:2] == ["10.1.0.0/24", "10.1.1.0/24"]
    assert client.get("/vpc/plan", params={"cidr": "10.0.0.0/8"}).status_code == 422


def test_vpc_reserved(client):
    body = client.get("/vpc/reserved/10.0.1.0/24").json()
    assert body["usable"] == 251
    assert body["reserved"]["dns"] == "10.0.1.2"


def test_instance_type_endpoint(client):
    assert client.get("/compute/instance-types/r8g.2xlarge").json()["architecture"] == "arm64"
    assert client.get("/compute/instance-types/nope").status_code == 422


def test_lambda_and_target_tracking(client):
    resp = client.get("/compute/lambda-concurrency", params={"rps": 250, "duration_ms": 400})
    assert resp.json() == {"concurrency": 100}
    body = {"current": 4, "metric": 80, "target": 50, "minimum": 2, "maximum": 10}
    assert client.post("/compute/target-tracking", json=body).json() == {"desired_capacity": 7}
    bad = {**body, "minimum": 11}
    assert client.post("/compute/target-tracking", json=bad).status_code == 422


def test_whoami_uses_the_injected_client(client):
    sts = boto3.client(
        "sts", region_name="us-east-1",
        aws_access_key_id="testing", aws_secret_access_key="testing",
    )
    stub = Stubber(sts)
    stub.add_response("get_caller_identity", {
        "UserId": "AIDAEXAMPLE", "Account": "111122223333",
        "Arn": "arn:aws:iam::111122223333:user/alice"}, {})
    stub.activate()
    app.dependency_overrides[get_sts_client] = lambda: sts
    assert client.get("/whoami").json()["principal_type"] == "iam-user"


def test_whoami_without_credentials_is_503(client):
    class NoCreds:
        def get_caller_identity(self):
            raise NoCredentialsError()

    app.dependency_overrides[get_sts_client] = NoCreds
    resp = client.get("/whoami")
    assert resp.status_code == 503
    assert resp.json()["detail"] == "no AWS credentials found"
