"""HTTP API for the learn-aws starter: IAM, VPC and compute tooling.

Run locally:  uvicorn app.main:app --reload
In Docker:    the image runs uvicorn on 0.0.0.0:$PORT (8000 by default).
"""

from __future__ import annotations

from typing import Annotated, Any

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from . import compute, iam, identity, network

app = FastAPI(title="learn-aws starter", version="1.1.0")


class SimulateRequest(BaseModel):
    action: str = Field(examples=["s3:GetObject"])
    resource: str = Field(examples=["arn:aws:s3:::orders-prod/2026/invoice.pdf"])
    principal: str = ""
    context: dict[str, Any] = Field(default_factory=dict)
    identity_policies: list[dict[str, Any]] = Field(default_factory=list)
    resource_policy: dict[str, Any] | None = None
    scps: list[dict[str, Any] | list[dict[str, Any]]] | None = None
    permissions_boundary: dict[str, Any] | None = None
    session_policy: dict[str, Any] | None = None
    same_account: bool = True


class TargetTrackingRequest(BaseModel):
    current: int = Field(ge=0)
    metric: float = Field(ge=0, description="current average metric, e.g. CPU % per instance")
    target: float = Field(gt=0)
    minimum: int = Field(ge=0)
    maximum: int = Field(ge=0)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/iam/simulate")
def simulate(body: SimulateRequest) -> dict[str, Any]:
    request = iam.Request(body.action, body.resource, body.principal, body.context)
    try:
        decision = iam.evaluate(
            request,
            body.identity_policies,
            resource_policy=body.resource_policy,
            scps=body.scps,
            permissions_boundary=body.permissions_boundary,
            session_policy=body.session_policy,
            same_account=body.same_account,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"decision": decision.effect, "reason": decision.reason, "sid": decision.sid}


@app.get("/vpc/plan")
def vpc_plan(
    cidr: str = "10.0.0.0/16",
    az: Annotated[list[str] | None, Query()] = None,
    prefix: int = 20,
) -> dict[str, Any]:
    azs = az or ["us-east-1a", "us-east-1b", "us-east-1c"]
    try:
        subnets = network.plan_subnets(cidr, azs, new_prefix=prefix)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"vpc": cidr, "subnets": [s.__dict__ for s in subnets]}


@app.get("/vpc/reserved/{base}/{prefix}")
def vpc_reserved(base: str, prefix: int) -> dict[str, Any]:
    cidr = f"{base}/{prefix}"
    try:
        return {"cidr": cidr, "usable": network.usable_addresses(cidr),
                "reserved": network.reserved_addresses(cidr)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/compute/instance-types/{name}")
def instance_type(name: str) -> dict[str, Any]:
    try:
        return compute.parse_instance_type(name).__dict__
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/compute/lambda-concurrency")
def lambda_concurrency(
    rps: Annotated[float, Query(ge=0)], duration_ms: Annotated[float, Query(ge=0)]
) -> dict[str, int]:
    return {"concurrency": compute.lambda_concurrency(rps, duration_ms)}


@app.post("/compute/target-tracking")
def target_tracking(body: TargetTrackingRequest) -> dict[str, int]:
    try:
        desired = compute.target_tracking_capacity(
            body.current, body.metric, body.target, minimum=body.minimum, maximum=body.maximum
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"desired_capacity": desired}


def get_sts_client() -> Any:
    return identity.make_sts_client()


@app.get("/whoami")
def whoami(sts: Annotated[Any, Depends(get_sts_client)]) -> dict[str, str]:
    try:
        return identity.caller_identity(sts)
    except NoCredentialsError as exc:
        raise HTTPException(status_code=503, detail="no AWS credentials found") from exc
    except (ClientError, BotoCoreError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
