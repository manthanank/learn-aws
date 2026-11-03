"""A small, readable model of the AWS IAM policy evaluation logic.

It covers the parts of the real engine that matter for Stage 1 of the guide:

* statements with Action/NotAction, Resource/NotResource and Principal
* ``*`` and ``?`` wildcards (actions are case-insensitive, ARNs are not)
* policy variables such as ``${aws:username}``
* the common condition operators, including ``...IfExists`` and ``Null``
* the order of evaluation: explicit deny, SCPs, resource policy,
  identity policy, permissions boundary, session policy

It is a teaching model, not a replacement for the IAM policy simulator.
Simplifications are called out in comments.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

Policy = Mapping[str, Any]
ContextValue = str | bool | int | Sequence[str]

ALLOW = "Allow"
EXPLICIT_DENY = "ExplicitDeny"
IMPLICIT_DENY = "ImplicitDeny"

_VARIABLE = re.compile(r"\$\{([^}]+)\}")


@dataclass(frozen=True)
class Request:
    """One API call as IAM sees it after authentication."""

    action: str
    resource: str
    principal: str = ""
    context: Mapping[str, ContextValue] = field(default_factory=dict)

    @property
    def account(self) -> str:
        parts = self.principal.split(":")
        return parts[4] if len(parts) > 4 else ""


@dataclass(frozen=True)
class Decision:
    effect: str
    reason: str
    sid: str | None = None

    @property
    def allowed(self) -> bool:
        return self.effect == ALLOW


# --------------------------------------------------------------------------
# Matching helpers
# --------------------------------------------------------------------------


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list | tuple):
        return list(value)
    return [value]


def wildcard_match(pattern: str, value: str, *, case_sensitive: bool = True) -> bool:
    """Match IAM-style wildcards: ``*`` is any run of characters, ``?`` is one."""
    regex = "".join(
        ".*" if ch == "*" else "." if ch == "?" else re.escape(ch) for ch in pattern
    )
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.fullmatch(regex, value, flags) is not None


def substitute_variables(text: str, context: Mapping[str, ContextValue]) -> str:
    """Replace ``${aws:username}`` style variables with values from the context.

    A variable with no value in the context is left in place, so it can never
    match a real ARN. (Real IAM treats a missing variable the same way: the
    statement does not match.)
    """

    def repl(match: re.Match[str]) -> str:
        value = context.get(match.group(1))
        return str(value) if isinstance(value, str | int) else match.group(0)

    return _VARIABLE.sub(repl, text)


def _matches_any(patterns: Iterable[str], value: str, *, case_sensitive: bool,
                 context: Mapping[str, ContextValue]) -> bool:
    return any(
        wildcard_match(substitute_variables(p, context), value, case_sensitive=case_sensitive)
        for p in patterns
    )


def _action_matches(stmt: Mapping[str, Any], request: Request) -> bool:
    if "NotAction" in stmt:
        return not _matches_any(_as_list(stmt["NotAction"]), request.action,
                                case_sensitive=False, context=request.context)
    return _matches_any(_as_list(stmt.get("Action")), request.action,
                        case_sensitive=False, context=request.context)


def _resource_matches(stmt: Mapping[str, Any], request: Request) -> bool:
    if "NotResource" in stmt:
        return not _matches_any(_as_list(stmt["NotResource"]), request.resource,
                                case_sensitive=True, context=request.context)
    if "Resource" not in stmt:
        # Trust policies and some resource policies omit Resource: the
        # statement then applies to the resource the policy is attached to.
        return True
    return _matches_any(_as_list(stmt["Resource"]), request.resource,
                        case_sensitive=True, context=request.context)


def _principal_matches(stmt: Mapping[str, Any], request: Request) -> bool:
    """Principal matching for resource-based policies.

    ``"*"`` matches everyone. An account ID or ``arn:aws:iam::<id>:root``
    matches every principal in that account (the account then decides with
    its own identity policies, which is how real cross-account access works).
    """
    if "Principal" not in stmt:
        return True  # identity-based policy: the principal is implicit
    principal = stmt["Principal"]
    if principal == "*":
        return True
    candidates: list[str] = []
    if isinstance(principal, Mapping):
        for key in ("AWS", "Federated", "Service"):
            candidates.extend(_as_list(principal.get(key)))
    for candidate in candidates:
        if candidate == "*" or candidate == request.principal:
            return True
        if candidate in (request.account, f"arn:aws:iam::{request.account}:root"):
            return True
    return False


# --------------------------------------------------------------------------
# Conditions
# --------------------------------------------------------------------------


def _string_op(op: str):
    def equals(actual: str, expected: str) -> bool:
        return actual == expected

    def equals_ignore_case(actual: str, expected: str) -> bool:
        return actual.lower() == expected.lower()

    def like(actual: str, expected: str) -> bool:
        return wildcard_match(expected, actual)

    def ip(actual: str, expected: str) -> bool:
        return ipaddress.ip_address(actual) in ipaddress.ip_network(expected, strict=False)

    def boolean(actual: str, expected: str) -> bool:
        return str(actual).lower() == str(expected).lower()

    def num_lt(actual: str, expected: str) -> bool:
        return float(actual) < float(expected)

    def num_gt(actual: str, expected: str) -> bool:
        return float(actual) > float(expected)

    table = {
        "StringEquals": equals,
        "StringEqualsIgnoreCase": equals_ignore_case,
        "StringLike": like,
        "ArnEquals": equals,
        "ArnLike": like,
        "IpAddress": ip,
        "Bool": boolean,
        "NumericLessThan": num_lt,
        "NumericGreaterThan": num_gt,
    }
    return table.get(op)


_NEGATED = {
    "StringNotEquals": "StringEquals",
    "StringNotEqualsIgnoreCase": "StringEqualsIgnoreCase",
    "StringNotLike": "StringLike",
    "ArnNotEquals": "ArnEquals",
    "ArnNotLike": "ArnLike",
    "NotIpAddress": "IpAddress",
}


def _condition_holds(operator: str, key: str, expected: Any,
                     context: Mapping[str, ContextValue]) -> bool:
    if_exists = operator.endswith("IfExists")
    base = operator.removesuffix("IfExists")
    present = key in context

    if base == "Null":
        # {"Null": {"aws:TokenIssueTime": "true"}} means "the key is absent".
        want_absent = str(_as_list(expected)[0]).lower() == "true"
        return (not present) == want_absent

    if not present:
        # IfExists turns a missing key into "true". Negated operators are
        # also true when the key is missing: a missing value is "not equal".
        return if_exists or base in _NEGATED

    negated = base in _NEGATED
    compare = _string_op(_NEGATED.get(base, base))
    if compare is None:
        raise ValueError(f"unsupported condition operator: {operator}")

    actual_values = [str(v) for v in _as_list(context[key])]
    expected_values = [substitute_variables(str(v), context) for v in _as_list(expected)]
    # Single-valued key against a list of policy values: OR across the list.
    hit = any(compare(a, e) for a in actual_values for e in expected_values)
    return not hit if negated else hit


def conditions_match(conditions: Mapping[str, Mapping[str, Any]] | None,
                     context: Mapping[str, ContextValue]) -> bool:
    """Every operator block must hold, and every key inside a block must hold."""
    if not conditions:
        return True
    return all(
        _condition_holds(operator, key, expected, context)
        for operator, block in conditions.items()
        for key, expected in block.items()
    )


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------


def statements(policy: Policy) -> list[Mapping[str, Any]]:
    return _as_list(policy.get("Statement"))


def statement_applies(stmt: Mapping[str, Any], request: Request) -> bool:
    return (
        _principal_matches(stmt, request)
        and _action_matches(stmt, request)
        and _resource_matches(stmt, request)
        and conditions_match(stmt.get("Condition"), request.context)
    )


def _first_match(policies: Iterable[Policy], request: Request, effect: str):
    for policy in policies:
        for stmt in statements(policy):
            if stmt.get("Effect") == effect and statement_applies(stmt, request):
                return stmt
    return None


def evaluate(
    request: Request,
    identity_policies: Sequence[Policy] = (),
    *,
    resource_policy: Policy | None = None,
    scps: Sequence[Policy | Sequence[Policy]] | None = None,
    permissions_boundary: Policy | None = None,
    session_policy: Policy | None = None,
    same_account: bool = True,
) -> Decision:
    """Decide whether ``request`` is allowed.

    ``scps`` has one entry per level of the organization (root, each OU,
    the account). An entry is a policy or a list of the policies attached at
    that level; every level must allow the action. ``None`` means "not in an
    organization", which is different from an empty list (nothing allowed).
    """
    scp_levels = [[level] if isinstance(level, Mapping) else list(level) for level in scps or ()]
    everything: list[tuple[str, Policy]] = [("identity", p) for p in identity_policies]
    if resource_policy is not None:
        everything.append(("resource", resource_policy))
    for level in scp_levels:
        everything.extend(("scp", scp) for scp in level)
    if permissions_boundary is not None:
        everything.append(("boundary", permissions_boundary))
    if session_policy is not None:
        everything.append(("session", session_policy))

    # 1. An explicit deny in any policy type ends evaluation.
    for kind, policy in everything:
        stmt = _first_match([policy], request, "Deny")
        if stmt is not None:
            return Decision(EXPLICIT_DENY, f"explicit deny in {kind} policy", stmt.get("Sid"))

    # 2. Every SCP level must allow the action (SCPs never grant on their own).
    if scps is not None:
        for index, level in enumerate(scp_levels):
            if _first_match(level, request, ALLOW) is None:
                return Decision(IMPLICIT_DENY, f"no allow in SCP level {index}")

    resource_allow = (
        _first_match([resource_policy], request, ALLOW) if resource_policy else None
    )
    identity_allow = _first_match(identity_policies, request, ALLOW)

    if not same_account:
        # Cross-account: both sides must say yes.
        if identity_allow is None:
            return Decision(IMPLICIT_DENY, "cross-account: caller's identity policy does not allow")
        if resource_allow is None:
            return Decision(IMPLICIT_DENY, "cross-account: resource policy does not allow")
    elif resource_allow is not None:
        # Same account: a resource policy that names the principal is enough.
        # Simplification: real IAM still applies boundaries and session
        # policies when the grant names a role rather than a role session.
        return Decision(ALLOW, "allowed by resource policy", resource_allow.get("Sid"))
    elif identity_allow is None:
        return Decision(IMPLICIT_DENY, "no identity or resource policy allows the action")

    # 3. Boundaries and session policies only limit; they never grant.
    if permissions_boundary is not None and _first_match(
        [permissions_boundary], request, ALLOW
    ) is None:
        return Decision(IMPLICIT_DENY, "outside the permissions boundary")
    if session_policy is not None and _first_match([session_policy], request, ALLOW) is None:
        return Decision(IMPLICIT_DENY, "outside the session policy")

    if not same_account:
        return Decision(ALLOW, "cross-account: allowed by identity and resource policy",
                        identity_allow.get("Sid"))
    return Decision(ALLOW, "allowed by identity policy", identity_allow.get("Sid"))
