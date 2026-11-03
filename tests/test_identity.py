import boto3
import pytest
from botocore.stub import Stubber

from app.identity import caller_identity, principal_type


@pytest.fixture
def sts():
    client = boto3.client(
        "sts",
        region_name="us-east-1",
        aws_access_key_id="testing",
        aws_secret_access_key="testing",
    )
    with Stubber(client) as stub:
        yield client, stub


@pytest.mark.parametrize(
    ("arn", "kind"),
    [
        ("arn:aws:iam::111122223333:root", "root"),
        ("arn:aws:iam::111122223333:user/alice", "iam-user"),
        ("arn:aws:sts::111122223333:assumed-role/Deployer/ci-run-42", "role-session"),
        ("arn:aws:sts::111122223333:federated-user/bob", "federated-user"),
        ("arn:aws:iam::111122223333:role/Deployer", "unknown"),
    ],
)
def test_principal_type(arn, kind):
    assert principal_type(arn) == kind


def test_caller_identity_with_a_stubbed_sts(sts):
    client, stub = sts
    stub.add_response(
        "get_caller_identity",
        {
            "UserId": "AROAEXAMPLEID:ci-run-42",
            "Account": "111122223333",
            "Arn": "arn:aws:sts::111122223333:assumed-role/Deployer/ci-run-42",
        },
        {},
    )
    assert caller_identity(client) == {
        "account": "111122223333",
        "arn": "arn:aws:sts::111122223333:assumed-role/Deployer/ci-run-42",
        "user_id": "AROAEXAMPLEID:ci-run-42",
        "principal_type": "role-session",
    }
    stub.assert_no_pending_responses()
