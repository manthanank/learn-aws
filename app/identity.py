"""Who am I? Reading the caller identity through the boto3 credential chain."""

from __future__ import annotations

import os
from typing import Any

import boto3


def make_sts_client(region: str | None = None) -> Any:
    """Create an STS client.

    boto3 finds credentials on its own, in this order: explicit arguments,
    environment variables, the shared config/credentials files (including
    SSO and ``credential_process`` profiles), container credentials (ECS,
    EKS Pod Identity) and finally the EC2 instance metadata service.
    """
    region = region or os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")
    return boto3.client("sts", region_name=region or "us-east-1")


def principal_type(arn: str) -> str:
    """Classify an ARN returned by ``sts:GetCallerIdentity``."""
    resource = arn.split(":", 5)[-1]
    if resource == "root":
        return "root"
    kind = resource.split("/", 1)[0]
    return {
        "user": "iam-user",
        "assumed-role": "role-session",
        "federated-user": "federated-user",
    }.get(kind, "unknown")


def caller_identity(sts_client: Any) -> dict[str, str]:
    """Call ``GetCallerIdentity``. It needs no IAM permission and cannot be denied."""
    resp = sts_client.get_caller_identity()
    return {
        "account": resp["Account"],
        "arn": resp["Arn"],
        "user_id": resp["UserId"],
        "principal_type": principal_type(resp["Arn"]),
    }
