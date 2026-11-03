# Learn AWS ☁️

<div align="center">

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![AWS CLI](https://img.shields.io/badge/AWS%20CLI-v2-FF9900.svg?logo=amazonwebservices)](https://aws.amazon.com/cli/)
[![CI](https://github.com/TheLearningHubOrg/learn-aws/actions/workflows/ci.yml/badge.svg)](https://github.com/TheLearningHubOrg/learn-aws/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/TheLearningHubOrg/learn-aws)](https://github.com/TheLearningHubOrg/learn-aws/releases)
[![Terraform](https://img.shields.io/badge/Terraform-AWS%20provider%206.x-7B42BC.svg?logo=terraform)](https://registry.terraform.io/providers/hashicorp/aws/latest)
[![boto3](https://img.shields.io/badge/SDK-boto3-3776AB.svg?logo=python)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)

**From a first `aws sts get-caller-identity` to staff-level AWS architecture: identity, networking, compute, data, events, security and multi-region design.**  
IAM policy evaluation, Organizations and SCPs, multi-AZ VPC design, EC2 and Auto Scaling, ECS/EKS/Fargate, Lambda, S3, Aurora, DynamoDB, SQS/SNS/EventBridge, KMS, CloudWatch, Terraform and disaster recovery.

[Getting Started](#1-stage-1-accounts-cli-global-infrastructure--iam) • [Networking](#2-stage-2-networking--vpc-architecture) • [Compute](#3-stage-3-compute-ec2-containers--lambda) • [Storage & Databases](#4-stage-4-storage-databases--caching) • [Messaging](#5-stage-5-messaging--event-driven-integration) • [Security & Observability](#6-stage-6-security-governance--observability) • [Interview Prep](#7-stage-7-staff-aws-solutions-architect-interview-handbook--cheatsheet)

<br/>

<a href="https://www.buymeacoffee.com/manthanank">
  <img src="public/bmc-button.svg" alt="Buy Me A Coffee" width="180">
</a>

</div>

---

## 🗺️ 7-Stage Pedagogical Roadmap

```mermaid
flowchart LR
    S1["Stage 1: Accounts, CLI and IAM"] --> S2["Stage 2: VPC Networking"]
    S2 --> S3["Stage 3: Compute"]
    S3 --> S4["Stage 4: Storage and Databases"]
    S4 --> S5["Stage 5: Messaging and Events"]
    S5 --> S6["Stage 6: Security and Observability"]
    S6 --> M["Masterclasses M1-M5"]
    M --> S7["Stage 7: Staff Interview Handbook"]
```

| Stage | Focus Domain | Core Concepts & Engineering Outcomes |
| :--- | :--- | :--- |
| **Stage 1** | **Accounts, CLI, Global Infrastructure & IAM** | Regions, AZs, Local Zones, edge; root-user lockdown; `aws configure sso`, profiles and the credential provider chain; ARNs; IAM policy grammar (`Action`/`NotAction`, conditions, `${aws:username}`); the evaluation order (explicit deny, SCP, resource policy, identity policy, boundary, session policy); `sts:AssumeRole`, GitHub OIDC trust policies; SCPs and RCPs. You can read any policy and predict the decision, and the starter's `/iam/simulate` proves it. |
| **Stage 2** | **Networking & VPC Architecture** | CIDR planning and the five reserved addresses; public, private and isolated tiers; route tables and longest-prefix match; IGW, NAT gateway per AZ, egress-only IGW; security groups vs NACLs; gateway and interface endpoints; peering vs Transit Gateway; Route 53 Resolver; flow logs and Reachability Analyzer. You ship a tested Terraform VPC module. |
| **Stage 3** | **Compute: EC2, Containers & Lambda** | Instance type naming, Graviton, On-Demand vs Savings Plans vs Spot; launch templates, AMIs, user data, IMDSv2; Auto Scaling target tracking and lifecycle hooks; ALB vs NLB vs GWLB; ECS task definitions, EKS, Fargate; Lambda init/invoke/shutdown, SnapStart, concurrency maths, API Gateway HTTP vs REST APIs. You can size and choose compute with numbers. |
| **Stage 4** | **Storage, Databases & Caching** | S3 storage classes and lifecycle, hardened bucket policies, Aurora's quorum storage, DynamoDB single-table design and GSIs. |
| **Stage 5** | **Messaging & Event-Driven Integration** | SQS Standard vs FIFO, SNS fanout, dead-letter queues and redrive. |
| **Stage 6** | **Security, Governance & Observability** | KMS envelope encryption, the Well-Architected pillars, CloudWatch Logs Insights queries. |
| **Masterclasses** | **Landing zones, IaC pipelines, multi-region DR, FinOps, flagship blueprint** | Account vending and guardrails, Terraform state and OIDC deploys, RTO/RPO-driven DR patterns, cost levers with numbers, an end-to-end order platform. |
| **Stage 7** | **Staff Interview Handbook** | 40 interview Q&As across fundamentals, internals, design and live-debugging scenarios, plus a one-page cheatsheet. |

### Which languages this guide uses, and why

AWS is language-neutral, so every topic starts with what AWS itself reads: **IAM policy JSON**, the **AWS CLI v2**, and **Terraform HCL** for infrastructure (CloudFormation YAML appears where it is the native answer). Client code uses **Python with boto3**, because the AWS CLI is itself built on botocore, boto3 is the most widely used AWS SDK, and Python is one of the two most used Lambda runtimes. Where SDK behaviour differs between languages, the guide shows **Go (SDK v2)**, **JavaScript (SDK v3)** and **Java (SDK 2.x)** side by side. The starter project is a FastAPI service with pytest tests plus a Terraform module tested with `terraform test`.

---

## 🆕 AWS Versions, What's New & Migration

AWS services are not versioned as a whole. What changes under you is the tooling (CLI, SDKs, Terraform provider), the runtimes AWS manages (Lambda runtimes, Amazon Linux), and defaults that AWS flips for everyone. This section tracks those.

### V.1 Release Timeline

```mermaid
timeline
    title Changes that shape how this guide builds on AWS
    section 2020
      AWS CLI v2 GA : bundled runtime, SSO login, auto-prompt
      S3 strong read-after-write consistency : no more eventual-consistency workarounds
    section 2022-2023
      Lambda SnapStart for Java : snapshot-restored init
      IMDSv2-only Amazon Linux 2023 AMIs : token-based metadata access
    section 2024
      Public IPv4 addresses billed : 0.005 USD per hour per address
      Resource control policies : org-wide limits on resources
      S3 conditional writes : If-None-Match and If-Match on PutObject
      SnapStart for Python and .NET : faster cold starts
    section 2025
      SDK default integrity checksums : CRC on every S3 upload
      Terraform AWS provider 6.0 : per-resource region argument
      JavaScript SDK v2 end of support : move to modular v3
    section 2026 (current stable)
      Amazon Linux 2 end of support : AL2023 is the base
      Terraform S3 native state locking : DynamoDB lock table retired
```

### V.2 Compatibility Matrix

| Tool / platform | Line this guide uses | Language or runtime requirement | Notes |
| --- | --- | --- | --- |
| AWS CLI | v2 (current stable) | Bundles its own Python; no system Python needed | v1 is a separate pip package; scripts written for v1 can break on v2 (see V.4). |
| boto3 / botocore | 1.4x (current stable) | CPython releases still inside the SDK support window; the starter uses 3.12+ | botocore is shared with the CLI, so CLI and boto3 behave the same for retries, credentials and checksums. |
| AWS SDK for JavaScript | v3 | Node.js active LTS | v2 reached end of support on 8 September 2025. |
| AWS SDK for Go | v2 | The two most recent Go releases | v1 is end of support; v2 uses `context.Context` everywhere. |
| AWS SDK for Java | 2.x | Java 8+ (17 or 21 recommended) | 1.x reached end of support at the end of 2025. |
| Terraform AWS provider | 6.x | Terraform 1.x (the module here asks for 1.9+) | 6.0 added the per-resource `region` argument and removed long-deprecated attributes. |
| Lambda managed runtimes | `python3.13`, `nodejs22.x`, `java21` and newer | Amazon Linux 2023 base | Older runtimes are deprecated on a published schedule; see V.5. |
| EC2 base OS | Amazon Linux 2023 | n/a | Amazon Linux 2 support ended on 30 June 2026. |

### V.3 What's New in Current Stable

#### Default integrity checksums on S3 uploads

Since early 2025 the SDKs (boto3 1.36+, JS v3, Go v2, Java 2.x) and the CLI compute a CRC checksum for every upload and validate it on download when the object has one. This protects against silent corruption, but some S3-compatible stores (older MinIO, Ceph, some appliances) reject the extra headers.

```python
# Before: no checksum unless you asked for one.
import boto3
s3 = boto3.client("s3")
s3.put_object(Bucket="orders-prod", Key="a.json", Body=b"{}")

# After (current SDKs): the same call sends x-amz-checksum-crc32 automatically.
# For a third-party S3-compatible endpoint that rejects it, opt out explicitly:
from botocore.config import Config
legacy = boto3.client(
    "s3",
    endpoint_url="https://minio.internal:9000",
    config=Config(request_checksum_calculation="when_required",
                  response_checksum_validation="when_required"),
)
```

#### Conditional writes on S3

S3 now supports `If-None-Match: *` (write only if the key does not exist) and `If-Match: <etag>` (write only if the object is unchanged). This removes the need for a DynamoDB lock table in many "first writer wins" designs.

```python
# Before: check-then-write races between two workers.
if "Contents" not in s3.list_objects_v2(Bucket=b, Prefix=key):
    s3.put_object(Bucket=b, Key=key, Body=data)   # both workers can get here

# After: S3 enforces it atomically; the loser gets HTTP 412 PreconditionFailed.
from botocore.exceptions import ClientError
try:
    s3.put_object(Bucket=b, Key=key, Body=data, IfNoneMatch="*")
except ClientError as err:
    if err.response["Error"]["Code"] != "PreconditionFailed":
        raise
```

#### Per-resource `region` in the Terraform AWS provider 6

```hcl
# Before (provider 5): one aliased provider block per extra Region.
provider "aws" {
  alias  = "dr"
  region = "eu-west-1"
}
resource "aws_s3_bucket" "replica" {
  provider = aws.dr
  bucket   = "orders-prod-replica"
}

# After (provider 6): the resource names its Region directly.
resource "aws_s3_bucket" "replica" {
  region = "eu-west-1"
  bucket = "orders-prod-replica"
}
```

#### Resource control policies (RCPs)

SCPs cap what *your principals* can do. RCPs, added to AWS Organizations in late 2024, cap what can be done *to your resources*, whoever the caller is. A single RCP can stop any principal outside the organization from reading any S3 bucket in it, even if a bucket policy is misconfigured.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "OnlyOrgPrincipalsOnS3",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {
        "StringNotEqualsIfExists": { "aws:PrincipalOrgID": "o-a1b2c3d4e5" },
        "BoolIfExists": { "aws:PrincipalIsAWSService": "false" }
      }
    }
  ]
}
```

#### IMDSv2 everywhere

Instance types released since mid-2024 support only IMDSv2, and accounts can set IMDSv2-only as the default for every new launch. Code that reads metadata with a plain `GET` fails on those instances.

```bash
# Before (IMDSv1): a single unauthenticated GET. SSRF bugs could read role credentials this way.
curl http://169.254.169.254/latest/meta-data/instance-id

# After (IMDSv2): fetch a session token with PUT, then send it as a header.
TOKEN=$(curl -sX PUT http://169.254.169.254/latest/api/token \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id
```

#### Native S3 state locking in Terraform

Terraform 1.10 added lock files stored next to the state object in S3, using S3 conditional writes. The DynamoDB lock table is deprecated.

```hcl
# Before
terraform {
  backend "s3" {
    bucket         = "acme-tfstate"
    key            = "network/prod.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"
  }
}

# After
terraform {
  backend "s3" {
    bucket       = "acme-tfstate"
    key          = "network/prod.tfstate"
    region       = "us-east-1"
    use_lockfile = true
  }
}
```

#### Public IPv4 addresses cost money

Since February 2024 every public IPv4 address (Elastic IP or auto-assigned) is billed per hour, attached or not. The Terraform module in this repo sets `map_public_ip_on_launch = false` on public subnets so only load balancers and NAT gateways get public addresses.

```hcl
# Before: every instance launched in a public subnet got a billable public IPv4.
resource "aws_subnet" "public" {
  map_public_ip_on_launch = true
}

# After: no public IPs by default; reach instances through an ALB or Session Manager.
resource "aws_subnet" "public" {
  map_public_ip_on_launch = false
}
```

### V.4 Migration Guide

```bash
# 1. AWS CLI v1 -> v2. Remove the pip-installed v1 first so the right binary wins on PATH.
pip uninstall -y awscli
# install v2 (see 1.3), then check:
aws --version                      # aws-cli/2.x.x Python/3.x ...
# v2 differences that break scripts:
#   - binary blobs are base64 by default: add --cli-binary-format raw-in-base64-out
#     to `aws lambda invoke --payload '{"k":"v"}'` or set it in ~/.aws/config
#   - output goes through a pager: export AWS_PAGER="" in CI
#   - `aws ecr get-login` is gone: use `aws ecr get-login-password | docker login ...`

# 2. JavaScript SDK v2 -> v3 with the official codemod, then fix what it flags.
npx aws-sdk-js-codemod@latest -t v2-to-v3 "src/**/*.ts"

# 3. boto3: upgrade, then run the test suite with checksum behaviour in mind.
pip install --upgrade boto3 botocore
pytest -q

# 4. Terraform AWS provider 5 -> 6: widen the constraint, upgrade, read the plan.
#    versions.tf: version = ">= 6.0, < 7.0"
terraform init -upgrade
terraform plan        # look for replaced resources and removed attributes before applying

# 5. Enforce IMDSv2 on running instances (test the app first).
aws ec2 modify-instance-metadata-options \
  --instance-id i-0123456789abcdef0 \
  --http-tokens required --http-endpoint enabled

# ...and make it the account default for new launches in this Region.
aws ec2 modify-instance-metadata-defaults --http-tokens required

# 6. Move a Lambda function off a deprecated runtime.
aws lambda update-function-configuration \
  --function-name orders-api --runtime python3.13
```

### V.5 Deprecations & Breaking Changes

| When | Deprecated / removed | Replacement | What breaks and how to fix it |
| --- | --- | --- | --- |
| Aug 2022 | EC2-Classic networking | VPC | Very old accounts only; everything must run in a VPC. |
| Oct 2024 | Launch configurations for new accounts | Launch templates | `CreateLaunchConfiguration` fails in new accounts; convert ASGs to launch templates. |
| Sep 2025 | AWS SDK for JavaScript v2 | SDK v3 | No security fixes; `require("aws-sdk")` code must move to `@aws-sdk/client-*` packages. |
| 2025 | Lambda `nodejs18.x`, `python3.9` runtimes | `nodejs22.x`, `python3.13` | Deprecated runtimes stop receiving patches, then block create and update. |
| Dec 2025 | AWS SDK for Java 1.x | SDK 2.x | Package names change from `com.amazonaws` to `software.amazon.awssdk`. |
| Jun 2026 | Amazon Linux 2 | Amazon Linux 2023 | `yum` becomes `dnf`, no EPEL, SELinux permissive by default; rebuild AMIs. |
| Provider 6.0 | `name` attribute of `data.aws_region` | `region` attribute | Deprecation warning now, removal in a later major; replace `data.aws_region.current.name`. |
| Terraform 1.10+ | S3 backend `dynamodb_table` | `use_lockfile = true` | Still works but warns; switch, run `terraform init -reconfigure`, then delete the lock table. |
| SDK checksum change (2025) | Implicit "no checksum" uploads | CRC32 by default | Third-party S3 endpoints may return errors on upload; set `when_required` for those clients only. |

---

## 📋 Table of Contents

- [🆕 AWS Versions, What's New & Migration](#-aws-versions-whats-new--migration)
- [1. Stage 1: Accounts, CLI, Global Infrastructure & IAM](#1-stage-1-accounts-cli-global-infrastructure--iam)
  - [1.1 How AWS Is Organised: Partitions, Regions, AZs, Local Zones & Edge](#11-how-aws-is-organised-partitions-regions-azs-local-zones--edge)
  - [1.2 Accounts, the Root User & IAM Identity Center](#12-accounts-the-root-user--iam-identity-center)
  - [1.3 Installing & Configuring the AWS CLI v2](#13-installing--configuring-the-aws-cli-v2)
  - [1.4 The Credential Provider Chain & Temporary Credentials](#14-the-credential-provider-chain--temporary-credentials)
  - [1.5 ARNs & the Anatomy of an API Request](#15-arns--the-anatomy-of-an-api-request)
  - [1.6 IAM Identities: Users, Groups, Roles & Policies](#16-iam-identities-users-groups-roles--policies)
  - [1.7 The Policy Language Line by Line](#17-the-policy-language-line-by-line)
  - [1.8 Policy Evaluation Logic](#18-policy-evaluation-logic)
  - [1.9 Roles, STS AssumeRole & Cross-Account Access](#19-roles-sts-assumerole--cross-account-access)
  - [1.10 Permissions Boundaries, Session Policies & ABAC](#110-permissions-boundaries-session-policies--abac)
  - [1.11 AWS Organizations, SCPs & RCPs](#111-aws-organizations-scps--rcps)
  - [1.12 Running the Starter Project](#112-running-the-starter-project)
  - [1.13 Pitfalls](#113-pitfalls)
  - [1.14 Best Practices](#114-best-practices)
  - [1.15 Hands-on Exercise](#115-hands-on-exercise)
- [2. Stage 2: Networking & VPC Architecture](#2-stage-2-networking--vpc-architecture)
  - [2.1 VPC Fundamentals & CIDR Planning](#21-vpc-fundamentals--cidr-planning)
  - [2.2 Subnet Tiers & Route Tables](#22-subnet-tiers--route-tables)
  - [2.3 Internet Gateways, NAT Gateways & Egress-Only Internet Gateways](#23-internet-gateways-nat-gateways--egress-only-internet-gateways)
  - [2.4 Security Groups vs Network ACLs](#24-security-groups-vs-network-acls)
  - [2.5 VPC Endpoints & PrivateLink](#25-vpc-endpoints--privatelink)
  - [2.6 VPC Peering vs Transit Gateway vs Cloud WAN](#26-vpc-peering-vs-transit-gateway-vs-cloud-wan)
  - [2.7 DNS in a VPC: Route 53 Resolver & Private Hosted Zones](#27-dns-in-a-vpc-route-53-resolver--private-hosted-zones)
  - [2.8 The Terraform VPC Module Line by Line](#28-the-terraform-vpc-module-line-by-line)
  - [2.9 Flow Logs, Reachability Analyzer & Troubleshooting](#29-flow-logs-reachability-analyzer--troubleshooting)
  - [2.10 Pitfalls](#210-pitfalls)
  - [2.11 Best Practices](#211-best-practices)
  - [2.12 Hands-on Exercise](#212-hands-on-exercise)
- [3. Stage 3: Compute: EC2, Containers & Lambda](#3-stage-3-compute-ec2-containers--lambda)
  - [3.1 EC2 Instance Types & Naming](#31-ec2-instance-types--naming)
  - [3.2 Purchasing Models: On-Demand, Savings Plans, Reserved & Spot](#32-purchasing-models-on-demand-savings-plans-reserved--spot)
  - [3.3 Launch Templates, AMIs, User Data & IMDSv2](#33-launch-templates-amis-user-data--imdsv2)
  - [3.4 Auto Scaling Groups & Target Tracking](#34-auto-scaling-groups--target-tracking)
  - [3.5 Load Balancers: ALB, NLB & GWLB](#35-load-balancers-alb-nlb--gwlb)
  - [3.6 Containers: ECS, EKS & Fargate](#36-containers-ecs-eks--fargate)
  - [3.7 Lambda Execution Lifecycle & Cold Starts](#37-lambda-execution-lifecycle--cold-starts)
  - [3.8 Lambda Concurrency, Scaling & Pricing](#38-lambda-concurrency-scaling--pricing)
  - [3.9 A Production Lambda Handler](#39-a-production-lambda-handler)
  - [3.10 API Gateway: REST vs HTTP vs WebSocket APIs](#310-api-gateway-rest-vs-http-vs-websocket-apis)
  - [3.11 Choosing Compute](#311-choosing-compute)
  - [3.12 Pitfalls](#312-pitfalls)
  - [3.13 Best Practices](#313-best-practices)
  - [3.14 Hands-on Exercise](#314-hands-on-exercise)
- [4. Stage 4: Storage, Databases & Caching](#4-stage-4-storage-databases--caching)
  - [4.1 Amazon S3: Storage Classes & Lifecycle Management](#41-amazon-s3-storage-classes--lifecycle-management)
  - [4.2 Amazon Aurora: Storage Architecture & High Availability](#42-amazon-aurora-storage-architecture--high-availability)
  - [4.3 Amazon DynamoDB: Single-Table Design](#43-amazon-dynamodb-single-table-design)
  - [4.4 DynamoDB Queries & Global Secondary Indexes](#44-dynamodb-queries--global-secondary-indexes)
  - [4.5 A Hardened S3 Bucket Policy](#45-a-hardened-s3-bucket-policy)
  - [4.6 Pitfalls](#46-pitfalls)
  - [4.7 Best Practices](#47-best-practices)
  - [4.8 Hands-on Exercise](#48-hands-on-exercise)
- [5. Stage 5: Messaging & Event-Driven Integration](#5-stage-5-messaging--event-driven-integration)
  - [5.1 Amazon SQS: Standard vs FIFO Queues](#51-amazon-sqs-standard-vs-fifo-queues)
  - [5.2 Amazon SNS + SQS Fanout](#52-amazon-sns--sqs-fanout)
  - [5.3 Dead-Letter Queues & Redrive](#53-dead-letter-queues--redrive)
  - [5.4 Pitfalls](#54-pitfalls)
  - [5.5 Best Practices](#55-best-practices)
  - [5.6 Hands-on Exercise](#56-hands-on-exercise)
- [6. Stage 6: Security, Governance & Observability](#6-stage-6-security-governance--observability)
  - [6.1 AWS KMS: Envelope Encryption Architecture](#61-aws-kms-envelope-encryption-architecture)
  - [6.2 The AWS Well-Architected Framework: Six Pillars](#62-the-aws-well-architected-framework-six-pillars)
  - [6.3 CloudWatch Logs Insights Query Library](#63-cloudwatch-logs-insights-query-library)
  - [6.4 Envelope Encryption in Code](#64-envelope-encryption-in-code)
  - [6.5 Pitfalls](#65-pitfalls)
  - [6.6 Best Practices](#66-best-practices)
  - [6.7 Hands-on Exercise](#67-hands-on-exercise)
- [M1. Masterclass: Multi-Account Landing Zones & Organization Policies](#m1-masterclass-multi-account-landing-zones--organization-policies)
  - [M1.1 How a Landing Zone Works](#m11-how-a-landing-zone-works)
  - [M1.2 Worked Example: Guardrails as Code](#m12-worked-example-guardrails-as-code)
  - [M1.3 Trade-offs: Ways to Build a Landing Zone](#m13-trade-offs-ways-to-build-a-landing-zone)
  - [M1.4 Production Checklist](#m14-production-checklist)
- [M2. Masterclass: Infrastructure as Code & Deployment Pipelines](#m2-masterclass-infrastructure-as-code--deployment-pipelines)
  - [M2.1 How Terraform State and Plans Work](#m21-how-terraform-state-and-plans-work)
  - [M2.2 Worked Example: Keyless Terraform in GitHub Actions](#m22-worked-example-keyless-terraform-in-github-actions)
  - [M2.3 Trade-offs: IaC Tools on AWS](#m23-trade-offs-iac-tools-on-aws)
  - [M2.4 Production Checklist](#m24-production-checklist)
- [M3. Masterclass: Multi-Region Disaster Recovery](#m3-masterclass-multi-region-disaster-recovery)
  - [M3.1 How the DR Strategies Differ](#m31-how-the-dr-strategies-differ)
  - [M3.2 Worked Example: Pilot Light with Aurora Global Database](#m32-worked-example-pilot-light-with-aurora-global-database)
  - [M3.3 Trade-offs](#m33-trade-offs)
  - [M3.4 Production Checklist](#m34-production-checklist)
- [M4. Masterclass: FinOps & Cost Engineering](#m4-masterclass-finops--cost-engineering)
  - [M4.1 Where AWS Bills Come From](#m41-where-aws-bills-come-from)
  - [M4.2 Worked Example: The Cost Reduction Playbook](#m42-worked-example-the-cost-reduction-playbook)
  - [M4.3 Trade-offs: Commitment Options](#m43-trade-offs-commitment-options)
  - [M4.4 Production Checklist](#m44-production-checklist)
- [M5. Masterclass: Flagship Blueprint: A Production Order Platform](#m5-masterclass-flagship-blueprint-a-production-order-platform)
  - [M5.1 Architecture](#m51-architecture)
  - [M5.2 Build Plan](#m52-build-plan)
  - [M5.3 Trade-offs: Build Choices](#m53-trade-offs-build-choices)
  - [M5.4 Production Checklist](#m54-production-checklist)
- [7. Stage 7: Staff AWS Solutions Architect Interview Handbook & Cheatsheet](#7-stage-7-staff-aws-solutions-architect-interview-handbook--cheatsheet)
  - [7.1 Core Concepts (Q1-Q10)](#71-core-concepts-q1-q10)
  - [7.2 Internals & Performance (Q11-Q20)](#72-internals--performance-q11-q20)
  - [7.3 Architecture & Design (Q21-Q30)](#73-architecture--design-q21-q30)
  - [7.4 Scenario & Debugging Questions (Q31-Q40)](#74-scenario--debugging-questions-q31-q40)
  - [7.5 Staff Cheatsheet](#75-staff-cheatsheet)
- [🧪 Example Projects](#-example-projects)
- [📝 Cheat Sheets](#-cheat-sheets)
- [📚 Resources](#-resources)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [🙏 Acknowledgments](#-acknowledgments)
- [🌐 Connect with me](#-connect-with-me)
- [☕ Support](#-support)

---

## 1. Stage 1: Accounts, CLI, Global Infrastructure & IAM

This stage covers what every later stage depends on: where AWS resources physically live, how an account is secured, how the CLI and SDKs find credentials, and how IAM decides whether a call is allowed. You need a terminal and an AWS account (a sandbox account in an organization is ideal). At the end you can set up SSO-based CLI access, read and write least-privilege policies, predict IAM decisions, and run the starter's IAM simulator.

```mermaid
flowchart LR
    Human["Engineer"] --> IdC["IAM Identity Center sign-in"]
    CI["CI pipeline"] --> OIDC["OIDC token"]
    IdC --> STS["AWS STS"]
    OIDC --> STS
    STS --> Creds["Temporary credentials"]
    Creds --> Sign["SigV4-signed API request"]
    Sign --> Eval["IAM policy evaluation"]
    Eval -->|Allow| Service["Service API: S3, EC2, DynamoDB"]
    Eval -->|Deny| Err["AccessDenied"]
```

### 1.1 How AWS Is Organised: Partitions, Regions, AZs, Local Zones & Edge

AWS infrastructure nests in four layers. Each layer is a failure boundary, and good designs pick the smallest boundary that still survives the failures they care about.

```mermaid
flowchart TD
    Partition["Partition: aws, aws-cn, aws-us-gov"] --> Region["Region, e.g. us-east-1"]
    Partition --> Edge["Edge locations: CloudFront, Route 53, Global Accelerator"]
    Region --> AZa["AZ use1-az1: one or more data centres"]
    Region --> AZb["AZ use1-az2: separate power and network"]
    Region --> AZc["AZ use1-az4: kilometres away from the others"]
    Region --> LZ["Local Zone, e.g. us-east-1-bos-1a"]
    AZa --> Outposts["Outposts rack in your own data centre"]
```

| Layer | What it is | Failure it isolates | What you choose there |
| --- | --- | --- | --- |
| **Partition** | A separate copy of AWS: `aws` (commercial), `aws-cn` (China), `aws-us-gov` (GovCloud). ARNs start with the partition name. | Legal and operational separation; credentials do not cross partitions. | Usually fixed by compliance. |
| **Region** | A geographic area with its own control plane for most services. New Regions launch with at least three AZs. | A whole metro area or a Regional control-plane event. | Data residency, latency to users, service availability, price. |
| **Availability Zone** | One or more data centres with independent power, cooling and networking, connected to the other AZs in the Region by redundant low-latency fibre (single-digit milliseconds). | A data centre fire, power loss or network partition. | Spread every tier across at least two, ideally three. |
| **Local Zone / Wavelength** | Compute and storage placed in a metro area or a carrier network, attached to a parent Region. | Nothing extra; it reduces latency. | Latency-sensitive edge workloads (game servers, media, trading). |
| **Edge location** | Points of presence (hundreds of them) for CloudFront, Route 53, AWS WAF and Global Accelerator. | DDoS absorption, global DNS. | Caching, TLS termination near the user. |

Two details that trip people up:

- **AZ names are per account.** `us-east-1a` in your account is not necessarily `us-east-1a` in mine. The **AZ ID** (`use1-az1`) is the same everywhere. Use AZ IDs when you coordinate with another account, for example for a shared VPC or a PrivateLink service.
- **Some services are global.** IAM, Organizations, Route 53 and CloudFront have a single control plane (IAM's lives in `us-east-1` for the `aws` partition). Their data planes are replicated, which is why IAM changes are eventually consistent: a new policy can take seconds to apply everywhere.

```bash
# AZ names and their stable IDs in your account.
aws ec2 describe-availability-zones --region us-east-1 \
  --query "AvailabilityZones[].[ZoneName,ZoneId,ZoneType,State]" --output table

# Opt-in Regions are disabled until you enable them.
aws account list-regions --region-opt-status-contains ENABLED ENABLED_BY_DEFAULT \
  --query "Regions[].RegionName" --output text
```

### 1.2 Accounts, the Root User & IAM Identity Center

An **AWS account** is the hardest boundary AWS offers. Resources, quotas, IAM principals and the bill all belong to one account, and nothing crosses into another account unless a policy on both sides allows it. That is why production, staging, logs and security tooling each get their own account (M1 covers the full landing-zone design).

Every account has a **root user**: the email address that created it. Root can do things no IAM policy can grant, such as closing the account, changing the support plan, or restoring a bucket policy that locked everyone out. Treat it as a break-glass identity.

| Identity | Credentials | Use it for | Never use it for |
| --- | --- | --- | --- |
| Root user | Email, password, MFA | The short list of root-only tasks | Daily work, CLI access, automation |
| IAM Identity Center user | SSO sign-in, short-lived role credentials | People: console and CLI | Workloads |
| IAM role | Temporary credentials from STS | Workloads (EC2, Lambda, ECS), CI, cross-account access | Nothing; this is the default answer |
| IAM user with access keys | Long-lived key pair | Legacy tools that cannot assume a role | New designs |

Lock down a new standalone account in this order:

```bash
# 1. Sign in as root once in the console: enable MFA (a passkey or hardware key),
#    delete any root access keys, set alternate contacts.

# 2. Confirm root has no access keys (the Summary map comes from IAM).
aws iam get-account-summary --query "SummaryMap.AccountAccessKeysPresent"   # expect 0

# 3. In an organization, member accounts can drop root credentials entirely
#    and let the management account perform root-only tasks centrally.
aws iam enable-organizations-root-credentials-management
aws iam enable-organizations-root-sessions

# 4. Turn on IAM Identity Center (console: IAM Identity Center > Enable),
#    create a permission set, assign it to a group and an account.
```

IAM Identity Center hands each person a **permission set**, which becomes an IAM role (named `AWSReservedSSO_<set>_<hash>`) in every account it is assigned to. People never hold long-lived keys; the CLI caches a token and refreshes role credentials on demand.

### 1.3 Installing & Configuring the AWS CLI v2

The CLI v2 is a self-contained binary. It does not use your system Python.

```bash
# Linux x86_64 (use awscli-exe-linux-aarch64.zip on Graviton or other ARM machines)
curl -sSLo awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip"
unzip -q awscliv2.zip && sudo ./aws/install --update

# macOS
curl -sSLo AWSCLIV2.pkg "https://awscli.amazonaws.com/AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Windows (PowerShell, as administrator)
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi

aws --version
```

Configure SSO-based access with one wizard. It writes an `sso-session` block and a profile to `~/.aws/config`:

```bash
aws configure sso
# SSO session name: acme
# SSO start URL:    https://acme.awsapps.com/start
# SSO region:       us-east-1
# (browser opens; approve the device code)
# choose account 111122223333 and role PowerUser, default region eu-west-1
# profile name: dev

aws sso login --sso-session acme       # once a day, or when the token expires
aws sts get-caller-identity --profile dev
```

The resulting file looks like this. Reading it explains most "wrong account" incidents:

```ini
# ~/.aws/config
[sso-session acme]
sso_start_url = https://acme.awsapps.com/start
sso_region = us-east-1
sso_registration_scopes = sso:account:access

[profile dev]
sso_session = acme
sso_account_id = 111122223333
sso_role_name = PowerUser
region = eu-west-1
output = json

# A role in another account, assumed with the dev profile's credentials.
[profile prod-readonly]
source_profile = dev
role_arn = arn:aws:iam::444455556666:role/ReadOnly
role_session_name = alice-readonly
duration_seconds = 3600
region = eu-west-1

[default]
region = us-east-1
cli_pager =
```

| Setting | Effect |
| --- | --- |
| `sso_session` | Shares one sign-in across many profiles; the token refreshes automatically. |
| `source_profile` + `role_arn` | The CLI calls `sts:AssumeRole` for you and caches the result in `~/.aws/cli/cache`. |
| `role_session_name` | Shows up in CloudTrail as the last part of the assumed-role ARN. Name sessions after people or pipelines. |
| `cli_pager =` | Empty value disables the pager, which otherwise blocks scripts waiting on `less`. |
| `AWS_PROFILE` | Environment variable that selects a profile for every command in the shell. |

The CLI's `--query` flag runs a JMESPath expression on the response before printing it. Learn it once and you rarely need `jq`:

```bash
# Running instances: ID, type, AZ, Name tag, as a table.
aws ec2 describe-instances \
  --filters Name=instance-state-name,Values=running \
  --query "Reservations[].Instances[].[InstanceId,InstanceType,Placement.AvailabilityZone,Tags[?Key=='Name']|[0].Value]" \
  --output table

# Server-side filter (--filters) shrinks the response; --query shapes what is left.
aws iam list-roles --query "Roles[?starts_with(RoleName, 'AWSReservedSSO_')].RoleName"

# Every list call paginates; the CLI follows pages unless you cap it.
aws s3api list-objects-v2 --bucket orders-prod --prefix reports/ --max-items 50
```

### 1.4 The Credential Provider Chain & Temporary Credentials

The CLI and every SDK search for credentials in a fixed order and stop at the first source that answers. Most "it works on my laptop but not in the container" problems are a different link in this chain answering first.

```mermaid
flowchart TD
    Start["SDK client created"] --> Explicit{"Explicit keys passed in code?"}
    Explicit -->|yes| Use["Use them"]
    Explicit -->|no| Env{"AWS_ACCESS_KEY_ID in environment?"}
    Env -->|yes| Use
    Env -->|no| WebId{"AWS_WEB_IDENTITY_TOKEN_FILE set?"}
    WebId -->|yes| Assume["AssumeRoleWithWebIdentity"]
    WebId -->|no| Profile{"Profile in ~/.aws/config: SSO, role, process?"}
    Profile -->|yes| Use
    Profile -->|no| Container{"Container credentials URI set?"}
    Container -->|"yes: ECS task role, EKS Pod Identity"| Use
    Container -->|no| IMDS{"EC2 instance metadata reachable?"}
    IMDS -->|yes| Use
    IMDS -->|no| Fail["NoCredentialsError"]
    Assume --> Use
```

The starter wraps this in `app/identity.py`:

```python
"""Who am I? Reading the caller identity through the boto3 credential chain."""

from __future__ import annotations

import os
from typing import Any

import boto3


def make_sts_client(region: str | None = None) -> Any:
    region = region or os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")
    return boto3.client("sts", region_name=region or "us-east-1")


def principal_type(arn: str) -> str:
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
    resp = sts_client.get_caller_identity()
    return {
        "account": resp["Account"],
        "arn": resp["Arn"],
        "user_id": resp["UserId"],
        "principal_type": principal_type(resp["Arn"]),
    }
```

| Line / API | Role | What happens at runtime |
| --- | --- | --- |
| `boto3.client("sts", region_name=...)` | Creates a low-level client | No network call yet. Credentials are resolved lazily on the first request. |
| `AWS_REGION` / `AWS_DEFAULT_REGION` | Region selection | Lambda and ECS set `AWS_REGION`; the CLI reads `AWS_DEFAULT_REGION`. Checking both makes the code portable. |
| `get_caller_identity()` | "Who am I" call | Needs no IAM permission and cannot be blocked by a deny, so it is the safest credentials check there is. |
| `resp["Arn"]` | Principal ARN | A role session looks like `arn:aws:sts::111122223333:assumed-role/Deployer/ci-run-42`: STS, not IAM, and it ends with the session name. |
| `principal_type()` | Classifier | Lets the API tell a human SSO session from a long-lived IAM user, which is useful in audits. |
| `tests/test_identity.py` | Offline test | `botocore.stub.Stubber` intercepts the HTTP call and returns a canned response, so the test needs no AWS account. |

The same check in the other common SDKs shows that the chain is a shared contract, not a Python feature:

```go
// Go, SDK v2
package main

import (
	"context"
	"fmt"
	"log"

	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/sts"
)

func main() {
	ctx := context.Background()
	cfg, err := config.LoadDefaultConfig(ctx) // walks the same chain
	if err != nil {
		log.Fatal(err)
	}
	out, err := sts.NewFromConfig(cfg).GetCallerIdentity(ctx, &sts.GetCallerIdentityInput{})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(*out.Account, *out.Arn)
}
```

```javascript
// JavaScript, SDK v3 (Node.js, ES module)
import { STSClient, GetCallerIdentityCommand } from "@aws-sdk/client-sts";

const sts = new STSClient({}); // region and credentials from the default chain
const { Account, Arn } = await sts.send(new GetCallerIdentityCommand({}));
console.log(Account, Arn);
```

```java
// Java, SDK 2.x
import software.amazon.awssdk.services.sts.StsClient;
import software.amazon.awssdk.services.sts.model.GetCallerIdentityResponse;

public class WhoAmI {
    public static void main(String[] args) {
        try (StsClient sts = StsClient.create()) { // DefaultCredentialsProvider
            GetCallerIdentityResponse id = sts.getCallerIdentity();
            System.out.println(id.account() + " " + id.arn());
        }
    }
}
```

| SDK | Chain entry point | Notable difference |
| --- | --- | --- |
| boto3 | `boto3.Session()` | Session objects are not thread-safe to create concurrently; clients are thread-safe. |
| Go v2 | `config.LoadDefaultConfig(ctx)` | Returns an error you must handle; nothing is resolved until the first call. |
| JS v3 | `fromNodeProviderChain()` (implicit) | One package per service keeps Lambda bundles small. |
| Java 2.x | `DefaultCredentialsProvider` | Clients hold connection pools; create once, close on shutdown. |

**Temporary credentials** have three parts: access key ID (starting `ASIA`), secret key, and session token. Long-lived IAM user keys start with `AKIA` and have no token. If a credential leaks, a temporary one expires on its own (15 minutes to 12 hours); a long-lived key works until someone deletes it.

### 1.5 ARNs & the Anatomy of an API Request

An **Amazon Resource Name** identifies anything a policy can talk about:

```text
arn:partition:service:region:account-id:resource
arn:aws:s3:::orders-prod/reports/q3.csv              (S3: no region, no account)
arn:aws:iam::111122223333:role/Deployer              (IAM: global, so no region)
arn:aws:dynamodb:eu-west-1:111122223333:table/Orders
arn:aws:lambda:eu-west-1:111122223333:function:orders-api:live   (alias suffix)
arn:aws:sts::111122223333:assumed-role/Deployer/ci-run-42
```

| Field | Example | Gotcha |
| --- | --- | --- |
| partition | `aws` | Hard-coding `aws` breaks the code in GovCloud and China; use `${AWS::Partition}` or `data.aws_partition`. |
| service | `s3`, `iam` | The service prefix in ARNs and in actions is usually the same, but not always (for example, actions for some services use a different prefix). Check the Service Authorization Reference. |
| region | `eu-west-1` or empty | Empty for global services and for S3 bucket ARNs. |
| account | `111122223333` or empty | Empty for S3 buckets, because bucket names are globally unique. |
| resource | `table/Orders` | Separator may be `/` or `:`; wildcards in policies match across both. |

Every request is signed with **Signature Version 4**. The SDK builds a canonical string from the method, path, sorted query string, selected headers and a hash of the body, derives a signing key from the secret key, the date, the Region and the service, and sends the HMAC in the `Authorization` header. The service recomputes it. That design has three consequences you will see in practice:

- A clock more than about five minutes off produces `SignatureDoesNotMatch` or `RequestExpired`. Run NTP (Amazon Time Sync is at `169.254.169.123` inside EC2).
- The Region is part of the key, so a request signed for `us-east-1` is rejected by `eu-west-1`.
- The secret never travels over the wire, which is why you can safely use presigned URLs: they carry the signature, not the key.

```bash
# A presigned URL lets someone without AWS credentials download one object for 10 minutes.
aws s3 presign s3://orders-prod/reports/q3.csv --expires-in 600
```

### 1.6 IAM Identities: Users, Groups, Roles & Policies

IAM has four building blocks. Policies attach to the first three.

```mermaid
classDiagram
    class IAMUser {
        long-lived password or keys
        member of groups
    }
    class IAMGroup {
        collection of users
        cannot be a principal
    }
    class IAMRole {
        trust policy names who may assume
        permission policies limit the session
        max session 1-12 h
    }
    class Policy {
        JSON document
        managed or inline
    }
    IAMGroup "1" o-- "*" IAMUser
    IAMUser --> Policy : identity-based
    IAMGroup --> Policy : identity-based
    IAMRole --> Policy : identity-based
    IAMRole --> Policy : trust policy
```

- **IAM user**: a permanent identity with a password and/or access keys. Modern setups keep users for a handful of legacy integrations only; people sign in through IAM Identity Center.
- **IAM group**: a way to attach the same policies to many users. A group is not a principal, so it cannot appear in a resource policy's `Principal`.
- **IAM role**: an identity with no permanent credentials. Its **trust policy** lists who may assume it (an AWS service, another account, an OIDC provider, a SAML IdP). Its **permission policies** define what the resulting session can do. STS issues credentials valid for 15 minutes up to the role's maximum session duration (1 hour by default, up to 12 hours).
- **Policy**: a JSON document. **AWS managed** policies (`ReadOnlyAccess`) are maintained by AWS and change over time; **customer managed** policies are versioned objects you own (up to five versions); **inline** policies are embedded in a single identity and deleted with it.

Policy types by where they attach:

| Policy type | Attached to | Grants? | Typical use |
| --- | --- | --- | --- |
| Identity-based | User, group, role | Yes | What a principal may do |
| Resource-based | Bucket, queue, key, function, role (trust policy) | Yes | Who may use this resource, including other accounts |
| Permissions boundary | User or role | No, only limits | Let teams create roles without escalating privilege |
| Session policy | Passed to `AssumeRole` | No, only limits | Narrow one session further |
| SCP | Organization root, OU, account | No, only limits | Org-wide guardrails on principals |
| RCP | Organization root, OU, account | No, only limits | Org-wide guardrails on resources |
| ACL | S3 buckets/objects (legacy) | Yes | Avoid; S3 Object Ownership "bucket owner enforced" disables ACLs |

### 1.7 The Policy Language Line by Line

The starter ships this identity policy as `policies/developer-orders-read.json`. It lets a developer read shared reports, read and write their own home prefix, and never use S3 without TLS:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListOrdersBucket",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::orders-prod",
      "Condition": {
        "StringLike": {
          "s3:prefix": ["reports/*", "home/${aws:username}/*"]
        }
      }
    },
    {
      "Sid": "ReadReportsAndOwnHome",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:GetObjectVersion"],
      "Resource": [
        "arn:aws:s3:::orders-prod/reports/*",
        "arn:aws:s3:::orders-prod/home/${aws:username}/*"
      ]
    },
    {
      "Sid": "WriteOwnHomeEncryptedOnly",
      "Effect": "Allow",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::orders-prod/home/${aws:username}/*",
      "Condition": {
        "StringEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    },
    {
      "Sid": "DenyWithoutTls",
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": "*",
      "Condition": {
        "Bool": {
          "aws:SecureTransport": "false"
        }
      }
    }
  ]
}
```

| Element | Meaning | What happens at evaluation time |
| --- | --- | --- |
| `"Version": "2012-10-17"` | Policy language version | The only current version. It is a fixed string, not a date to update. Omitting it falls back to the 2008 grammar, which has no policy variables, so `${aws:username}` would be matched literally. |
| `"Sid"` | Statement ID | Free text for humans and for error messages; the starter returns it in `/iam/simulate` responses. |
| `s3:ListBucket` on the bucket ARN | Bucket-level action | `ListBucket` acts on `arn:aws:s3:::orders-prod`, not on `.../*`. Putting it on the object ARN silently grants nothing. |
| `s3:prefix` with `StringLike` | Restrict listing | The caller must send `prefix=reports/...`; a list without a prefix has no `s3:prefix` key, so `StringLike` is false and the call is implicitly denied. |
| `${aws:username}` | Policy variable | Replaced at request time with the IAM user name. For role sessions use `${aws:userid}` or a principal tag such as `${aws:PrincipalTag/team}`. |
| `Action` list | OR | Any listed action matches. Wildcards are allowed (`s3:Get*`); action names are case-insensitive. |
| `Resource` list | OR | ARNs are case-sensitive. `*` matches any characters including `/`. |
| `StringEquals` on `s3:x-amz-server-side-encryption` | Enforce SSE-KMS | Uploads without the header do not match the allow, so they fall to implicit deny. |
| `Deny` with `aws:SecureTransport = false` | Guardrail | An explicit deny cannot be overridden by any allow anywhere. |

Rules for combining conditions, all implemented in `app/iam.py`:

- Different **operators** in one `Condition` block are ANDed.
- Different **keys** under one operator are ANDed.
- Multiple **values** for one key are ORed.
- A **negated** operator (`StringNotEquals`, `ArnNotLike`, `NotIpAddress`) is true when the key is missing. That is why "deny if the encryption header is not `aws:kms`" also denies uploads that send no header at all.
- `...IfExists` makes a missing key count as a match. `Null` tests presence: `{"Null": {"aws:MultiFactorAuthAge": "true"}}` means "no MFA in this session".
- `NotAction` and `NotResource` invert the match. `Allow` with `NotAction` grants *everything except* the list, which is rarely what you want; `Deny` with `NotAction` is the standard pattern for "deny all except global services" (see 1.11).

```json
{
  "Sid": "DenySensitiveActionsWithoutRecentMfa",
  "Effect": "Deny",
  "Action": ["iam:*", "kms:ScheduleKeyDeletion", "s3:PutBucketPolicy"],
  "Resource": "*",
  "Condition": {
    "NumericGreaterThanIfExists": { "aws:MultiFactorAuthAge": "3600" }
  }
}
```

### 1.8 Policy Evaluation Logic

When a request arrives, IAM collects every policy that applies (identity, resource, boundary, session, SCPs, RCPs) and decides with a fixed order. The original version of this guide reduced it to "deny, then allow, then default deny", which is true but not enough to debug real `AccessDenied` errors. The full flow for a request within one account:

```mermaid
flowchart TD
    Start["Request: principal, action, resource, context"] --> D{"Explicit Deny in ANY applicable policy?"}
    D -->|yes| ED["Explicit deny"]
    D -->|no| O{"In an organization: do all SCP and RCP levels allow?"}
    O -->|no| ID1["Implicit deny"]
    O -->|yes| R{"Resource-based policy allows this principal?"}
    R -->|yes| A1["Allow"]
    R -->|no| I{"Identity-based policy allows?"}
    I -->|no| ID2["Implicit deny"]
    I -->|yes| B{"Permissions boundary present and allows?"}
    B -->|"present, no"| ID3["Implicit deny"]
    B -->|"absent or yes"| S{"Session policy present and allows?"}
    S -->|"present, no"| ID4["Implicit deny"]
    S -->|"absent or yes"| A2["Allow"]
```

For **cross-account** requests the rule is stricter: the caller's account must allow the action in an identity policy *and* the resource's account must allow it in a resource policy (or a role trust policy). Either side saying nothing means implicit deny.

The starter implements this flow in `app/iam.py`. The core of `evaluate()`:

```python
def evaluate(request, identity_policies=(), *, resource_policy=None, scps=None,
             permissions_boundary=None, session_policy=None, same_account=True):
    scp_levels = [[level] if isinstance(level, Mapping) else list(level) for level in scps or ()]
    everything = [("identity", p) for p in identity_policies]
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

    resource_allow = _first_match([resource_policy], request, ALLOW) if resource_policy else None
    identity_allow = _first_match(identity_policies, request, ALLOW)
    ...
```

| Line / API | Role | What happens at runtime |
| --- | --- | --- |
| `scp_levels` | Normalise SCP input | Each level (root, OU, account) can carry several attached SCPs; an allow is needed at every level. This is why removing `FullAWSAccess` from one OU blocks everything below it. |
| `everything` | All policy types | Denies are collected from every type, including boundaries and SCPs, before any allow is considered. |
| `_first_match(..., "Deny")` | Explicit deny scan | Uses `statement_applies()`: principal, action, resource and every condition must match. |
| `Decision(EXPLICIT_DENY, ..., Sid)` | Result | Carries the Sid so you can find the statement, like the encoded message in a real `AccessDenied`. |
| `same_account` branch | Cross-account rule | `False` requires both `identity_allow` and `resource_allow`. |
| boundary / session checks | Ceilings | Evaluated last; they can only turn an allow into an implicit deny. |

Try it against the running starter (1.12 shows how to start it):

```bash
curl -s localhost:8000/iam/simulate -H 'content-type: application/json' -d '{
  "action": "s3:GetObject",
  "resource": "arn:aws:s3:::orders-prod/home/bob/notes.txt",
  "principal": "arn:aws:iam::111122223333:user/alice",
  "context": {"aws:SecureTransport": "true", "aws:username": "alice"},
  "identity_policies": ['"$(cat policies/developer-orders-read.json)"']
}'
# {"decision":"ImplicitDeny","reason":"no identity or resource policy allows the action","sid":null}
```

The real engine has more inputs than the model (VPC endpoint policies, KMS grants, ACLs, the special rules for KMS key policies and IAM role trust). When the model and AWS disagree, AWS wins; use `aws iam simulate-principal-policy` and the encoded authorization message in the error to see what happened:

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:role/Deployer \
  --action-names s3:PutObject \
  --resource-arns arn:aws:s3:::orders-prod/home/alice/x \
  --context-entries "ContextKeyName=s3:x-amz-server-side-encryption,ContextKeyValues=aws:kms,ContextKeyType=string" \
  --query "EvaluationResults[].[EvalActionName,EvalDecision]"

# Some services return an encoded reason with AccessDenied; decode it (needs sts:DecodeAuthorizationMessage).
aws sts decode-authorization-message --encoded-message "$MSG" \
  --query DecodedMessage --output text | python -m json.tool
```

### 1.9 Roles, STS AssumeRole & Cross-Account Access

Engineers do not get IAM users in production accounts. They assume a role there, and STS returns credentials scoped to that role.

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer in account A (111122223333)
    participant STS as AWS STS
    participant Prod as Role Deployer in account B (444455556666)
    participant S3 as S3 bucket in account B
    Dev->>STS: AssumeRole(RoleArn=arn:aws:iam::444455556666:role/Deployer)
    STS->>STS: Account A identity policy allows sts:AssumeRole on that ARN?
    STS->>Prod: Trust policy of Deployer allows account A principal?
    STS-->>Dev: AccessKeyId ASIA..., SecretAccessKey, SessionToken, Expiration
    Dev->>S3: PutObject signed with the session credentials
    S3-->>Dev: 200 OK (role permissions evaluated, not the developer's)
```

Both sides must agree. In account B, the role's trust policy names who may assume it:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "SharedServicesDeployersOnly",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:root" },
      "Action": ["sts:AssumeRole", "sts:TagSession", "sts:SetSourceIdentity"],
      "Condition": {
        "ArnLike": { "aws:PrincipalArn": "arn:aws:iam::111122223333:role/AWSReservedSSO_Deployer_*" },
        "StringEquals": { "aws:PrincipalOrgID": "o-a1b2c3d4e5" }
      }
    }
  ]
}
```

In account A, the caller needs an identity policy allowing `sts:AssumeRole` on `arn:aws:iam::444455556666:role/Deployer`. Naming the account root in the trust policy does not trust "everyone in account A"; it delegates the decision to account A's own IAM policies, which is why the `aws:PrincipalArn` condition narrows it further.

```bash
# Assume and export the session for one shell.
read -r AK SK ST < <(aws sts assume-role \
  --role-arn arn:aws:iam::444455556666:role/Deployer \
  --role-session-name "alice-$(date +%s)" \
  --query "Credentials.[AccessKeyId,SecretAccessKey,SessionToken]" --output text)
export AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST
aws sts get-caller-identity   # ...:assumed-role/Deployer/alice-1767225600
```

**Third parties and the confused deputy.** When a vendor's account assumes a role in yours, require an `sts:ExternalId` that the vendor generates per customer. Without it, another customer of the same vendor could ask the vendor to act on your role ARN.

```json
{
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::999900001111:root" },
  "Action": "sts:AssumeRole",
  "Condition": { "StringEquals": { "sts:ExternalId": "acme-7f3c2a" } }
}
```

**CI without keys: OIDC federation.** GitHub Actions, GitLab and most CI systems issue a signed OIDC token per job. AWS trusts the issuer once, and the role's trust policy pins the repository and branch. The starter ships `policies/trust-github-oidc.json`, and `tests/test_iam.py::test_oidc_trust_policy_pins_repository_and_branch` proves a fork cannot assume the role:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "GitHubActionsMainBranchOnly",
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:TheLearningHubOrg/learn-aws:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

```yaml
# .github/workflows/deploy.yml (excerpt)
permissions:
  id-token: write   # lets the job request an OIDC token
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::111122223333:role/deploy
          aws-region: eu-west-1
      - run: aws sts get-caller-identity
```

| Trust option | Who assumes | Key condition | Risk if you skip the condition |
| --- | --- | --- | --- |
| Same-account role | Principals in the account | `aws:PrincipalArn` | Any principal with `sts:AssumeRole` on `*` can use it. |
| Cross-account role | Another account | `aws:PrincipalArn`, `aws:PrincipalOrgID` | Every admin in the other account can assume it. |
| Third-party role | Vendor account | `sts:ExternalId` | Confused deputy. |
| OIDC (CI) | CI job | `:aud` and `:sub` | Any repository on the same CI platform can assume the role. |
| Service role | `lambda.amazonaws.com`, `ecs-tasks.amazonaws.com` | `aws:SourceAccount`, `aws:SourceArn` | Confused deputy through the service in another account. |

### 1.10 Permissions Boundaries, Session Policies & ABAC

**Permissions boundaries** solve the delegation problem: you want application teams to create roles for their Lambda functions without being able to create an admin role. A boundary is a managed policy attached to a user or role that caps its effective permissions. The effective permission is the intersection of identity policy and boundary.

The starter's `policies/boundary-app-team.json` caps an admin policy at a few data services and denies IAM entirely:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AppTeamCeiling",
      "Effect": "Allow",
      "Action": ["s3:*", "dynamodb:*", "sqs:*", "logs:*", "cloudwatch:*"],
      "Resource": "*"
    },
    {
      "Sid": "NeverTouchIam",
      "Effect": "Deny",
      "Action": "iam:*",
      "Resource": "*"
    }
  ]
}
```

To make delegation safe, the team's own role may create roles only if the new role carries the same boundary:

```json
{
  "Sid": "CreateRolesOnlyWithBoundary",
  "Effect": "Allow",
  "Action": ["iam:CreateRole", "iam:PutRolePermissionsBoundary", "iam:AttachRolePolicy", "iam:PutRolePolicy"],
  "Resource": "arn:aws:iam::111122223333:role/app/*",
  "Condition": {
    "StringEquals": {
      "iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/boundary-app-team"
    }
  }
}
```

**Session policies** narrow a single `AssumeRole` call. A broker service can hand out credentials limited to one tenant's prefix without creating a role per tenant:

```python
import json

import boto3

sts = boto3.client("sts")
session_policy = {
    "Version": "2012-10-17",
    "Statement": [{
        "Effect": "Allow",
        "Action": ["s3:GetObject", "s3:PutObject"],
        "Resource": "arn:aws:s3:::tenant-data/tenant-42/*",
    }],
}
creds = sts.assume_role(
    RoleArn="arn:aws:iam::111122223333:role/TenantBroker",
    RoleSessionName="tenant-42",
    Policy=json.dumps(session_policy),   # cannot grant more than the role has
    DurationSeconds=900,
)["Credentials"]
```

**Attribute-based access control (ABAC)** writes one policy that compares tags on the principal with tags on the resource, instead of one policy per team:

```json
{
  "Sid": "SameTeamOnly",
  "Effect": "Allow",
  "Action": ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:Query"],
  "Resource": "arn:aws:dynamodb:*:111122223333:table/*",
  "Condition": {
    "StringEquals": { "aws:ResourceTag/team": "${aws:PrincipalTag/team}" }
  }
}
```

| Approach | Policies to maintain | Scales with | Weak spot |
| --- | --- | --- | --- |
| RBAC (one role per job) | Grows with teams times resources | Number of roles | Role sprawl; every new resource needs a policy edit |
| ABAC (tags) | Few, stable | Tag discipline | Anyone who can change tags can change access; protect `aws:TagKeys` with SCPs |
| Session policies | Generated per request | Code | Broker must be trusted and audited |

### 1.11 AWS Organizations, SCPs & RCPs

AWS Organizations groups accounts into a tree of organizational units (OUs). Policies attached higher in the tree apply to everything below.

```mermaid
flowchart TD
    Root["Root: management account"] --> SecurityOU["Security OU"]
    Root --> InfraOU["Infrastructure OU"]
    Root --> WorkloadsOU["Workloads OU"]
    Root --> SandboxOU["Sandbox OU"]
    SecurityOU --> LogArchive["Log Archive account"]
    SecurityOU --> Audit["Security Tooling account"]
    InfraOU --> Network["Network hub account"]
    InfraOU --> Shared["Shared services: CI, artifact registries"]
    WorkloadsOU --> Prod["Prod OU: one account per workload"]
    WorkloadsOU --> NonProd["Non-prod OU"]
```

**Service control policies (SCPs)** set the maximum permissions for principals in member accounts. They never grant anything: a principal still needs an identity or resource policy. Facts that matter in design reviews:

- SCPs apply to every principal in a member account, **including its root user**.
- SCPs do **not** apply to the management account, which is why you run no workloads there.
- SCPs do **not** restrict service-linked roles, so AWS services keep working.
- An allow must exist at every level from the root to the account. The default `FullAWSAccess` SCP provides that; replacing it with an allow-list at one OU restricts everything below.

The starter's `policies/scp-region-guard.json` keeps workloads in two Regions while leaving global services and a break-glass role alone:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyOutsideApprovedRegions",
      "Effect": "Deny",
      "NotAction": ["iam:*", "organizations:*", "route53:*", "cloudfront:*", "sts:*", "support:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": { "aws:RequestedRegion": ["us-east-1", "eu-west-1"] },
        "ArnNotLike": { "aws:PrincipalArn": "arn:aws:iam::*:role/OrgBreakGlass" }
      }
    }
  ]
}
```

| Component | Behaviour | Why it is there |
| --- | --- | --- |
| `Deny` + `NotAction` | Denies every action except the listed global ones | Global services report `us-east-1` as their Region; without the exemption you lock yourself out of IAM and Route 53. |
| `aws:RequestedRegion` | Region of the API endpoint called | Blocks resource creation in, say, `ap-northeast-1`. |
| `ArnNotLike` on `aws:PrincipalArn` | Exempts one role | Both conditions must be true for the deny to apply (AND), so the break-glass role is never denied. |
| `sts:*` in the exemption | Keeps regional STS endpoints usable | Otherwise `AssumeRole` against a regional endpoint outside the list fails. |

**Resource control policies (RCPs)** are the resource-side twin: they cap what anyone can do to resources in your accounts, for the services that support them (S3, STS, KMS, SQS, Secrets Manager and others). Together with SCPs they let you build a **data perimeter**: only your identities, only on your resources, only from your networks.

| Guardrail | Applies to | Example |
| --- | --- | --- |
| SCP | Principals in member accounts | "No one may disable CloudTrail", "only these Regions" |
| RCP | Resources in member accounts | "No principal outside the org may read our S3 objects" |
| Declarative policy | Service configuration | "IMDSv2 required", "no public AMIs", enforced by the service itself |
| Permissions boundary | One user or role | "This team's roles may never touch IAM" |

### 1.12 Running the Starter Project

The starter is a small FastAPI service whose modules map to Stages 1-3:

```text
app/
  main.py        HTTP API (FastAPI)
  iam.py         Stage 1: policy evaluation model
  identity.py    Stage 1: credential chain and GetCallerIdentity
  network.py     Stage 2: VPC subnet planner
  compute.py     Stage 3: instance types, target tracking, Lambda maths
policies/        IAM, SCP, boundary, bucket and trust policies used by the tests
infra/terraform/vpc/   Stage 2: tested Terraform VPC module
tests/           pytest suite (no AWS account needed)
```

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
ruff check . && pytest -q
uvicorn app.main:app --reload                          # http://localhost:8000/docs

curl -s localhost:8000/health                          # {"status":"ok"}
curl -s localhost:8000/whoami                          # your identity, or 503 without credentials
curl -s "localhost:8000/vpc/plan?cidr=10.0.0.0/16&prefix=20" | python -m json.tool

# The same thing in Docker, as CI runs it:
docker build -t learn-aws . && docker run --rm -p 8000:8000 learn-aws
docker run --rm -p 8000:8000 -e AWS_PROFILE=dev -v ~/.aws:/home/appuser/.aws:ro learn-aws
```

| Endpoint | Stage | Purpose |
| --- | --- | --- |
| `GET /health` | n/a | Liveness for Docker, ECS and the CI smoke test |
| `GET /whoami` | 1.4 | Caller identity via the default credential chain |
| `POST /iam/simulate` | 1.8 | Evaluate a request against identity, resource, SCP, boundary and session policies |
| `GET /vpc/plan` | 2.1 | Carve a VPC into public, private and isolated subnets per AZ |
| `GET /vpc/reserved/{base}/{prefix}` | 2.1 | The five reserved addresses of a subnet |
| `GET /compute/instance-types/{name}` | 3.1 | Decode an instance type name |
| `POST /compute/target-tracking` | 3.4 | Desired capacity for a target-tracking policy |
| `GET /compute/lambda-concurrency` | 3.8 | Concurrency needed for a request rate and duration |

### 1.13 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Using root or an IAM user's long-lived keys for daily work | Keys found in a public repo; `AKIA...` keys in `~/.aws/credentials` | IAM Identity Center for people, roles for workloads, OIDC for CI. |
| `s3:ListBucket` granted on `arn:aws:s3:::bucket/*` | `AccessDenied` on `ListObjectsV2` although "the policy allows S3" | Bucket-level actions take the bucket ARN; object actions take `bucket/*`. |
| Missing `"Version": "2012-10-17"` | `${aws:username}` matched literally; access silently denied | Always set the version string. |
| `Allow` with `NotAction` | Policy grants far more than intended (every service except one) | Use `NotAction` only with `Deny`. |
| Trust policy naming `arn:aws:iam::ACCOUNT:root` with no condition | Every admin in the trusted account can assume the role | Add `aws:PrincipalArn` (and `aws:PrincipalOrgID`). |
| GitHub OIDC trust with only the `aud` condition | Any GitHub repository can assume the role | Pin `:sub` to `repo:ORG/REPO:ref:refs/heads/main` or an environment. |
| Expecting IAM changes to apply instantly | First call after `put-role-policy` fails with `AccessDenied`, the retry works | IAM is eventually consistent; retry with backoff in automation. |
| Clock skew on a VM or container | `SignatureDoesNotMatch` or `RequestExpired: Request has expired` | Sync time (chrony/NTP, Amazon Time Sync `169.254.169.123`). |
| `AWS_ACCESS_KEY_ID` left in the shell | CLI ignores `--profile`-less SSO setup and talks to the wrong account | `env | grep AWS_`, unset stale variables; check with `aws sts get-caller-identity`. |
| SCP replaces `FullAWSAccess` with a short allow-list | Whole OU breaks: `... with an explicit deny in a service control policy` or implicit deny | Keep `FullAWSAccess` and write deny-based SCPs. |
| SCP region guard without global service exemptions | IAM, Route 53 or Support calls fail everywhere | Exempt global services with `NotAction`. |

### 1.14 Best Practices

- **One account per workload and environment**: the account is the only boundary that also isolates quotas and the bill.
- **No long-lived credentials for humans or CI**: temporary credentials expire on their own, keys do not.
- **Start from AWS managed job-function policies, then tighten with IAM Access Analyzer's policy generation**: it builds a policy from 90 days of CloudTrail activity, which beats guessing.
- **Deny-list SCPs, not allow-lists**: deny statements are additive and easy to reason about; allow-lists break new services silently.
- **Condition every trust policy**: `aws:PrincipalArn`, `aws:PrincipalOrgID`, `sts:ExternalId` or OIDC `sub`, depending on who assumes.
- **Name sessions**: `role_session_name` and `sts:SetSourceIdentity` make CloudTrail tell you which human or pipeline acted.
- **Turn on IAM Access Analyzer external and unused access findings**: they list resources shared outside the org and permissions nobody has used.
- **Test policies like code**: keep them in the repo, unit-test the intent (as `tests/test_iam.py` does), and run `aws accessanalyzer validate-policy` in CI.

```bash
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY \
  --policy-document file://policies/developer-orders-read.json \
  --query "findings[].[findingType,issueCode]" --output table
```

### 1.15 Hands-on Exercise

Write a policy that lets a support engineer read DynamoDB items only for their own team and only with MFA, then prove it with the starter.

1. Create `policies/support-dynamodb.json` that allows `dynamodb:GetItem` and `dynamodb:Query` on `arn:aws:dynamodb:*:111122223333:table/*` when `aws:ResourceTag/team` equals `${aws:PrincipalTag/team}`, plus a `Deny` on all `dynamodb:*` when `aws:MultiFactorAuthPresent` is not `true` (use `BoolIfExists`).
2. Add tests to `tests/test_iam.py` for three requests: same team with MFA (expect `Allow`), other team with MFA (expect `ImplicitDeny`), same team without MFA (expect `ExplicitDeny`).
3. Run `pytest -q tests/test_iam.py`.

Expected output: all tests pass. The decision for the no-MFA case carries the Sid of your deny statement. The patterns you need are already in `policies/developer-orders-read.json` (deny with `Bool`) and `tests/test_iam.py::test_permissions_boundary_caps_an_admin_policy` (checking each effect).

[Back to top ⤴️](#-table-of-contents)

---

## 2. Stage 2: Networking & VPC Architecture

A VPC is the network every EC2 instance, container, Lambda function with VPC access, database and load balancer lives in. This stage builds one from the address plan up: CIDR sizing, subnet tiers, routing, gateways, firewalls, private access to AWS services, multi-VPC connectivity, DNS and troubleshooting. Prerequisite: Stage 1 and basic IP subnetting. At the end you can design a three-tier multi-AZ VPC, explain every route in it, and deploy it from the tested Terraform module in `infra/terraform/vpc`.

```mermaid
flowchart TB
    Internet(("Internet")) --> IGW["Internet gateway"]
    subgraph VPC["VPC 10.0.0.0/16"]
        subgraph Pub["Public tier, one subnet per AZ"]
            ALB["Application Load Balancer"]
            NAT["NAT gateway per AZ"]
        end
        subgraph Priv["Private tier"]
            App["ECS tasks, EC2, Lambda ENIs"]
        end
        subgraph Iso["Isolated tier"]
            DB["Aurora, ElastiCache"]
        end
        GWE["S3 gateway endpoint"]
    end
    IGW --> ALB
    ALB --> App
    App --> DB
    App -->|"0.0.0.0/0"| NAT
    NAT --> IGW
    App --> GWE
```

### 2.1 VPC Fundamentals & CIDR Planning

A **VPC** is a Regional, logically isolated network with one or more IPv4 CIDR blocks (and optionally IPv6). A **subnet** lives in exactly one AZ and takes a slice of the VPC range. Both the VPC and each subnet must be between **/16 (65,536 addresses) and /28 (16 addresses)**.

AWS keeps **five addresses in every subnet**. In `10.0.1.0/24`:

| Address | Purpose |
| --- | --- |
| `10.0.1.0` | Network address |
| `10.0.1.1` | VPC router |
| `10.0.1.2` | Reserved for DNS (the Route 53 Resolver answers on the VPC base + 2, `10.0.0.2`, and on `169.254.169.253`) |
| `10.0.1.3` | Reserved for future use |
| `10.0.1.255` | Network broadcast (VPCs do not support broadcast; AWS reserves it anyway) |

So a `/24` gives 251 usable addresses, a `/28` gives 11. The starter's `app/network.py` encodes this:

```python
AWS_RESERVED_PER_SUBNET = 5
MIN_PREFIX = 16  # largest VPC or subnet AWS accepts (/16)
MAX_PREFIX = 28  # smallest VPC or subnet AWS accepts (/28)


def _network(cidr: str) -> ipaddress.IPv4Network:
    try:
        net = ipaddress.IPv4Network(cidr, strict=True)
    except ValueError as exc:
        raise ValueError(f"{cidr!r} is not a valid IPv4 network address: {exc}") from exc
    if not MIN_PREFIX <= net.prefixlen <= MAX_PREFIX:
        raise ValueError(f"AWS accepts /{MIN_PREFIX} to /{MAX_PREFIX}, got /{net.prefixlen}")
    return net


def usable_addresses(cidr: str) -> int:
    return _network(cidr).num_addresses - AWS_RESERVED_PER_SUBNET


def reserved_addresses(cidr: str) -> dict[str, str]:
    net = _network(cidr)
    return {
        "network": str(net.network_address),
        "vpc_router": str(net.network_address + 1),
        "dns": str(net.network_address + 2),
        "reserved": str(net.network_address + 3),
        "broadcast": str(net.broadcast_address),
    }
```

| Line / API | Role | What happens at runtime |
| --- | --- | --- |
| `ipaddress.IPv4Network(cidr, strict=True)` | Parse and validate | `10.0.1.5/24` raises because host bits are set; AWS rejects the same input with `InvalidSubnet.Range`. |
| `MIN_PREFIX <= prefixlen <= MAX_PREFIX` | AWS size limits | Mirrors the API rule; `10.0.0.0/8` is valid IP but not a valid VPC. |
| `num_addresses - 5` | Usable count | The number EC2 shows as "Available IPv4 addresses" in an empty subnet. |
| `network_address + 1/2/3` | Reserved hosts | Explains why the first instance in `10.0.1.0/24` gets `10.0.1.4` at the earliest. |

**Planning rules that save you a re-IP later:**

- **Pick ranges that do not overlap** with on-premises networks, other VPCs and partner networks. Peering, Transit Gateway and VPN all refuse or misroute overlapping ranges. Allocate from a central plan or **Amazon VPC IP Address Manager (IPAM)**.
- **Size for the biggest consumer.** EKS with the VPC CNI gives each pod a VPC IP; a 50-node cluster can burn thousands of addresses. A `/16` per production VPC with `/20` subnets is a sane default; add secondary CIDRs (for example from `100.64.0.0/10`) for pods if needed.
- **Avoid `172.17.0.0/16`.** It is Docker's default bridge network, and hosts running Docker cannot reach a VPC range that collides with it.
- **Keep the plan regular.** Same tier at the same offset in every AZ makes route tables, NACLs and firewall rules readable.

### 2.2 Subnet Tiers & Route Tables

A subnet's "type" is not a setting. It is decided entirely by the **route table** associated with it.

| Tier | Default route | Inbound from internet | Typical residents |
| --- | --- | --- | --- |
| **Public** | `0.0.0.0/0 -> igw-...` | Possible (only for resources with a public IP) | ALB/NLB nodes, NAT gateways, bastion-free designs keep nothing else here |
| **Private** | `0.0.0.0/0 -> nat-...` in the same AZ | No | ECS tasks, EC2 app servers, EKS nodes, Lambda ENIs |
| **Isolated** | none (only the `local` route) | No, and no outbound either | Aurora/RDS, ElastiCache, internal-only services |

The original version of this guide used `10.0.20.0/24` for two different subnets in its diagram, which AWS would reject with `InvalidSubnet.Conflict`. The starter's planner removes that class of mistake by carving subnets in a fixed order:

```python
def plan_subnets(vpc_cidr, azs, *, new_prefix=20, tiers=("public", "private", "isolated")):
    vpc = _network(vpc_cidr)
    ...
    needed = len(tiers) * len(azs)
    blocks = vpc.subnets(new_prefix=new_prefix)
    available = 2 ** (new_prefix - vpc.prefixlen)
    if needed > available:
        raise ValueError(f"{vpc_cidr} holds {available} /{new_prefix} subnets, but {needed} are needed")

    plan = []
    for tier in tiers:
        for az in azs:
            block = next(blocks)
            plan.append(Subnet(tier=tier, az=az, cidr=str(block),
                               usable=block.num_addresses - AWS_RESERVED_PER_SUBNET,
                               default_route=TIER_ROUTES[tier]))
    return plan
```

`GET /vpc/plan?cidr=10.0.0.0/16&prefix=20` returns:

| Tier | us-east-1a | us-east-1b | us-east-1c | Usable each |
| --- | --- | --- | --- | --- |
| public | 10.0.0.0/20 | 10.0.16.0/20 | 10.0.32.0/20 | 4,091 |
| private | 10.0.48.0/20 | 10.0.64.0/20 | 10.0.80.0/20 | 4,091 |
| isolated | 10.0.96.0/20 | 10.0.112.0/20 | 10.0.128.0/20 | 4,091 |
| spare | 10.0.144.0/20 to 10.0.240.0/20 (7 blocks) | | | for new tiers or AZs |

**How routing decides.** Every route table has an implicit `local` route for the VPC CIDR that cannot be removed or overridden by a less specific route. Beyond that, the **most specific (longest prefix) match wins**. A `10.0.0.0/8 -> tgw-...` route sends on-premises traffic to Transit Gateway while `10.0.0.0/16 local` keeps intra-VPC traffic local.

```mermaid
flowchart LR
    Pkt["Packet to 10.20.5.9"] --> RT{"Route table of source subnet"}
    RT -->|"10.0.0.0/16 local: no match"| X1["skip"]
    RT -->|"10.20.0.0/16 -> pcx-...: /16 match"| Peer["VPC peering"]
    RT -->|"10.0.0.0/8 -> tgw-...: /8 match, less specific"| X2["not chosen"]
    RT -->|"0.0.0.0/0 -> nat-...: /0 match"| X3["not chosen"]
```

```bash
# Which route table does a subnet use? (No explicit association means the VPC's main table.)
aws ec2 describe-route-tables \
  --filters Name=association.subnet-id,Values=subnet-0abc1234 \
  --query "RouteTables[].Routes[].[DestinationCidrBlock,GatewayId,NatGatewayId,TransitGatewayId,State]" \
  --output table
```

Leave the **main route table** with only the local route and associate every subnet explicitly. A new subnet created by someone in a hurry then lands isolated rather than public.

### 2.3 Internet Gateways, NAT Gateways & Egress-Only Internet Gateways

| Gateway | Direction | Scope | Cost model | Use |
| --- | --- | --- | --- | --- |
| **Internet gateway (IGW)** | In and out, for resources with a public IP | One per VPC, highly available by design | No hourly charge; normal data transfer applies | Public subnets |
| **NAT gateway** | Out only (IPv4), many private IPs share one public IP | Zonal: lives in one AZ | Hourly charge plus a per-GB processing charge (about 0.045 USD/GB in us-east-1) | Private subnets that must reach the internet |
| **Egress-only IGW** | Out only (IPv6) | One per VPC | No hourly charge | IPv6 private subnets |
| **Private NAT gateway** | Out only, to other private networks | Zonal | Hourly plus per GB | Overlapping CIDRs reaching on-premises via Transit Gateway |

**NAT gateway per AZ, not one shared.** A NAT gateway lives in one AZ. If private subnets in three AZs share one, an outage in that AZ cuts egress for all three, and the two other AZs pay cross-AZ transfer (about 0.01 USD/GB each way) on every byte. The Terraform module defaults to one per AZ and offers `single_nat_gateway = true` for dev accounts:

```hcl
resource "aws_nat_gateway" "this" {
  count         = local.nat_count                          # 1 or one per AZ
  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.public[count.index].id
  depends_on    = [aws_internet_gateway.this]
}

resource "aws_route" "private_nat" {
  count                  = local.az_count
  route_table_id         = aws_route_table.private[count.index].id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = aws_nat_gateway.this[var.single_nat_gateway ? 0 : count.index].id
}
```

**What NAT gateways cannot do:** accept inbound connections, act as a bastion, filter by domain name (use AWS Network Firewall or a proxy for egress filtering), or exceed their per-gateway bandwidth and connection limits (about 55,000 simultaneous connections to a single destination IP and port; add Elastic IPs to the gateway if you hit `ErrorPortAllocation`).

**Public IPv4 cost.** Every public IPv4 address is billed per hour (0.005 USD), including Elastic IPs on NAT gateways and auto-assigned IPs on instances. IPv6 addresses are free. A dual-stack VPC with an egress-only IGW for IPv6 traffic reduces both NAT processing and IPv4 charges for destinations that support IPv6.

### 2.4 Security Groups vs Network ACLs

```mermaid
flowchart LR
    In["Inbound packet"] --> NACL["Network ACL on the subnet: stateless, ordered rules"]
    NACL --> SG["Security group on the ENI: stateful, allow-only"]
    SG --> ENI["Instance, task or function ENI"]
    ENI --> SGout["SG outbound: reply allowed by connection tracking"]
    SGout --> NACLout["NACL outbound: reply must match an explicit rule"]
```

| Feature | Security group | Network ACL |
| --- | --- | --- |
| Attached to | Elastic network interface (instance, task, endpoint, load balancer) | Subnet |
| State | Stateful: replies to allowed traffic are allowed automatically | Stateless: replies need their own rule, usually ephemeral ports `1024-65535` |
| Rules | Allow only | Allow and deny |
| Evaluation | All rules together; any match allows | In order by rule number, first match wins |
| Sources | CIDRs, prefix lists, **other security groups** | CIDRs only |
| Default | New SG: no inbound, all outbound | Default NACL: allow all; custom NACL: deny all |
| Use for | Primary workload firewall | Coarse subnet-level blocks, compliance "deny this range" |

The most useful security group feature is **referencing another group** as the source. Rules then follow workloads as they scale, instead of tracking IPs:

```bash
# ALB accepts HTTPS from anywhere; the app accepts 8080 only from the ALB's group;
# the database accepts 5432 only from the app's group.
ALB_SG=$(aws ec2 create-security-group --group-name alb --description "public ALB" \
  --vpc-id "$VPC" --query GroupId --output text)
APP_SG=$(aws ec2 create-security-group --group-name app --description "app tasks" \
  --vpc-id "$VPC" --query GroupId --output text)
DB_SG=$(aws ec2 create-security-group --group-name db --description "aurora" \
  --vpc-id "$VPC" --query GroupId --output text)

aws ec2 authorize-security-group-ingress --group-id "$ALB_SG" \
  --ip-permissions 'IpProtocol=tcp,FromPort=443,ToPort=443,IpRanges=[{CidrIp=0.0.0.0/0}]'
aws ec2 authorize-security-group-ingress --group-id "$APP_SG" \
  --ip-permissions "IpProtocol=tcp,FromPort=8080,ToPort=8080,UserIdGroupPairs=[{GroupId=$ALB_SG}]"
aws ec2 authorize-security-group-ingress --group-id "$DB_SG" \
  --ip-permissions "IpProtocol=tcp,FromPort=5432,ToPort=5432,UserIdGroupPairs=[{GroupId=$APP_SG}]"
```

The Terraform module also manages `aws_default_security_group` with no rules. The default group allows all traffic between its members, so anything launched without an explicit group would otherwise be open to everything else that forgot one.

A NACL that blocks one abusive range while leaving the rest open shows the ordering rule:

| Rule # | Direction | Protocol | Ports | Source/Dest | Action |
| --- | --- | --- | --- | --- | --- |
| 90 | Inbound | All | All | `198.51.100.0/24` | DENY |
| 100 | Inbound | TCP | 443 | `0.0.0.0/0` | ALLOW |
| 110 | Inbound | TCP | 1024-65535 | `0.0.0.0/0` | ALLOW (replies to outbound calls) |
| * | Inbound | All | All | `0.0.0.0/0` | DENY |
| 100 | Outbound | TCP | 1024-65535 | `0.0.0.0/0` | ALLOW (replies to clients) |
| 110 | Outbound | TCP | 443 | `0.0.0.0/0` | ALLOW (calls to HTTPS APIs) |

### 2.5 VPC Endpoints & PrivateLink

Without endpoints, a private subnet reaches S3, ECR or Secrets Manager through the NAT gateway and pays NAT processing on every byte. Endpoints keep the traffic on the AWS network and let you attach policies to it.

| Endpoint type | Services | How it works | Cost |
| --- | --- | --- | --- |
| **Gateway endpoint** | S3 and DynamoDB only | Adds a route for the service's prefix list (`pl-...`) to chosen route tables | Free |
| **Interface endpoint** (PrivateLink) | Most AWS services, plus partner and your own services | An ENI with a private IP in each chosen subnet; private DNS makes `sqs.eu-west-1.amazonaws.com` resolve to it | Per AZ per hour plus per GB |
| **Gateway Load Balancer endpoint** | Inspection appliances | Steers traffic through a GWLB for firewalls/IDS | Per hour plus per GB |

The module adds a free S3 gateway endpoint to the private and isolated route tables:

```hcl
resource "aws_vpc_endpoint" "s3" {
  vpc_id            = aws_vpc.this.id
  service_name      = "com.amazonaws.${var.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = concat(aws_route_table.private[*].id, [aws_route_table.isolated.id])
}
```

Endpoints are also a security control. An **endpoint policy** limits what can be reached through the endpoint, and a **bucket policy** can require that requests come through it:

```json
{
  "Sid": "OnlyThroughOurEndpoint",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::orders-prod", "arn:aws:s3:::orders-prod/*"],
  "Condition": {
    "StringNotEquals": { "aws:SourceVpce": "vpce-0a1b2c3d4e5f60718" },
    "BoolIfExists": { "aws:PrincipalIsAWSService": "false" }
  }
}
```

**Interface endpoints a fully private EKS or ECS subnet needs** (no NAT at all): `ecr.api`, `ecr.dkr`, the S3 gateway endpoint (image layers live in S3), `logs`, `sts`, plus `ssm`, `ssmmessages` and `ec2messages` for Session Manager. Each costs per AZ per hour, so a shared endpoint VPC behind Transit Gateway pays off once you have many VPCs.

**PrivateLink for your own services.** Put an NLB in front of your service, create an endpoint service, and consumers in other accounts create interface endpoints to it. Neither side sees the other's CIDR, so overlapping ranges are fine, and the consumer can only reach that one service.

### 2.6 VPC Peering vs Transit Gateway vs Cloud WAN

```mermaid
flowchart LR
    subgraph Peering["Peering: full mesh"]
        A1["VPC A"] --- B1["VPC B"]
        B1 --- C1["VPC C"]
        A1 --- C1
    end
    subgraph Hub["Transit Gateway: hub and spoke"]
        TGW(("TGW"))
        A2["VPC A"] --- TGW
        B2["VPC B"] --- TGW
        C2["VPC C"] --- TGW
        VPN["Site-to-Site VPN or Direct Connect"] --- TGW
    end
```

| Option | Topology | Transitive routing | Scale | Cost | Pick it when |
| --- | --- | --- | --- | --- | --- |
| **VPC peering** | Point to point | No: A-B and B-C does not give A-C | n(n-1)/2 links (50 VPCs = 1,225) | No hourly charge; inter-AZ/Region transfer applies | A few VPCs, highest bandwidth, lowest latency |
| **Transit Gateway** | Regional hub | Yes, controlled by TGW route tables | Thousands of attachments | Per attachment per hour plus per GB processed | Many VPCs, on-premises links, segmentation (prod vs non-prod route tables) |
| **Cloud WAN** | Global, policy-defined core network | Yes, across Regions | Global | Per core network edge plus attachments | Multi-Region networks managed as one policy document |
| **PrivateLink** | Service-level, one direction | n/a | Per service | Per endpoint hour plus per GB | Exposing one service, overlapping CIDRs |
| **VPC Lattice** | Service network (L7) | n/a | Per service network | Per service hour plus requests | Service-to-service auth with IAM across accounts and VPCs |

Transit Gateway **route tables** are how you segment: attach production VPCs to a `prod` route table and non-production to `nonprod`, propagate only the shared-services VPC into both, and production and development can never talk directly.

### 2.7 DNS in a VPC: Route 53 Resolver & Private Hosted Zones

Every VPC has a recursive resolver, the **Route 53 Resolver**, at the VPC base address + 2 and at `169.254.169.253`. It answers for:

- public DNS names,
- AWS-provided private names (`ip-10-0-48-12.ec2.internal`) when `enable_dns_hostnames` and `enable_dns_support` are on (the module sets both, and interface endpoints with private DNS need them),
- **private hosted zones** associated with the VPC (`orders.internal`),
- forwarding rules to on-premises DNS through **Resolver outbound endpoints**, and answers to on-premises clients through **inbound endpoints**.

```bash
# A private zone visible only inside the VPC.
aws route53 create-hosted-zone --name orders.internal \
  --caller-reference "$(date +%s)" \
  --vpc VPCRegion=eu-west-1,VPCId="$VPC" \
  --hosted-zone-config PrivateZone=true,Comment="internal service names"
```

| Need | Resolver feature |
| --- | --- |
| On-premises clients resolve AWS private names | Inbound endpoint plus a conditional forwarder on-premises |
| AWS workloads resolve `corp.example.com` | Outbound endpoint plus a forwarding rule, shared to accounts with AWS RAM |
| Block lookups of known-bad domains | Route 53 Resolver DNS Firewall |
| Audit which workload resolved what | Resolver query logging to CloudWatch Logs or S3 |

### 2.8 The Terraform VPC Module Line by Line

`infra/terraform/vpc` replaces the incomplete snippet from earlier versions of this guide (it referenced `aws_subnet.public` without defining it). It is a complete module with variable validation and an offline test suite. The subnet blocks:

```hcl
locals {
  az_count  = length(var.azs)
  nat_count = var.single_nat_gateway ? 1 : local.az_count

  tier_offset = {
    public   = 0
    private  = local.az_count
    isolated = 2 * local.az_count
  }
}

resource "aws_vpc" "this" {
  cidr_block           = var.cidr_block
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = merge(local.common_tags, { Name = var.name })
}

resource "aws_subnet" "private" {
  count             = local.az_count
  vpc_id            = aws_vpc.this.id
  availability_zone = var.azs[count.index]
  cidr_block        = cidrsubnet(var.cidr_block, var.subnet_newbits, local.tier_offset.private + count.index)
  tags              = merge(local.common_tags, { Name = "${var.name}-private-${var.azs[count.index]}", Tier = "private" })
}
```

| Line / API | Role | What happens at plan/apply time |
| --- | --- | --- |
| `count = local.az_count` | One subnet per AZ | Adding an AZ to `azs` adds subnets at the end; it does not renumber existing ones. Removing one from the middle would, so treat `azs` as append-only. |
| `cidrsubnet(var.cidr_block, 4, n)` | Address math | Adds 4 bits to the prefix (`/16` to `/20`) and picks block `n`. Same result as Python's `ipaddress.subnets(new_prefix=20)`. |
| `tier_offset.private + count.index` | Tier-major ordering | Private AZ 0 is block 3 for three AZs: `10.0.48.0/20`, exactly what `app/network.py` returns. |
| `enable_dns_hostnames = true` | DNS | Required for private DNS on interface endpoints and for EKS. |
| `map_public_ip_on_launch = false` (public subnets) | Cost and exposure | Instances in public subnets do not get billable public IPs unless asked. |
| `depends_on = [aws_internet_gateway.this]` | Ordering | A NAT gateway needs the IGW attached before it can route; Terraform cannot infer that from references alone. |
| `validation` blocks in `variables.tf` | Fail fast | `cidr_block = "10.0.0.0/29"` fails at plan with a clear message instead of an API error at apply. |

The test suite runs entirely offline with a **mock provider**, so CI needs no AWS account:

```hcl
mock_provider "aws" {}

variables {
  name       = "test"
  region     = "us-east-1"
  cidr_block = "10.0.0.0/16"
  azs        = ["us-east-1a", "us-east-1b", "us-east-1c"]
}

run "one_subnet_per_tier_per_az" {
  command = plan

  assert {
    condition     = aws_subnet.private[0].cidr_block == "10.0.48.0/20"
    error_message = "Private subnets follow the three public /20s (same order as app/network.py)."
  }
}

run "rejects_a_vpc_smaller_than_slash_28" {
  command = plan
  variables {
    cidr_block = "10.0.0.0/29"
  }
  expect_failures = [var.cidr_block]
}
```

```bash
cd infra/terraform/vpc
terraform init -backend=false
terraform validate
terraform test          # Success! 6 passed, 0 failed.
```

Using the module from a root configuration:

```hcl
provider "aws" {
  region = "eu-west-1"
}

module "vpc" {
  source = "github.com/TheLearningHubOrg/learn-aws//infra/terraform/vpc"

  name                = "orders-prod"
  region              = "eu-west-1"
  cidr_block          = "10.40.0.0/16"
  azs                 = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
  flow_log_bucket_arn = "arn:aws:s3:::acme-flow-logs"
  tags                = { env = "prod", owner = "orders" }
}

output "private_subnets" {
  value = module.vpc.private_subnet_ids
}
```

| Module vs alternative | Strength | Weakness |
| --- | --- | --- |
| This module | Small, readable, tested, mirrors the guide | Only what the guide needs (no IPv6, no TGW attachments) |
| Community `terraform-aws-modules/vpc/aws` | Every option, widely used | Large surface; read the inputs before trusting defaults |
| CloudFormation / CDK `ec2.Vpc` | Native to AWS, CDK picks CIDRs for you | Different state model; CDK's generated layout changes between major versions |

### 2.9 Flow Logs, Reachability Analyzer & Troubleshooting

When "it can't connect", walk the path in order: DNS, route table, NACL (both directions), security group (destination inbound), the listener on the target, and the return path.

```mermaid
flowchart TD
    Q["Connection fails"] --> DNS{"Name resolves to the expected IP?"}
    DNS -->|no| FixDNS["Private hosted zone association, Resolver rules, enable_dns_support"]
    DNS -->|yes| Route{"Route table has a path to the destination?"}
    Route -->|no| FixRoute["Add route: NAT, TGW, peering, endpoint"]
    Route -->|yes| NACL{"NACL allows request and reply ports?"}
    NACL -->|no| FixNACL["Add ephemeral port rules"]
    NACL -->|yes| SG{"Destination SG allows source SG or CIDR?"}
    SG -->|no| FixSG["Reference the source security group"]
    SG -->|yes| Listen["Is the process listening on 0.0.0.0, not 127.0.0.1?"]
```

**VPC Flow Logs** record accepted and rejected flows per ENI. `REJECT` with nothing on the return path usually means a security group; `ACCEPT` inbound with `REJECT` outbound points at a stateless NACL.

```bash
# Flow logs for the whole VPC to S3 (the module does this when flow_log_bucket_arn is set).
aws ec2 create-flow-logs --resource-type VPC --resource-ids "$VPC" \
  --traffic-type ALL --log-destination-type s3 \
  --log-destination arn:aws:s3:::acme-flow-logs

# Reachability Analyzer proves or disproves a path without sending a packet.
PATH_ID=$(aws ec2 create-network-insights-path \
  --source i-0aaa1111bbbb2222c --destination i-0ddd3333eeee4444f \
  --protocol tcp --destination-port 5432 \
  --query NetworkInsightsPath.NetworkInsightsPathId --output text)
ANALYSIS=$(aws ec2 start-network-insights-analysis --network-insights-path-id "$PATH_ID" \
  --query NetworkInsightsAnalysis.NetworkInsightsAnalysisId --output text)
aws ec2 describe-network-insights-analyses --network-insights-analysis-ids "$ANALYSIS" \
  --query "NetworkInsightsAnalyses[].[Status,NetworkPathFound,Explanations[0].ExplanationCode]"
```

```text
# CloudWatch Logs Insights over flow logs: who is being rejected, and on which port
fields @timestamp, srcAddr, dstAddr, dstPort, action
| filter action = "REJECT"
| stats count(*) as rejects by srcAddr, dstPort
| sort rejects desc
| limit 20
```

### 2.10 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Overlapping CIDRs between VPCs or with on-premises | Peering request goes to `failed` with an overlapping-CIDR message; Transit Gateway routes to the overlapping range black-hole | Central IPAM plan; PrivateLink or private NAT when overlap is unavoidable. |
| Subnets too small | `InsufficientFreeAddressesInSubnet` when ECS/EKS scale out or Lambda creates ENIs | `/20` or larger for app tiers; EKS prefix delegation or a secondary CIDR for pods. |
| One NAT gateway for all AZs | An AZ outage takes out all egress; high cross-AZ transfer on the bill | One NAT gateway per AZ and per-AZ private route tables. |
| Private subnet with no NAT or endpoint | `docker pull` or SDK calls time out (`Connect timeout on endpoint URL`) | NAT gateway, or interface endpoints plus the S3 gateway endpoint. |
| Custom NACL without ephemeral ports | Outbound HTTPS from instances hangs, inbound works | Allow `1024-65535` inbound for replies and outbound for client replies. |
| Security group rules by IP for autoscaled tiers | New tasks unreachable until someone edits rules | Reference the source security group. |
| Default security group used by accident | Unrelated workloads can reach each other | Strip the default group's rules (the module does). |
| S3 traffic through NAT | NAT processing charge dominates the bill | S3 and DynamoDB gateway endpoints, free. |
| Interface endpoint without private DNS or with `enable_dns_support = false` | SDK still resolves the public endpoint and goes through NAT | Enable private DNS on the endpoint and DNS support on the VPC. |
| Docker bridge collides with the VPC range | Hosts running Docker cannot reach `172.17.x.x` resources | Do not use `172.17.0.0/16` in VPCs, or change Docker's `bip`. |

### 2.11 Best Practices

- **Plan addresses centrally with IPAM**: overlaps are cheap to avoid and expensive to fix.
- **Three AZs for production**: two AZs halve your capacity on an AZ failure; three lose a third.
- **Keep the main route table isolated and associate subnets explicitly**: mistakes then fail closed.
- **Gateway endpoints for S3 and DynamoDB in every VPC**: free, faster, and enable `aws:SourceVpce` policies.
- **Security groups reference security groups**: rules follow the workload, not the IP.
- **Flow logs on from day one**: you cannot investigate last week's incident with logs you turn on today.
- **No public IPs on instances**: put load balancers in public subnets and reach instances with Session Manager.
- **Codify the VPC and test it**: the module plus `terraform test` catches CIDR and count mistakes before any API call.

### 2.12 Hands-on Exercise

Add a fourth tier, `endpoints`, for interface endpoints, to both the Python planner and the Terraform module, and prove they still agree.

1. In `app/network.py`, add `"endpoints": "local VPC route only"` to `TIER_ROUTES`.
2. In `infra/terraform/vpc/main.tf`, add `endpoints = 3 * local.az_count` to `tier_offset` and an `aws_subnet.endpoints` resource that uses `cidrsubnet(var.cidr_block, var.subnet_newbits, local.tier_offset.endpoints + count.index)`, like the other tiers.
3. Add a pytest that calls `plan_subnets("10.0.0.0/16", AZS, tiers=("public", "private", "isolated", "endpoints"))` and checks that the first endpoints subnet is `10.0.144.0/20`.
4. Add a `run` block to `tests/vpc.tftest.hcl` asserting the same CIDR.

Expected output: `pytest -q` and `terraform test` both pass, and both report `10.0.144.0/20` for the first endpoints subnet. The existing `test_three_tier_plan_matches_the_terraform_module` and the `one_subnet_per_tier_per_az` run show the pattern.

[Back to top ⤴️](#-table-of-contents)

---

## 3. Stage 3: Compute: EC2, Containers & Lambda

AWS offers three main ways to run code: virtual machines (EC2), containers (ECS, EKS, with EC2 or Fargate underneath), and functions (Lambda). This stage explains how each one works, how it scales, what it costs, and how to choose. Prerequisites: Stages 1 and 2 (roles and private subnets are used throughout). At the end you can decode an instance type, build a launch template with IMDSv2, size an Auto Scaling group and a Lambda function with numbers, and pick the right compute option for a workload.

```mermaid
flowchart LR
    Code["Your code"] --> Choice{"Packaging"}
    Choice -->|"AMI or user data"| EC2["EC2 instances in an Auto Scaling group"]
    Choice -->|"container image"| Orchestrator{"Orchestrator"}
    Choice -->|"zip or image, event-driven"| Lambda["Lambda function"]
    Orchestrator --> ECS["ECS"]
    Orchestrator --> EKS["EKS"]
    ECS --> Capacity{"Capacity"}
    EKS --> Capacity
    Capacity --> Fargate["Fargate: AWS runs the hosts"]
    Capacity --> Nodes["EC2 capacity: you run the hosts"]
    EC2 --> LB["ALB or NLB"]
    ECS --> LB
    EKS --> LB
    Lambda --> APIGW["API Gateway or Function URL"]
```

### 3.1 EC2 Instance Types & Naming

An instance type name packs four facts: family, generation, attributes and size. Once you can read it, the hundreds of types become a short list.

```text
m7g.2xlarge
│││ └──────── size: nano … 48xlarge, or metal
││└────────── attributes: g = Graviton (arm64)
│└─────────── generation: 7
└──────────── family: m = general purpose
```

| Family | Optimised for | Typical workloads |
| --- | --- | --- |
| `t` | Burstable CPU credits | Dev boxes, low-traffic services (watch credit balance) |
| `m` | Balanced CPU:memory (1:4 GiB) | Most web and app servers |
| `c` | Compute (1:2 GiB) | Batch, encoding, high-traffic APIs |
| `r`, `x` | Memory (1:8 GiB and more) | Caches, in-memory databases, JVM-heavy services |
| `i`, `d` | Local storage (NVMe or HDD) | Databases with local disks, Kafka, Elasticsearch |
| `p`, `g`, `inf`, `trn` | Accelerators | ML training (p, trn), inference (g, inf), graphics (g) |

| Attribute letter | Meaning |
| --- | --- |
| `g` | AWS Graviton (arm64) |
| `a` / `i` | AMD / Intel x86_64 |
| `d` | Local NVMe instance store |
| `n` | Higher network bandwidth |
| `e` | Extra memory or storage |
| `z` | High single-core frequency |
| `-flex` | Flex variants: cheaper, sustain full CPU most of the time rather than all of it |

The starter decodes names with one regular expression in `app/compute.py`:

```python
_TYPE = re.compile(
    r"^(?P<family>[a-z]+?)(?P<gen>\d+)(?P<attrs>[a-z]*)(?P<flex>-flex)?\.(?P<size>[a-z0-9]+)$"
)


def parse_instance_type(name: str) -> InstanceType:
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
```

| Line / API | Role | What happens at runtime |
| --- | --- | --- |
| `(?P<family>[a-z]+?)` | Lazy family match | Takes as few letters as possible, so `inf2` splits into `inf` + `2` and `c7gn` into `c` + `7` + `gn`. |
| `(?P<attrs>[a-z]*)` | Attribute letters | Each letter is looked up separately: `gn` becomes Graviton plus extra networking. |
| `(?P<flex>-flex)?` | Flex suffix | `m7i-flex.large` parses with `flex=True`. |
| `"arm64" if "g" in attrs` | Architecture | Decides which AMI and container image architecture you need; an x86 image on Graviton fails with `exec format error`. |

```bash
curl -s localhost:8000/compute/instance-types/c7gn.16xlarge
# {"family":"c","generation":7,"attributes":["AWS Graviton (arm64) processor","enhanced networking bandwidth"],...}

# The authoritative data comes from EC2 itself:
aws ec2 describe-instance-types --instance-types m7g.large m7i.large \
  --query "InstanceTypes[].[InstanceType,VCpuInfo.DefaultVCpus,MemoryInfo.SizeInMiB,ProcessorInfo.SupportedArchitectures[0],NetworkInfo.NetworkPerformance]" \
  --output table

# Which types satisfy "4 vCPU, 16 GiB, arm64" in this Region?
aws ec2 get-instance-types-from-instance-requirements \
  --architecture-types arm64 --virtualization-types hvm \
  --instance-requirements 'VCpuCount={Min=4,Max=4},MemoryMiB={Min=16384,Max=16384}' \
  --query "InstanceTypes[].InstanceType"
```

**Graviton** instances usually give better price-performance than comparable x86 instances for workloads that build for arm64 (most interpreted languages, the JVM, Go, Rust, and multi-arch container images). Check native dependencies and build multi-architecture images with `docker buildx build --platform linux/amd64,linux/arm64`.

### 3.2 Purchasing Models: On-Demand, Savings Plans, Reserved & Spot

```mermaid
flowchart TD
    Load["Workload capacity profile"] --> Base{"Steady 24x7 baseline?"}
    Base -->|yes| SP["Compute Savings Plan: 1 or 3 year commitment in USD per hour"]
    Base -->|no| Interrupt{"Can it tolerate a 2-minute interruption?"}
    Interrupt -->|yes| Spot["Spot: spare capacity, deepest discount"]
    Interrupt -->|no| OD["On-Demand: per-second billing, no commitment"]
    SP --> Mix["Typical production mix: Savings Plan baseline + On-Demand peak + Spot for stateless burst"]
    Spot --> Mix
    OD --> Mix
```

| Model | Commitment | Discount vs On-Demand | Applies to | Watch out for |
| --- | --- | --- | --- | --- |
| On-Demand | None | 0% | Everything | Highest unit price |
| Compute Savings Plan | USD/hour for 1 or 3 years | Up to about 66% | EC2 any family/Region, Fargate, Lambda | Commit to the floor of your usage, not the average |
| EC2 Instance Savings Plan | USD/hour, one family in one Region | Up to about 72% | EC2 only | Locks the family (m7g stays m7g) |
| Reserved Instances | 1 or 3 years, specific attributes | Similar to Savings Plans | EC2, RDS, ElastiCache, OpenSearch, Redshift | Savings Plans replaced them for EC2; still the model for databases |
| Spot | None | Up to about 90% | EC2, ECS/EKS capacity, Fargate Spot | AWS can reclaim with a 2-minute notice |
| Capacity Reservations / Capacity Blocks | Time-bound reservation | None (or ML-specific pricing) | Guaranteed capacity in one AZ | You pay whether you use it or not |

**Spot done right** means diversifying: let the Auto Scaling group pick from many instance types and AZs with the `price-capacity-optimized` allocation strategy, and handle the interruption notice (EventBridge event or `http://169.254.169.254/latest/meta-data/spot/instance-action`) by draining work. ECS and EKS (Karpenter, managed node groups) handle the draining for you.

### 3.3 Launch Templates, AMIs, User Data & IMDSv2

A **launch template** is the versioned recipe for an instance: AMI, type, network, security groups, IAM instance profile, storage, metadata options and user data. Auto Scaling groups, Spot Fleet and EKS node groups all launch from one. (Launch configurations, the older format, cannot be created in new accounts.)

```hcl
data "aws_ssm_parameter" "al2023_arm64" {
  # AWS publishes the latest Amazon Linux 2023 AMI ID in Parameter Store.
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64"
}

resource "aws_launch_template" "app" {
  name_prefix   = "orders-app-"
  image_id      = data.aws_ssm_parameter.al2023_arm64.value
  instance_type = "m7g.large"

  iam_instance_profile {
    name = aws_iam_instance_profile.app.name   # role assumed via IMDS, no keys on disk
  }

  vpc_security_group_ids = [aws_security_group.app.id]

  metadata_options {
    http_tokens                 = "required"   # IMDSv2 only
    http_put_response_hop_limit = 1            # 2 if containers on the host need IMDS
    http_endpoint               = "enabled"
  }

  block_device_mappings {
    device_name = "/dev/xvda"
    ebs {
      volume_type = "gp3"
      volume_size = 20
      encrypted   = true
    }
  }

  user_data = base64encode(<<-EOT
    #!/bin/bash
    set -euo pipefail
    dnf install -y docker
    systemctl enable --now docker
    docker run -d --restart always -p 8000:8000 \
      111122223333.dkr.ecr.eu-west-1.amazonaws.com/learn-aws:1.1.0
  EOT
  )

  tag_specifications {
    resource_type = "instance"
    tags          = { Name = "orders-app" }
  }
}
```

| Setting | Why |
| --- | --- |
| AMI from the SSM public parameter | Always the current patched AMI; no hard-coded IDs that differ per Region. |
| `iam_instance_profile` | The instance gets role credentials from IMDS, rotated automatically. |
| `http_tokens = "required"` | IMDSv2 only. An SSRF bug in the app can no longer read credentials with a simple GET, because IMDSv2 needs a PUT with a custom header first. |
| `http_put_response_hop_limit = 1` | The token response cannot leave the instance; containers in bridge mode need 2. |
| `gp3` with `encrypted = true` | gp3 decouples IOPS from size and costs less than gp2; encryption at rest with the account's default KMS key. |
| `user_data` | Runs once on first boot as root via cloud-init. For anything big, bake it into the AMI (EC2 Image Builder) so instances start fast and identical. |

```bash
# On the instance: IMDSv2 token, then role credentials. The SDKs do this automatically.
TOKEN=$(curl -sX PUT http://169.254.169.254/latest/api/token -H "X-aws-ec2-metadata-token-ttl-seconds: 60")
ROLE=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/iam/security-credentials/)
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" "http://169.254.169.254/latest/meta-data/iam/security-credentials/$ROLE" | head -c 120
# Connect without SSH keys or open ports (needs the SSM agent and the AmazonSSMManagedInstanceCore policy):
aws ssm start-session --target i-0123456789abcdef0
```

### 3.4 Auto Scaling Groups & Target Tracking

An **Auto Scaling group (ASG)** keeps a number of instances running across AZs, replaces unhealthy ones, and changes the count according to scaling policies.

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> PendingWait: launch lifecycle hook
    PendingWait --> InService: hook completed or timed out
    Pending --> InService: no hook
    InService --> Terminating: scale in, unhealthy, or rebalance
    InService --> Standby: manual, for debugging
    Standby --> InService
    Terminating --> TerminatingWait: terminate lifecycle hook
    TerminatingWait --> Terminated: drain finished
    Terminating --> Terminated: no hook
    Terminated --> [*]
```

**Target tracking** is the policy to start with: you name a metric and a target value (average CPU 50%, ALB requests per target 1,000) and the service adjusts capacity to hold it. The proportional core, as `app/compute.py` models it:

```python
def target_tracking_capacity(current, metric, target, *, minimum, maximum):
    if target <= 0:
        raise ValueError("target must be positive")
    if not 0 <= minimum <= maximum:
        raise ValueError("need 0 <= minimum <= maximum")
    if current == 0:
        return max(minimum, 1 if metric > 0 else 0)
    wanted = math.ceil(current * metric / target)
    return max(minimum, min(maximum, wanted))
```

Four instances at 80% CPU with a 50% target need `ceil(4 * 80 / 50) = 7`. The real service adds behaviour the model leaves out: it scales out quickly and in slowly, ignores new instances during their **warm-up** period, and needs the metric to stay past the threshold for a few data points.

| Policy | How it decides | Use for |
| --- | --- | --- |
| Target tracking | Keep a metric at a target | The default for web tiers |
| Step scaling | Add/remove N per alarm band | Non-linear responses, custom metrics |
| Scheduled | Set min/max/desired at times | Known daily or weekly peaks |
| Predictive | Forecast from 14 days of history, launch ahead | Recurring patterns with slow boot times |

```bash
aws autoscaling put-scaling-policy --auto-scaling-group-name orders-app \
  --policy-name cpu50 --policy-type TargetTrackingScaling \
  --target-tracking-configuration '{
    "PredefinedMetricSpecification": {"PredefinedMetricType": "ASGAverageCPUUtilization"},
    "TargetValue": 50.0
  }'
```

**Health checks and termination.** With `health_check_type = "ELB"`, an instance that fails the load balancer's health check is replaced, not just one that fails EC2 status checks. Set `health_check_grace_period` longer than boot plus app start, or new instances are killed before they are ready. On scale-in, the default termination policy first balances AZs, then (for mixed-instance groups) follows the allocation strategy, then prefers instances from the oldest launch template or configuration. Use **lifecycle hooks** to drain connections or flush logs before termination, **scale-in protection** for instances doing long jobs, and **instance refresh** to roll out a new launch template version gradually.

### 3.5 Load Balancers: ALB, NLB & GWLB

| | Application Load Balancer | Network Load Balancer | Gateway Load Balancer |
| --- | --- | --- | --- |
| OSI layer | 7 (HTTP/1.1, HTTP/2, gRPC, WebSocket) | 4 (TCP, UDP, TLS) | 3 (IP packets via GENEVE) |
| Routing | Host, path, header, query, method, source IP | Port and protocol | Flows to appliance fleet |
| Targets | Instances, IPs, Lambda functions | Instances, IPs, an ALB | Appliance instances or IPs |
| Static IPs | No (use Global Accelerator or put an NLB in front) | One per AZ, optionally your Elastic IPs | n/a |
| TLS | Terminates; SNI for many certificates | Terminates or passes through | n/a |
| Security groups | Yes | Yes (optional) | No |
| Extras | AWS WAF, OIDC/Cognito authentication, sticky sessions, weighted target groups | Preserves client IP, PrivateLink endpoint services, very high connection rates | Third-party firewalls, IDS/IPS inspection |

```mermaid
sequenceDiagram
    participant C as Client
    participant ALB as ALB listener 443
    participant TG as Target group "api" (HTTP 8000)
    participant T as Task 10.0.48.12
    C->>ALB: GET /orders/42 (TLS)
    ALB->>ALB: Rule: path /orders/* forwards to "api"
    ALB->>TG: Pick healthy target (round robin or least outstanding requests)
    TG->>T: GET /orders/42 with X-Forwarded-For and X-Amzn-Trace-Id
    T-->>ALB: 200 OK
    ALB-->>C: 200 OK
    Note over ALB,T: Health checks hit /health every 15-30 s, unhealthy targets leave rotation
```

Point the target group health check at a cheap endpoint such as the starter's `/health`, and keep it independent of downstream dependencies. If the health check calls the database and the database blips, the ALB marks every target unhealthy at once. (When all targets are unhealthy an ALB "fails open" and sends traffic to all of them, which hides the problem rather than fixing it.)

### 3.6 Containers: ECS, EKS & Fargate

| | Amazon ECS | Amazon EKS |
| --- | --- | --- |
| Control plane | AWS-native, no charge | Kubernetes, hourly charge per cluster |
| Unit of deployment | Task (from a task definition) in a service | Pod (from a Deployment) |
| Workload identity | Task role (`taskRoleArn`) | EKS Pod Identity or IRSA |
| Capacity | Fargate, EC2 capacity providers, ECS Managed Instances | Fargate, managed node groups, Karpenter, EKS Auto Mode |
| Ecosystem | AWS integrations, small surface | Helm, operators, service meshes, portable manifests |
| Choose when | You want the least to operate on AWS | You need Kubernetes APIs, portability or its ecosystem |

**Fargate** runs each task or pod in its own micro-VM: you pick vCPU and memory and never see a host. It costs more per vCPU-hour than well-packed EC2 capacity but removes patching, AMI management and bin-packing work.

An ECS task definition for the starter, with the two roles that people often mix up:

```json
{
  "family": "learn-aws",
  "requiresCompatibilities": ["FARGATE"],
  "networkMode": "awsvpc",
  "cpu": "256",
  "memory": "512",
  "runtimePlatform": { "cpuArchitecture": "ARM64", "operatingSystemFamily": "LINUX" },
  "executionRoleArn": "arn:aws:iam::111122223333:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::111122223333:role/learn-aws-task",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "111122223333.dkr.ecr.eu-west-1.amazonaws.com/learn-aws:1.1.0",
      "portMappings": [{ "containerPort": 8000, "protocol": "tcp" }],
      "environment": [{ "name": "PORT", "value": "8000" }],
      "healthCheck": {
        "command": ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')\""],
        "interval": 30, "timeout": 5, "retries": 3, "startPeriod": 10
      },
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/learn-aws",
          "awslogs-region": "eu-west-1",
          "awslogs-stream-prefix": "api"
        }
      }
    }
  ]
}
```

| Field | Role |
| --- | --- |
| `networkMode: awsvpc` | Each task gets its own ENI and private IP in a private subnet, and its own security group. Required on Fargate. |
| `executionRoleArn` | Used by the **ECS agent** to pull the image from ECR and write logs. Your code never sees it. |
| `taskRoleArn` | Used by **your code**: the SDK finds it through the container credentials endpoint (1.4). This is where S3 or DynamoDB permissions go. |
| `runtimePlatform.cpuArchitecture: ARM64` | Runs on Graviton Fargate; the image must be built for arm64 (the CI image here is multi-arch capable). |
| `healthCheck` | Container-level health; ECS replaces the task if it fails. The ALB health check is separate. |

```bash
aws ecs register-task-definition --cli-input-json file://taskdef.json
aws ecs create-service --cluster orders --service-name learn-aws \
  --task-definition learn-aws --desired-count 2 --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-0priv1,subnet-0priv2],securityGroups=[sg-0app],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:eu-west-1:111122223333:targetgroup/api/0123456789abcdef,containerName=api,containerPort=8000" \
  --deployment-configuration "deploymentCircuitBreaker={enable=true,rollback=true}"
```

The **deployment circuit breaker** watches a rolling deployment and rolls back automatically when new tasks keep failing to reach steady state, instead of leaving the service half-deployed.

### 3.7 Lambda Execution Lifecycle & Cold Starts

Lambda runs each function in **execution environments**: Firecracker micro-VMs that AWS creates on demand, reuses for later invocations, and eventually reclaims. One environment processes one request at a time.

```mermaid
sequenceDiagram
    participant Src as Event source
    participant L as Lambda service
    participant Env as Execution environment
    Src->>L: Invoke
    alt no idle environment (cold start)
        L->>Env: Create micro-VM, download code or image
        Env->>Env: INIT: start runtime, run module-level code (up to 10 s)
    end
    L->>Env: INVOKE handler(event, context)
    Env-->>L: Response
    L-->>Src: Response
    Note over Env: Environment stays warm for reuse, later invocations skip INIT
    L->>Env: SHUTDOWN (after idle time, or on update)
```

**Cold start** = environment creation + INIT. It typically adds tens to hundreds of milliseconds for small Python and Node.js functions and can reach seconds for large Java or .NET packages. What moves it:

| Lever | Effect | Notes |
| --- | --- | --- |
| Move setup to module scope | Clients, connection pools and config are created once per environment, not per request | The most important habit; see the handler in 3.9 |
| Smaller package | Faster download and import | Import only the SDK clients you use; JS v3 is modular for this reason |
| Memory size | CPU scales with memory (up to 6 vCPUs at 10,240 MB) | More memory often makes a function both faster and cheaper |
| arm64 (Graviton) | Lower price per GB-second | Build native dependencies for arm64 |
| **SnapStart** (Java, Python, .NET) | INIT runs once at publish time; new environments restore from a snapshot | Re-seed randomness and re-open connections in restore hooks; charges apply for Python and .NET |
| **Provisioned concurrency** | Keeps N environments initialised | Removes cold starts for that many concurrent requests; you pay per hour for them |
| VPC attachment | Uses shared Hyperplane ENIs created when the function is configured | No longer adds per-invoke ENI latency, but needs enough subnet IPs and a NAT or endpoints for AWS APIs |

```bash
# Measure cold starts: REPORT lines carry "Init Duration" only on cold starts.
aws logs start-query --log-group-name /aws/lambda/orders-api \
  --start-time $(( $(date +%s) - 3600 )) --end-time "$(date +%s)" \
  --query-string 'filter @type = "REPORT"
    | stats count(*) as invocations, count(@initDuration) as coldStarts,
            avg(@initDuration) as avgInitMs, pct(@duration, 99) as p99Ms'
```

### 3.8 Lambda Concurrency, Scaling & Pricing

**Concurrency** is the number of environments busy at the same moment. Little's law gives it directly:

```text
concurrency = requests per second x average duration in seconds
500 req/s x 0.200 s = 100 concurrent environments
```

```python
def lambda_concurrency(requests_per_second: float, avg_duration_ms: float) -> int:
    if requests_per_second < 0 or avg_duration_ms < 0:
        raise ValueError("inputs must be non-negative")
    return math.ceil(requests_per_second * avg_duration_ms / 1000)


def lambda_gb_seconds(invocations: int, avg_duration_ms: float, memory_mb: int) -> float:
    if not 128 <= memory_mb <= 10240:
        raise ValueError("Lambda memory is 128-10240 MB")
    billed_ms = math.ceil(avg_duration_ms)
    return invocations * (billed_ms / 1000) * (memory_mb / 1024)
```

```bash
curl -s "localhost:8000/compute/lambda-concurrency?rps=250&duration_ms=400"   # {"concurrency":100}
```

| Control | What it does | Use it to |
| --- | --- | --- |
| Account concurrency quota | Regional pool shared by all functions (1,000 by default; can be raised) | Plan capacity; request increases before launches |
| **Reserved concurrency** | Carves out N for one function and caps it at N | Protect a critical function, or protect a fragile downstream database from a function that can scale too far |
| **Provisioned concurrency** | Keeps N environments initialised | Remove cold starts on latency-sensitive paths |
| Scaling rate | Each function can add up to 1,000 concurrent environments every 10 seconds | Explains throttles on sudden spikes |
| Maximum concurrency on SQS event source | Caps pollers for one queue mapping | Limit consumers without reserved concurrency side effects |

When a function hits its limit, synchronous callers get `TooManyRequestsException` (HTTP 429). Asynchronous events are kept and retried by Lambda (two retries by default, for up to six hours) and then go to an on-failure destination or DLQ if you configured one. SQS event sources back off and leave messages in the queue.

**Pricing** has two parts: a per-request charge and a per-GB-second compute charge billed per millisecond. 1 million invocations at 120 ms with 512 MB is `1,000,000 x 0.120 x 0.5 = 60,000 GB-seconds` (`lambda_gb_seconds(1_000_000, 120, 512)` in the starter). Multiply by the current Regional price per GB-second (lower on arm64) and add the request charge. Provisioned concurrency adds an hourly charge for the environments you keep warm.

### 3.9 A Production Lambda Handler

Python is the primary language here. The handler reads a user profile from DynamoDB behind API Gateway or a function URL:

```python
"""orders_api/handler.py: GET /users/{userId} backed by DynamoDB."""

import json
import logging
import os

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(os.environ.get("LOG_LEVEL", "INFO"))

# Module scope runs once per execution environment (during INIT), not per request.
_table = boto3.resource(
    "dynamodb",
    config=Config(retries={"mode": "standard", "max_attempts": 3}, connect_timeout=2, read_timeout=2),
).Table(os.environ["USERS_TABLE_NAME"])


def _response(status: int, body: dict, cache_seconds: int = 0) -> dict:
    headers = {"Content-Type": "application/json"}
    if cache_seconds:
        headers["Cache-Control"] = f"max-age={cache_seconds}"
    return {"statusCode": status, "headers": headers, "body": json.dumps(body, default=str)}


def handler(event, context):
    user_id = (event.get("pathParameters") or {}).get("userId")
    if not user_id:
        return _response(400, {"error": "missing userId path parameter"})
    try:
        item = _table.get_item(Key={"PK": f"USER#{user_id}", "SK": "PROFILE"}).get("Item")
    except ClientError:
        logger.exception("DynamoDB lookup failed", extra={"request_id": context.aws_request_id})
        return _response(500, {"error": "internal error"})
    if item is None:
        return _response(404, {"error": "user profile not found"})
    return _response(200, item, cache_seconds=60)
```

| Line / API | Purpose | Production benefit |
| --- | --- | --- |
| `boto3.resource(...)` at module scope | Created during INIT | HTTP connections and TLS sessions are reused across warm invocations. |
| `Config(retries={"mode": "standard"}, ...)` | Bounded retries and timeouts | A slow dependency fails fast instead of running to the function timeout and burning concurrency. |
| `os.environ["USERS_TABLE_NAME"]` | Fail at INIT if misconfigured | A missing variable fails the deployment's first invocation loudly, not a random request later. |
| `PK`/`SK` key | Single-table design (Stage 4) | One `GetItem`, single-digit millisecond latency. |
| `default=str` in `json.dumps` | DynamoDB numbers arrive as `Decimal` | Avoids `TypeError: Object of type Decimal is not JSON serializable`. |
| `Cache-Control: max-age=60` | Edge caching | CloudFront can serve repeats without invoking the function. |
| `context.aws_request_id` in logs | Correlation | Matches the `RequestId` in the REPORT line and X-Ray traces. |

The same handler in TypeScript (Node.js, SDK v3), kept from the original guide because Node.js is the other dominant Lambda runtime:

```typescript
import type { APIGatewayProxyEvent, APIGatewayProxyResult } from "aws-lambda";
import { DynamoDBClient } from "@aws-sdk/client-dynamodb";
import { DynamoDBDocumentClient, GetCommand } from "@aws-sdk/lib-dynamodb";

// Initialise outside the handler so warm invocations reuse the client.
const ddb = DynamoDBDocumentClient.from(new DynamoDBClient({}));

const json = (statusCode: number, body: unknown, headers: Record<string, string> = {}): APIGatewayProxyResult => ({
  statusCode,
  headers: { "Content-Type": "application/json", ...headers },
  body: JSON.stringify(body),
});

export const handler = async (event: APIGatewayProxyEvent): Promise<APIGatewayProxyResult> => {
  const userId = event.pathParameters?.userId;
  if (!userId) return json(400, { error: "missing userId path parameter" });
  try {
    const { Item } = await ddb.send(
      new GetCommand({ TableName: process.env.USERS_TABLE_NAME, Key: { PK: `USER#${userId}`, SK: "PROFILE" } }),
    );
    return Item ? json(200, Item, { "Cache-Control": "max-age=60" }) : json(404, { error: "user profile not found" });
  } catch (err) {
    console.error("DynamoDB lookup failed", err);
    return json(500, { error: "internal error" });
  }
};
```

Deploy the Python version with Terraform, using arm64 and an alias for safe rollouts:

```hcl
data "archive_file" "orders_api" {
  type        = "zip"
  source_dir  = "${path.module}/orders_api"
  output_path = "${path.module}/build/orders_api.zip"
}

resource "aws_lambda_function" "orders_api" {
  function_name    = "orders-api"
  role             = aws_iam_role.orders_api.arn
  runtime          = "python3.13"
  architectures    = ["arm64"]
  handler          = "handler.handler"
  filename         = data.archive_file.orders_api.output_path
  source_code_hash = data.archive_file.orders_api.output_base64sha256
  memory_size      = 512
  timeout          = 10
  publish          = true

  environment {
    variables = { USERS_TABLE_NAME = aws_dynamodb_table.users.name }
  }
}

resource "aws_lambda_alias" "live" {
  name             = "live"
  function_name    = aws_lambda_function.orders_api.function_name
  function_version = aws_lambda_function.orders_api.version
}
```

### 3.10 API Gateway: REST vs HTTP vs WebSocket APIs

| Feature | HTTP API | REST API | WebSocket API | Lambda function URL |
| --- | --- | --- | --- | --- |
| Price | Lowest per request | Higher per request | Per message and connection minute | No extra charge |
| Latency overhead | Lower | Higher | n/a | Lowest |
| Auth | JWT authorizers (OIDC/Cognito), IAM, Lambda authorizers | IAM, Cognito, Lambda authorizers, API keys | IAM, Lambda authorizers | IAM or none |
| Usage plans and API keys | No | Yes | No | No |
| Request validation, transformations | Parameter mapping only | Models, mapping templates | Route selection | None |
| AWS WAF | No (put CloudFront in front) | Yes | No | No (put CloudFront in front) |
| Private (VPC-only) endpoints | No | Yes | No | No |
| Choose when | Most new JSON APIs | You need API keys/usage plans, WAF on the API, private APIs, or request validation | Bidirectional real-time messaging | One function, simple auth, no API features |

```bash
# Quick HTTP API in front of the alias (proxy integration, payload format 2.0).
aws apigatewayv2 create-api --name orders --protocol-type HTTP \
  --target arn:aws:lambda:eu-west-1:111122223333:function:orders-api:live
```

### 3.11 Choosing Compute

```mermaid
flowchart TD
    W["New workload"] --> Event{"Event-driven, short (under 15 min), spiky or idle often?"}
    Event -->|yes| Lam["Lambda"]
    Event -->|no| Cont{"Packaged as a container?"}
    Cont -->|yes| K8s{"Need Kubernetes APIs or its ecosystem?"}
    K8s -->|yes| EKS["EKS: Auto Mode or Karpenter, Fargate for small pods"]
    K8s -->|no| ECS["ECS on Fargate, EC2 capacity at scale"]
    Cont -->|no| Special{"GPU, licensed OS, kernel access, or very steady load?"}
    Special -->|yes| EC2["EC2 in an ASG, Savings Plans"]
    Special -->|no| Containerise["Containerise it, then ECS"]
```

| Criterion | Lambda | ECS/EKS on Fargate | ECS/EKS on EC2 | EC2 in an ASG |
| --- | --- | --- | --- | --- |
| Max run time | 15 minutes | Unlimited | Unlimited | Unlimited |
| Scale to zero | Yes | ECS service: 0 tasks possible, slow start | Cluster still has nodes | No (min can be 0, but slow) |
| Startup | Milliseconds warm, sub-second to seconds cold | Tens of seconds | Seconds if capacity exists | Minutes |
| Unit price at steady high load | Highest | Medium | Lowest with good packing | Lowest with Savings Plans |
| Ops burden | Lowest | Low | Medium (AMIs, nodes) | Highest |
| Persistent connections, WebSocket servers | Poor fit | Good | Good | Good |

### 3.12 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| x86 image on Graviton (or the reverse) | Container exits with `exec format error` | Build multi-arch images with `docker buildx --platform linux/amd64,linux/arm64`; match `runtimePlatform`. |
| IMDSv1-only code on new instance types | SDK credential errors, `401 Unauthorized` from `169.254.169.254` | Upgrade SDKs (all current ones use IMDSv2); fix scripts to fetch a token first. |
| Hop limit 1 with containers in bridge mode | Containers on EC2 cannot get credentials from IMDS, host can | Set `http_put_response_hop_limit = 2`, or better, use ECS task roles. |
| Health check grace period shorter than boot time | ASG terminates instances in a loop: "an instance was taken out of service in response to an ELB system health check failure" | Raise the grace period; bake AMIs to shorten boot. |
| Health check endpoint calls the database | All targets go unhealthy together during a DB blip | Make `/health` a liveness check; expose dependency checks separately. |
| Confusing ECS execution role and task role | App gets `AccessDenied` on S3 although "the role has S3 access" | S3/DynamoDB permissions go on the task role; ECR and logs on the execution role. |
| Creating SDK clients inside the Lambda handler | High p99 latency, connection churn, `Too many connections` on RDS | Create clients at module scope; use RDS Proxy for relational databases. |
| No reserved concurrency in front of a relational database | Traffic spike opens thousands of connections; database falls over | Reserved concurrency or SQS maximum concurrency as a cap; RDS Proxy. |
| Function timeout larger than the SQS visibility timeout | Messages processed twice | Visibility timeout at least six times the function timeout. |
| Spot without diversification | Frequent interruptions, `InsufficientInstanceCapacity` | Many instance types and AZs, `price-capacity-optimized`, handle the 2-minute notice. |

### 3.13 Best Practices

- **Default to Graviton for new workloads**: better price-performance for most code, and the build change is usually one flag.
- **IMDSv2 only, everywhere**: set the account default and the launch template option.
- **No SSH**: use Session Manager; it needs no open port, no key pair, and every session is logged.
- **Bake, don't bootstrap**: put dependencies in the AMI or image; keep user data to configuration.
- **Target tracking first**: it is simpler and more stable than step scaling for almost every web tier.
- **Size Lambda with numbers**: concurrency from Little's law, memory from a power-tuning run, cost from GB-seconds.
- **Separate liveness from readiness**: load balancer health checks must not depend on downstream services.
- **Commit to the floor**: buy Savings Plans for the usage you see at 3 a.m. on a Sunday, not for the average.

### 3.14 Hands-on Exercise

Add a "minimum instances for a target" helper and endpoint to the starter.

1. In `app/compute.py`, add `instances_for_rps(rps, rps_per_instance, headroom=0.3, azs=3)`. It returns the instance count that serves `rps` with `headroom` spare capacity, rounded up to a multiple of `azs` so every AZ gets the same number of instances.
2. Expose it as `GET /compute/instances-for-rps` in `app/main.py`.
3. Add tests to `tests/test_compute.py` and `tests/test_api.py`.

Expected output: `instances_for_rps(2400, 200)` returns `18` (2400 / 200 = 12, times 1.3 = 15.6, rounded up to 16, then up to a multiple of 3 = 18). `instances_for_rps(0, 200)` returns `0`. `pytest -q` passes. `target_tracking_capacity` and its tests show the validation and rounding style to follow.

[Back to top ⤴️](#-table-of-contents)

---

## 4. Stage 4: Storage, Databases & Caching

This stage covers where data lives: object storage (S3), relational databases (Aurora), and key-value storage (DynamoDB). It builds on Stage 1 (bucket and key policies) and Stage 2 (isolated subnets, gateway endpoints). At the end you can choose a storage class, explain how Aurora survives an AZ loss, and model data for DynamoDB access patterns.

```mermaid
flowchart LR
    App["Application tier"] --> S3["S3: objects, data lake, backups"]
    App --> Aurora["Aurora: relational, transactions"]
    App --> DDB["DynamoDB: key-value at any scale"]
    App --> Cache["ElastiCache: microsecond reads"]
    Aurora --> Backup["AWS Backup, snapshots"]
    DDB --> Streams["DynamoDB Streams to Lambda"]
```

### 4.1 Amazon S3: Storage Classes & Lifecycle Management

S3 is designed for 99.999999999% (11 nines) durability by storing objects redundantly across at least three AZs (except the One Zone classes). Storage classes trade storage price against retrieval price and latency; lifecycle rules move objects between them automatically.

```mermaid
flowchart TD
    Upload["Object uploaded"] --> Std["S3 Standard: frequent access"]
    Std -->|"30 days"| IA["S3 Standard-IA: cheaper storage, per-GB retrieval fee, 30-day minimum"]
    IA -->|"90 days"| GIR["Glacier Instant Retrieval: millisecond access, 90-day minimum"]
    GIR -->|"180 days"| GFR["Glacier Flexible Retrieval: minutes to hours"]
    GFR -->|"365 days"| Deep["Glacier Deep Archive: lowest price, up to 12 h (48 h bulk)"]
    Upload -.->|"unknown pattern"| IT["Intelligent-Tiering: moves objects for you, small monitoring fee"]
```

```json
{
  "Rules": [
    {
      "ID": "reports-tiering",
      "Status": "Enabled",
      "Filter": { "Prefix": "reports/" },
      "Transitions": [
        { "Days": 30, "StorageClass": "STANDARD_IA" },
        { "Days": 180, "StorageClass": "GLACIER" },
        { "Days": 365, "StorageClass": "DEEP_ARCHIVE" }
      ],
      "NoncurrentVersionExpiration": { "NoncurrentDays": 90 },
      "AbortIncompleteMultipartUpload": { "DaysAfterInitiation": 7 }
    }
  ]
}
```

```bash
aws s3api put-bucket-lifecycle-configuration --bucket orders-prod \
  --lifecycle-configuration file://lifecycle.json
```

### 4.2 Amazon Aurora: Storage Architecture & High Availability

Standard RDS runs a database engine on EBS volumes and replicates to a standby instance. **Aurora** separates compute from a distributed, log-structured storage layer shared by the writer and up to 15 readers.

```mermaid
flowchart TD
    Writer["Aurora writer instance"] -->|"redo log records only"| Storage
    subgraph Storage["Shared storage volume: 6 copies across 3 AZs"]
        A1["AZ 1: copy 1"]
        A2["AZ 1: copy 2"]
        B1["AZ 2: copy 3"]
        B2["AZ 2: copy 4"]
        C1["AZ 3: copy 5"]
        C2["AZ 3: copy 6"]
    end
    Reader["Aurora replica"] -->|"reads the same volume"| Storage
```

- **Quorum I/O**: a write is durable when 4 of 6 copies acknowledge it; reads need 3 of 6. The volume keeps accepting writes after losing an entire AZ, and keeps serving reads after losing an AZ plus one more copy.
- **Replica lag** is usually well under 100 ms because replicas do not replay a separate copy of the data; they read the shared volume and apply log records to their caches.
- **Failover** promotes a replica, typically in about 30 seconds or less; clients reconnect through the cluster endpoint.

### 4.3 Amazon DynamoDB: Single-Table Design

DynamoDB is a managed key-value and document database with single-digit millisecond latency at any scale. You design the keys around access patterns, not around entities.

```text
Table: EnterpriseStore (partition key PK, sort key SK)
┌──────────────────────┬──────────────────────┬──────────────────────────────────────────┐
│ PK                   │ SK                   │ Attributes                               │
├──────────────────────┼──────────────────────┼──────────────────────────────────────────┤
│ USER#1042            │ PROFILE              │ Name: "Alex", Email: "alex@example.com"  │
│ USER#1042            │ ORDER#2026-09-07#001 │ Total: 149.50, Status: "SHIPPED"         │
│ USER#1042            │ ORDER#2026-09-07#002 │ Total: 89.00, Status: "PENDING"          │
│ PRODUCT#PROD_99      │ DETAILS              │ Title: "Mechanical Keyboard", Stock: 42  │
└──────────────────────┴──────────────────────┴──────────────────────────────────────────┘
```

Storing several entity types in one table under generic `PK`/`SK` keys lets one `Query` on `PK = USER#1042` return the profile and the orders together, sorted by `SK`.

### 4.4 DynamoDB Queries & Global Secondary Indexes

```python
import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb").Table("EnterpriseStore")


def customer_orders_in_2026(customer_id: str, limit: int = 25) -> list[dict]:
    resp = table.query(
        KeyConditionExpression=Key("PK").eq(f"USER#{customer_id}")
        & Key("SK").between("ORDER#2026-01-01", "ORDER#2026-12-31~"),
        ScanIndexForward=False,  # newest first
        Limit=limit,
    )
    return resp["Items"]
```

The original TypeScript version, for comparison:

```typescript
import { QueryCommand, type DynamoDBDocumentClient } from "@aws-sdk/lib-dynamodb";

export async function getCustomerOrdersIn2026(docClient: DynamoDBDocumentClient, customerId: string) {
  const { Items } = await docClient.send(
    new QueryCommand({
      TableName: "EnterpriseStore",
      KeyConditionExpression: "PK = :pk AND SK BETWEEN :start AND :end",
      ExpressionAttributeValues: { ":pk": `USER#${customerId}`, ":start": "ORDER#2026-01-01", ":end": "ORDER#2026-12-31~" },
      ScanIndexForward: false,
      Limit: 25,
    }),
  );
  return Items ?? [];
}
```

| Parameter | Function | Behaviour |
| --- | --- | --- |
| `KeyConditionExpression` | Partition and sort key filter | Reads one partition and a contiguous sort-key range; you pay only for items read. |
| `"ORDER#2026-12-31~"` upper bound | Include every order on 31 December | `~` sorts after `#` and digits, so `ORDER#2026-12-31#999` is inside the range. |
| `ScanIndexForward: false` | Reverse order | Items come back newest first without any sorting work. |
| `Limit` | Page size | Returns `LastEvaluatedKey` when more items match; pass it as `ExclusiveStartKey` for the next page. |

### 4.5 A Hardened S3 Bucket Policy

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceTLSRequestsOnly",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::enterprise-data-lake-prod", "arn:aws:s3:::enterprise-data-lake-prod/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    },
    {
      "Sid": "EnforceKMSEncryptionOnUpload",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::enterprise-data-lake-prod/*",
      "Condition": { "StringNotEquals": { "s3:x-amz-server-side-encryption": "aws:kms" } }
    }
  ]
}
```

| Statement | Mechanism | Guarantee |
| --- | --- | --- |
| `EnforceTLSRequestsOnly` | Deny when `aws:SecureTransport` is `false` | No plain-HTTP access to the bucket or its objects. |
| `EnforceKMSEncryptionOnUpload` | Deny uploads whose SSE header is not `aws:kms` | Every new object is encrypted with a KMS key. Since 2023 S3 encrypts all new objects with SSE-S3 by default; this statement raises the bar to SSE-KMS. With a bucket default of SSE-KMS and S3 Bucket Keys, clients that omit the header are rejected by this statement, so drop it if you rely on bucket defaults. |

### 4.6 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Lifecycle transitions for small objects | Bill goes up after moving to IA or Glacier | Objects under 128 KB are not worth transitioning; filter by size with `ObjectSizeGreaterThan`. |
| No `AbortIncompleteMultipartUpload` rule | Storage billed for parts you cannot see in listings | Add the rule to every bucket. |
| Hot DynamoDB partition key | `ProvisionedThroughputExceededException` or throttling on one key | Spread writes (write sharding), cache hot reads, choose higher-cardinality keys. |
| Scans in request paths | Latency and cost grow with table size | Model the access pattern with a key or GSI. |
| Connecting to Aurora writer instance endpoints directly | Failover breaks the app until redeploy | Use the cluster (writer) and reader endpoints. |

### 4.7 Best Practices

- **Block Public Access on at the account level**: it overrides any bucket policy or ACL that would make data public.
- **Object Ownership "bucket owner enforced"**: disables ACLs so policies are the only access mechanism.
- **Versioning plus lifecycle on noncurrent versions**: recover from overwrites without keeping every version forever.
- **Design DynamoDB tables from a list of access patterns**: write the queries first, then the keys.
- **Point-in-time recovery on for DynamoDB and Aurora**: restores to any second in the retention window.

### 4.8 Hands-on Exercise

Write a lifecycle configuration for a `logs/` prefix that moves objects larger than 128 KB to Standard-IA after 30 days, to Glacier Flexible Retrieval after 90 days, and deletes them after 400 days, and that aborts incomplete multipart uploads after 3 days. Apply it with `aws s3api put-bucket-lifecycle-configuration` to a sandbox bucket and confirm with `aws s3api get-bucket-lifecycle-configuration`. Expected output: the `get` call returns your rule with `"Status": "Enabled"`; the 4.1 example shows the structure.

[Back to top ⤴️](#-table-of-contents)

---

## 5. Stage 5: Messaging & Event-Driven Integration

This stage decouples services with queues, topics and events so that one slow or failing component does not take the others down. It builds on Stage 3 (Lambda consumers). At the end you can choose between SQS Standard and FIFO, fan out with SNS, and design dead-letter handling.

```mermaid
flowchart LR
    P["Producer"] --> Q["SQS queue"]
    Q --> C["Consumer fleet scaled on queue depth"]
    Q -.->|"after maxReceiveCount failures"| DLQ["Dead-letter queue"]
    DLQ --> Alarm["CloudWatch alarm"]
```

### 5.1 Amazon SQS: Standard vs FIFO Queues

| Dimension | SQS Standard | SQS FIFO (`.fifo`) |
| --- | --- | --- |
| Ordering | Best effort | Strict within a `MessageGroupId` |
| Delivery | At least once (duplicates possible) | Exactly-once processing within a 5-minute deduplication window (`MessageDeduplicationId` or content-based) |
| Throughput | Nearly unlimited | 300 API calls/s per action (3,000 messages/s with batches of 10); high-throughput mode raises this substantially |
| Use for | Work queues, buffering, fan-in | Ordered workflows per entity (per account, per order) |

### 5.2 Amazon SNS + SQS Fanout

One event, processed independently by several services, each with its own queue, retries and DLQ:

```mermaid
flowchart TD
    OrderSvc["Order service"] --> SNS["SNS topic: order-created"]
    SNS --> Q1["SQS: payments"]
    SNS --> Q2["SQS: inventory"]
    SNS --> Q3["SQS: email notifications"]
```

```bash
aws sns subscribe --topic-arn arn:aws:sns:eu-west-1:111122223333:order-created \
  --protocol sqs --notification-endpoint arn:aws:sqs:eu-west-1:111122223333:payments \
  --attributes '{"RawMessageDelivery":"true","FilterPolicy":"{\"region\":[\"eu\"]}"}'
```

Subscription **filter policies** let each queue receive only the events it cares about, and raw message delivery removes the SNS envelope so consumers see the original body.

### 5.3 Dead-Letter Queues & Redrive

```mermaid
flowchart LR
    API["Orders API"] -->|"SendMessage"| Main["SQS orders-queue"]
    Main -->|"poll"| Worker["Lambda worker"]
    Worker -->|"fails, message reappears after visibility timeout"| Main
    Main -.->|"received maxReceiveCount = 3 times"| DLQ["orders-dlq"]
    DLQ --> Alarm["Alarm on ApproximateNumberOfMessagesVisible > 0"]
    DLQ -.->|"after the bug is fixed"| Redrive["StartMessageMoveTask"]
    Redrive --> Main
```

| Setting | Value | Why |
| --- | :---: | --- |
| `maxReceiveCount` | `3` to `5` | A message that fails this many receives moves to the DLQ instead of blocking capacity. |
| Visibility timeout | At least 6x the Lambda timeout | Gives the function time to finish (including retries and batching) before the message becomes visible again. |
| DLQ retention | 14 days (the maximum) | Time to diagnose and redrive. Set it longer than the source queue's retention. |
| Redrive | `aws sqs start-message-move-task` | Moves messages back to the source queue (or another queue) once the consumer is fixed. |

```bash
aws sqs start-message-move-task \
  --source-arn arn:aws:sqs:eu-west-1:111122223333:orders-dlq \
  --max-number-of-messages-per-second 50
```

### 5.4 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Visibility timeout shorter than processing time | Duplicate processing, messages land in the DLQ though code works | Raise the visibility timeout; extend it with `ChangeMessageVisibility` for long jobs. |
| Non-idempotent consumers on Standard queues | Double charges, duplicate emails | Idempotency keys (a DynamoDB conditional put on the message ID). |
| Short polling | High empty-receive counts and request charges | `WaitTimeSeconds=20` (long polling). |
| One bad message fails a whole Lambda batch | The batch is retried until every message hits the DLQ | Enable `ReportBatchItemFailures` and return only the failed message IDs. |

### 5.5 Best Practices

- **Every queue gets a DLQ and an alarm on it**: a silent DLQ is lost data.
- **Make consumers idempotent**: at-least-once delivery is the contract for most AWS messaging.
- **Use partial batch responses with Lambda**: one poison message should not retry nine good ones.
- **Scale consumers on queue age, not only depth**: `ApproximateAgeOfOldestMessage` reflects user-visible delay.

### 5.6 Hands-on Exercise

Create a queue `jobs` with a DLQ `jobs-dlq` (`maxReceiveCount` 3) using `aws sqs create-queue` and `set-queue-attributes` with a `RedrivePolicy`. Send a message, receive it three times without deleting it (`--visibility-timeout 0`), then receive once more. Expected output: the fourth receive on `jobs` returns nothing and `aws sqs get-queue-attributes --queue-url <dlq> --attribute-names ApproximateNumberOfMessages` reports `1`.

[Back to top ⤴️](#-table-of-contents)

---

## 6. Stage 6: Security, Governance & Observability

This stage adds encryption, governance and visibility to everything built so far. It builds on Stage 1 (IAM) and Stage 4 (data stores). At the end you can explain envelope encryption, apply the Well-Architected pillars in a review, and query logs to find errors and cold starts.

```mermaid
flowchart LR
    API["Every API call"] --> CT["CloudTrail: who did what"]
    Workload["Workloads"] --> CW["CloudWatch: metrics, logs, alarms"]
    Workload --> XRay["X-Ray / OpenTelemetry: traces"]
    CT --> Lake["Log archive account"]
    CW --> Alarm["Alarms to on-call"]
    GD["GuardDuty, Security Hub, Config"] --> Findings["Findings to the security account"]
```

### 6.1 AWS KMS: Envelope Encryption Architecture

KMS keys never leave KMS's hardware security modules. To encrypt large data, KMS generates a **data key**, returns it in plaintext and encrypted, and you encrypt the data locally with the plaintext key, then discard it.

```mermaid
flowchart TD
    KMS["AWS KMS key (never leaves KMS)"] -->|"1. GenerateDataKey"| Plain["Plaintext data key, 256-bit"]
    KMS --> Enc["Encrypted data key"]
    Plain -->|"2. AES-256-GCM locally"| Data["Encrypted payload"]
    Plain -.->|"3. Discard from memory"| Gone["Discarded"]
    Enc --> Stored["Stored together: encrypted key + encrypted payload"]
```

KMS's `Encrypt` API accepts at most 4 KB of plaintext, and every call is a network round trip. With envelope encryption KMS only handles small keys, and the bulk data is encrypted locally at memory speed. Decryption calls `kms:Decrypt` on the stored encrypted key, which is where access control and CloudTrail auditing happen.

### 6.2 The AWS Well-Architected Framework: Six Pillars

1. **Operational excellence**: infrastructure as code, small reversible changes, runbooks, learning from incidents.
2. **Security**: least privilege, traceability, encryption in transit and at rest, automated detection.
3. **Reliability**: multi-AZ by default, automatic recovery, tested backups, quotas managed before they bite.
4. **Performance efficiency**: right-sized and current-generation resources, caching at the edge and in memory.
5. **Cost optimization**: pay for what you use, commit to the baseline, remove idle resources.
6. **Sustainability**: higher utilisation, efficient hardware such as Graviton, data lifecycle policies.

### 6.3 CloudWatch Logs Insights Query Library

Logs Insights has its own pipe-based query language.

#### Query 1: top API paths returning HTTP 5xx

```text
fields @timestamp, requestPath, status, errorMessage
| filter status >= 500
| stats count(*) as errorCount by requestPath
| sort errorCount desc
| limit 10
```

#### Query 2: Lambda cold starts and memory headroom

```text
filter @type = "REPORT"
| stats count(*) as invocations,
        count(@initDuration) as coldStarts,
        avg(@initDuration) as avgInitMs,
        max(@maxMemoryUsed / 1000 / 1000) as maxMemoryMB,
        max(@memorySize / 1000 / 1000) as allocatedMB
  by bin(1h)
```

#### Query 3: rejected traffic in VPC flow logs

```text
fields @timestamp, srcAddr, dstAddr, srcPort, dstPort, protocol
| filter action = "REJECT"
| stats count(*) as rejectCount by srcAddr, dstPort
| sort rejectCount desc
| limit 20
```

### 6.4 Envelope Encryption in Code

The Python version uses the `cryptography` package for AES-GCM:

```python
import os

import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms")


def encrypt(key_id: str, plaintext: bytes, context: dict[str, str]) -> dict[str, bytes]:
    dk = kms.generate_data_key(KeyId=key_id, KeySpec="AES_256", EncryptionContext=context)
    nonce = os.urandom(12)
    ciphertext = AESGCM(dk["Plaintext"]).encrypt(nonce, plaintext, None)
    del dk["Plaintext"]  # Python cannot zero bytes in place; drop the reference promptly
    return {"key": dk["CiphertextBlob"], "nonce": nonce, "ciphertext": ciphertext}


def decrypt(blob: dict[str, bytes], context: dict[str, str]) -> bytes:
    key = kms.decrypt(CiphertextBlob=blob["key"], EncryptionContext=context)["Plaintext"]
    return AESGCM(key).decrypt(blob["nonce"], blob["ciphertext"], None)
```

The original TypeScript version:

```typescript
import { KMSClient, GenerateDataKeyCommand } from "@aws-sdk/client-kms";
import crypto from "node:crypto";

const kms = new KMSClient({});

export async function encryptPayload(kmsKeyId: string, plaintext: Buffer) {
  const { Plaintext: dataKey, CiphertextBlob: encryptedKey } = await kms.send(
    new GenerateDataKeyCommand({ KeyId: kmsKeyId, KeySpec: "AES_256" }),
  );
  if (!dataKey || !encryptedKey) throw new Error("KMS did not return a data key");

  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv("aes-256-gcm", dataKey, iv);
  const encryptedData = Buffer.concat([iv, cipher.update(plaintext), cipher.final(), cipher.getAuthTag()]);
  dataKey.fill(0); // zero the plaintext key in place
  return { encryptedData, encryptedKey };
}
```

| Step | Where it runs | Effect |
| --- | --- | --- |
| `GenerateDataKey` | KMS | Returns a fresh 256-bit key in plaintext and encrypted under your KMS key. |
| `EncryptionContext` | KMS | Non-secret key-value pairs bound to the ciphertext; decryption must supply the same pairs, and they appear in CloudTrail. |
| AES-256-GCM | Your process | Authenticated encryption; tampering fails decryption. Never reuse a nonce with the same key. |
| Discarding the plaintext key | Your process | Limits exposure in memory dumps. For production, the AWS Encryption SDK does all of this, including key caching and message framing. |

### 6.5 Pitfalls

| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Key policy without the account root statement | Nobody, including admins, can manage the key: `MalformedPolicyDocumentException` or lockout | Keep the default statement that enables IAM policies for the account. |
| CloudTrail only in one Region | Activity in other Regions invisible | One organization trail, all Regions, delivered to the log archive account. |
| Logs kept forever by default | CloudWatch Logs storage cost grows without bound | Set retention on every log group. |
| Alarms on averages only | Tail latency problems never page | Alarm on p99 and on error rates. |

### 6.6 Best Practices

- **Encrypt with customer managed KMS keys where you need control over the key policy**: AWS managed keys cannot be shared cross-account or have their policies changed.
- **Organization-wide CloudTrail, GuardDuty and Security Hub, delegated to a security account**: detection should not depend on each team.
- **Structured JSON logs with a request ID**: Logs Insights queries become one-liners.
- **Alarm on symptoms users feel**: errors, latency, queue age, not CPU alone.

### 6.7 Hands-on Exercise

Run the three Logs Insights queries from 6.3 against a log group in a sandbox account (the starter's ECS task definition in 3.6 writes to `/ecs/learn-aws`). Then create a metric filter that counts log lines containing `"status": 5` and an alarm on it. Expected output: `aws cloudwatch describe-alarms --alarm-names <name>` shows the alarm in `OK` or `INSUFFICIENT_DATA` state.

[Back to top ⤴️](#-table-of-contents)

---

## M1. Masterclass: Multi-Account Landing Zones & Organization Policies

A landing zone is the account structure, identity setup, logging and guardrails every new workload account inherits. Stage 1 introduced the pieces; this masterclass assembles them.

### M1.1 How a Landing Zone Works

```mermaid
flowchart TD
    Mgmt["Management account: Organizations, billing, IAM Identity Center"] --> CT["Control Tower or your own pipeline"]
    CT --> Vend["Account vending: new account in the right OU"]
    Vend --> Base["Baseline applied: CloudTrail, Config, GuardDuty, IAM roles, VPC"]
    Mgmt --> Pol["SCPs, RCPs, declarative policies on OUs"]
    Pol --> Wl["Workload accounts"]
    Base --> Wl
    Wl --> Logs["Log archive account: immutable S3"]
    Wl --> Sec["Security tooling account: delegated admin"]
```

The management account only runs Organizations, billing and identity, because SCPs do not apply to it. Security services (GuardDuty, Security Hub, IAM Access Analyzer, Config aggregators) are administered from a **delegated administrator** account so that security engineers never need management-account access.

### M1.2 Worked Example: Guardrails as Code

The starter's policy tests already show the approach: keep SCPs in `policies/`, test their intent with `app/iam.py`, and validate them with IAM Access Analyzer before attaching.

```bash
# Validate, create and attach an SCP to the Workloads OU.
aws accessanalyzer validate-policy --policy-type SERVICE_CONTROL_POLICY \
  --policy-document file://policies/scp-region-guard.json
POLICY_ID=$(aws organizations create-policy --type SERVICE_CONTROL_POLICY \
  --name region-guard --description "Only us-east-1 and eu-west-1" \
  --content file://policies/scp-region-guard.json --query Policy.PolicySummary.Id --output text)
aws organizations attach-policy --policy-id "$POLICY_ID" --target-id ou-abcd-11112222
```

### M1.3 Trade-offs: Ways to Build a Landing Zone

| Approach | Strength | Weakness |
| --- | --- | --- |
| AWS Control Tower | Managed baseline, account factory, drift detection | Opinionated structure; customisation through its own mechanisms |
| Control Tower plus Account Factory for Terraform | Accounts and baselines as Terraform | More moving parts to operate |
| Hand-built with Organizations and IaC | Full control | You own every baseline and its upgrades |

### M1.4 Production Checklist

- [ ] Management account runs no workloads; root users have MFA or centrally managed root access.
- [ ] Organization CloudTrail to a log archive account with S3 Object Lock.
- [ ] SCPs: region guard, deny leaving the organization, deny disabling CloudTrail/GuardDuty/Config.
- [ ] RCPs: data perimeter for S3, KMS, STS and Secrets Manager.
- [ ] IAM Identity Center with permission sets; no IAM users for people.
- [ ] Every SCP and RCP has tests and passes `validate-policy` in CI.

[Back to top ⤴️](#-table-of-contents)

---

## M2. Masterclass: Infrastructure as Code & Deployment Pipelines

### M2.1 How Terraform State and Plans Work

```mermaid
sequenceDiagram
    participant Dev as Engineer or CI job
    participant TF as Terraform CLI
    participant S3 as S3 state bucket
    participant AWS as AWS APIs
    Dev->>TF: terraform plan
    TF->>S3: Acquire lock (conditional write of .tflock)
    TF->>S3: Read state
    TF->>AWS: Refresh: describe real resources
    TF-->>Dev: Diff between config, state and reality
    Dev->>TF: terraform apply (saved plan)
    TF->>AWS: Create, update, delete in dependency order
    TF->>S3: Write new state, release lock
```

State maps resource addresses (`aws_subnet.private[0]`) to real IDs. Losing it orphans resources; two writers corrupting it is why locking exists.

### M2.2 Worked Example: Keyless Terraform in GitHub Actions

```yaml
name: infra
on:
  pull_request:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read
jobs:
  terraform:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: infra/live/prod
    steps:
      - uses: actions/checkout@v5
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::111122223333:role/terraform-plan
          aws-region: eu-west-1
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init -input=false
      - run: terraform plan -input=false -out=tfplan
      - if: github.ref == 'refs/heads/main'
        run: terraform apply -input=false tfplan
```

Use two roles: a read-only `terraform-plan` role trusted for pull requests, and a `terraform-apply` role trusted only for `ref:refs/heads/main` (the OIDC trust pattern from 1.9).

### M2.3 Trade-offs: IaC Tools on AWS

| Tool | Language | State | Strength | Weakness |
| --- | --- | --- | --- | --- |
| Terraform / OpenTofu | HCL | Your backend (S3) | Multi-cloud, huge provider ecosystem, `terraform test` | You manage state |
| CloudFormation | YAML/JSON | Managed by AWS | No state to run, StackSets for many accounts, drift detection | Verbose; new features can lag |
| AWS CDK | TypeScript, Python, Java, Go, C# | CloudFormation | Real programming language, high-level constructs | Synthesised templates can surprise; construct upgrades |
| AWS SAM | YAML | CloudFormation | Short syntax for serverless, local invoke | Serverless-focused |

### M2.4 Production Checklist

- [ ] State in S3 with versioning, encryption, `use_lockfile = true`, and a bucket policy restricted to pipeline roles.
- [ ] No long-lived AWS keys in CI; OIDC roles with `sub` pinned.
- [ ] Plans posted on pull requests; apply only from `main` with a saved plan.
- [ ] Modules tested with `terraform test` (see `infra/terraform/vpc/tests`).
- [ ] Drift detection scheduled (`terraform plan -detailed-exitcode` nightly).

[Back to top ⤴️](#-table-of-contents)

---

## M3. Masterclass: Multi-Region Disaster Recovery

### M3.1 How the DR Strategies Differ

```mermaid
flowchart LR
    BR["Backup and restore: RTO hours, RPO hours"] --> PL["Pilot light: data replicated, compute off. RTO tens of minutes"]
    PL --> WS["Warm standby: scaled-down copy running. RTO minutes"]
    WS --> AA["Multi-site active-active: RTO near zero, RPO seconds"]
```

- **RTO (recovery time objective)**: how long the service may be down.
- **RPO (recovery point objective)**: how much data, measured in time, you may lose.

Each step to the right costs more and recovers faster. Pick per workload from its business RTO/RPO, not one strategy for the company.

### M3.2 Worked Example: Pilot Light with Aurora Global Database

1. Primary Region runs the full stack. Aurora Global Database replicates storage to the secondary Region asynchronously, typically with under a second of lag.
2. The secondary Region has the VPC, the Aurora secondary cluster, and ASGs or ECS services scaled to zero, all from the same Terraform modules.
3. On failover: promote the secondary cluster (`aws rds failover-global-cluster` for a planned switch, or detach and promote for an outage), scale compute up, switch Route 53 records.

```bash
aws rds failover-global-cluster \
  --global-cluster-identifier orders-global \
  --target-db-cluster-identifier arn:aws:rds:eu-west-1:111122223333:cluster:orders-eu
```

### M3.3 Trade-offs

| Strategy | RTO | RPO | Relative cost | Main risk |
| --- | --- | --- | --- | --- |
| Backup and restore | Hours | Hours (backup interval) | Lowest | Restores never tested |
| Pilot light | Tens of minutes | Seconds to minutes | Low | Scale-up hits quotas or capacity in the DR Region |
| Warm standby | Minutes | Seconds | Medium | Config drift between Regions |
| Active-active | Near zero | Seconds (write conflicts to resolve) | Highest | Data consistency across Regions |

### M3.4 Production Checklist

- [ ] RTO and RPO written down per workload and agreed with the business.
- [ ] Quotas raised in the DR Region to full production size.
- [ ] Failover runbook automated and rehearsed at least quarterly.
- [ ] Backups copied cross-Region and cross-account (AWS Backup vault lock).
- [ ] Health checks and DNS failover tested with real traffic.

[Back to top ⤴️](#-table-of-contents)

---

## M4. Masterclass: FinOps & Cost Engineering

### M4.1 Where AWS Bills Come From

```mermaid
flowchart TD
    Bill["Monthly bill"] --> Compute["Compute: EC2, Fargate, Lambda"]
    Bill --> Data["Data transfer: NAT, cross-AZ, internet egress"]
    Bill --> Storage["Storage: S3, EBS, snapshots, logs"]
    Bill --> DB["Databases: RDS, Aurora, DynamoDB"]
    Compute --> L1["Lever: rightsizing, Graviton, Savings Plans, Spot"]
    Data --> L2["Lever: gateway endpoints, NAT per AZ, CloudFront"]
    Storage --> L3["Lever: lifecycle, gp3, log retention"]
    DB --> L4["Lever: rightsizing, reserved nodes, on-demand vs provisioned"]
```

### M4.2 Worked Example: The Cost Reduction Playbook

| Phase | Area | Action | Typical effect |
| :---: | --- | --- | --- |
| 1 | EBS | Delete unattached volumes and old snapshots | Removes pure waste |
| 2 | EBS | Migrate gp2 to gp3 | About 20% lower price per GB, IOPS decoupled from size |
| 3 | Network | S3 and DynamoDB gateway endpoints | Removes NAT processing on that traffic |
| 4 | Compute | Compute Savings Plans for the baseline | Up to about 66% off that usage |
| 5 | Compute | Move to Graviton | Better price-performance for compatible workloads |
| 6 | S3 | Intelligent-Tiering or lifecycle rules | Large savings on cold data |
| 7 | Non-prod | Stop dev and staging outside working hours | Roughly two-thirds off that compute |
| 8 | Databases | Rightsize with Compute Optimizer and Performance Insights | Depends on headroom |

```bash
# Unattached EBS volumes in this Region.
aws ec2 describe-volumes --filters Name=status,Values=available \
  --query "Volumes[].[VolumeId,Size,VolumeType,CreateTime]" --output table

# Cost by service for last month.
aws ce get-cost-and-usage --granularity MONTHLY \
  --time-period Start=2026-10-01,End=2026-11-01 --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE \
  --query "ResultsByTime[0].Groups[].[Keys[0],Metrics.UnblendedCost.Amount]" --output table
```

### M4.3 Trade-offs: Commitment Options

| Option | Flexibility | Discount | Fits |
| --- | --- | --- | --- |
| Compute Savings Plan | Any family, Region, Fargate, Lambda | Good | Most organisations |
| EC2 Instance Savings Plan | One family in one Region | Better | Very stable fleets |
| Reserved Instances | Specific attributes | Similar | Databases and caches |
| Spot | None needed | Best | Interruptible work |

### M4.4 Production Checklist

- [ ] Cost allocation tags activated and enforced with tag policies.
- [ ] AWS Budgets with alerts per account; Cost Anomaly Detection on.
- [ ] Savings Plans coverage and utilisation reviewed monthly.
- [ ] Log retention set on every CloudWatch log group.
- [ ] Data transfer reviewed: NAT bytes, cross-AZ bytes, internet egress.

[Back to top ⤴️](#-table-of-contents)

---

## M5. Masterclass: Flagship Blueprint: A Production Order Platform

### M5.1 Architecture

```mermaid
flowchart LR
    User["Customer"] --> CF["CloudFront + WAF"]
    CF --> ALB["ALB in public subnets"]
    ALB --> API["ECS Fargate API (this repo's starter pattern)"]
    API --> Aurora["Aurora PostgreSQL, isolated subnets"]
    API --> DDB["DynamoDB: carts and sessions"]
    API --> SNS["SNS order-created"]
    SNS --> Q1["SQS payments"]
    SNS --> Q2["SQS fulfilment"]
    Q1 --> L1["Lambda payment worker"]
    Q2 --> L2["Lambda fulfilment worker"]
    API --> S3["S3 invoices, KMS encrypted"]
```

Every part of the guide appears: accounts and roles (Stage 1), the VPC module (Stage 2), Fargate and Lambda (Stage 3), Aurora/DynamoDB/S3 (Stage 4), SNS/SQS with DLQs (Stage 5), KMS and observability (Stage 6), landing zone, pipelines, DR and cost controls (M1-M4).

### M5.2 Build Plan

1. Vend `orders-dev` and `orders-prod` accounts into the Workloads OU (M1).
2. Deploy `infra/terraform/vpc` in each (Stage 2), with flow logs to the log archive account.
3. Build the API image for arm64, push to ECR, deploy the ECS service from the 3.6 task definition behind an ALB.
4. Add Aurora in the isolated subnets and DynamoDB tables with point-in-time recovery.
5. Add the SNS topic, SQS queues with DLQs and Lambda workers with partial batch responses.
6. Wire the GitHub OIDC pipeline (M2) and alarms on 5xx rate, p99 latency, DLQ depth and queue age.

### M5.3 Trade-offs: Build Choices

| Decision | Chosen | Alternative | Why |
| --- | --- | --- | --- |
| API compute | ECS Fargate | Lambda behind API Gateway | Steady traffic and long-lived DB connections |
| Workers | Lambda on SQS | ECS workers | Spiky, short jobs; scale to zero |
| Orders data | Aurora PostgreSQL | DynamoDB only | Relational reporting and transactions |
| Carts | DynamoDB | ElastiCache | Durable, serverless, TTL support |

### M5.4 Production Checklist

- [ ] Multi-AZ for every tier; NAT gateway per AZ.
- [ ] All data encrypted with customer managed keys; TLS everywhere.
- [ ] DLQ alarms and runbooks for every queue.
- [ ] Load test to 2x expected peak; quotas raised accordingly.
- [ ] DR strategy chosen and rehearsed (M3); budgets and anomaly detection on (M4).

[Back to top ⤴️](#-table-of-contents)

---

## 7. Stage 7: Staff AWS Solutions Architect Interview Handbook & Cheatsheet

Forty questions in four groups: fundamentals, internals, design, and live debugging. Scenario answers follow the shape interviewers look for: diagnose, fix, prevent.

### 7.1 Core Concepts (Q1-Q10)

#### Q1. What is the difference between a Region, an Availability Zone and a Local Zone?

A **Region** is a geographic area with its own independent control plane for most services and at least three AZs in every Region launched in recent years. An **Availability Zone** is one or more data centres with independent power, cooling and networking, connected to the other AZs of the Region by redundant low-latency links; it is the unit of failure you design multi-AZ systems around. A **Local Zone** extends a parent Region with compute and storage placed in a metro area for single-digit millisecond latency to nearby users; it is not a separate failure domain for the Region's control plane. Remember that AZ names (`us-east-1a`) are shuffled per account and AZ IDs (`use1-az1`) are not.

#### Q2. Explain the shared responsibility model with a concrete example.

AWS is responsible for security *of* the cloud: facilities, hardware, the hypervisor, and the software that runs managed services. You are responsible for security *in* the cloud: IAM, data classification and encryption, network configuration, and the operating system and application on anything you manage. The line moves with the service. On EC2 you patch the OS; on Fargate AWS patches the host and you patch your container image; on Lambda AWS patches the runtime too and you own the code and its dependencies; on S3 you own the bucket policy and the data.

A useful interview example: a public S3 bucket leak is always a customer-side failure (policy or ACL), which is why Block Public Access and RCPs exist; a hypervisor escape would be AWS's.

#### Q3. How does IAM evaluate identity policies, resource policies, permissions boundaries and SCPs together?

Evaluation starts from an implicit deny. IAM gathers every applicable policy and first looks for an **explicit deny** in any of them (identity, resource, boundary, session, SCP, RCP); one match ends evaluation with a deny. Next, in an organization, **every SCP level** from the root to the account must allow the action (and RCPs must allow it for the resource). Then, within one account, a **resource-based policy** that allows the principal is enough on its own, otherwise an **identity-based policy** must allow it. Finally, if a **permissions boundary** or **session policy** is present, it must also allow the action; these only limit.

For cross-account requests both sides must allow: an identity policy in the caller's account and a resource policy (or role trust policy) in the resource's account. The starter's `app/iam.py` implements this order, and `tests/test_iam.py` has a test for each rule, which is a good way to explain it on a whiteboard.

#### Q4. What are SCPs and where are they enforced?

Service control policies are organization policies attached to the root, OUs or accounts that set the **maximum** permissions for principals in member accounts. They never grant permissions. They apply to every IAM user and role in a member account, including the member account's root user. They do not apply to the management account or to service-linked roles. Typical SCPs deny leaving the organization, disabling CloudTrail or GuardDuty, or using unapproved Regions. Because an allow is required at every level, the safe pattern is to keep `FullAWSAccess` attached and add deny statements.

#### Q5. What is the difference between SQS visibility timeout and message retention period?

The **visibility timeout** (default 30 seconds, up to 12 hours) is how long a received message stays hidden from other consumers. If the consumer does not delete it in time, it reappears and is delivered again, which is how SQS implements retries. The **retention period** (default 4 days, 1 minute to 14 days) is how long an undeleted message stays in the queue at all. A message that keeps failing is moved to a DLQ by the redrive policy after `maxReceiveCount` receives, long before retention ends if the visibility timeout is short.

#### Q6. What is the difference between short polling and long polling in SQS?

Short polling (`WaitTimeSeconds=0`) queries a subset of SQS servers and returns immediately, often with no messages even when the queue has some, so consumers make many empty, billable requests. Long polling (`WaitTimeSeconds` 1-20) waits until a message arrives or the wait time ends and queries all servers, which reduces empty responses, cost and latency to first message. Set `ReceiveMessageWaitTimeSeconds=20` on the queue so every consumer gets it by default.

#### Q7. Secrets Manager or Systems Manager Parameter Store?

**Parameter Store** standard parameters are free, support `SecureString` encrypted with KMS, and suit configuration and secrets that change rarely. **Secrets Manager** costs per secret per month plus API calls, and adds managed rotation (built in for RDS, Aurora, Redshift and DocumentDB, Lambda-based for anything else), cross-Region replication, and resource policies for cross-account sharing. Use Secrets Manager for database credentials and anything that must rotate; Parameter Store for configuration. Both are read by ECS and Lambda natively, so the application code is the same either way.

#### Q8. Compare ALB, NLB and GWLB.

The **ALB** works at layer 7: it terminates TLS, routes by host, path, header or method, supports gRPC and WebSockets, integrates with AWS WAF and can authenticate users with OIDC. The **NLB** works at layer 4: TCP, UDP and TLS, very high connection rates, a static IP per AZ, client IP preservation, and it is the front end for PrivateLink endpoint services. The **GWLB** works at layer 3 and transparently inserts a fleet of third-party appliances (firewalls, IDS/IPS) into traffic using GENEVE encapsulation. See 3.5 for the full comparison table.

#### Q9. What is the difference between S3 Transfer Acceleration and CloudFront?

**CloudFront** is a CDN: it caches responses at edge locations and serves repeated reads close to users. **S3 Transfer Acceleration** caches nothing: it accepts uploads and downloads at the nearest edge location and carries them over the AWS backbone to the bucket's Region, which helps long-distance transfers of large objects. Use CloudFront for distribution of content to many readers, Transfer Acceleration (or multipart uploads with more parallelism) for far-away writers.

#### Q10. Why use an S3 gateway endpoint instead of the NAT gateway?

A gateway endpoint adds a route for S3's prefix list to the subnet's route table, so traffic to S3 stays on the AWS network and never touches the NAT gateway. It has no hourly or per-GB charge, while NAT gateways charge per GB processed. It also enables `aws:SourceVpce` conditions in bucket policies and endpoint policies that restrict which buckets can be reached. The only caveats: gateway endpoints work for S3 and DynamoDB in the same Region only, and they are not reachable from on-premises (use an S3 interface endpoint for that).

### 7.2 Internals & Performance (Q11-Q20)

#### Q11. How does S3 achieve 11 nines of durability?

S3 stores each object redundantly across devices in at least three AZs (except One Zone classes), using erasure coding rather than plain copies, so an object survives the loss of several devices or an entire AZ. Background processes continuously verify checksums and rebuild lost fragments from the remaining ones. Uploads are acknowledged only after the data is stored redundantly, and since 2025 the SDKs send end-to-end CRC checksums by default, closing the gap between the client and S3. Durability is not availability: the Standard class is designed for 99.99% availability.

#### Q12. How does Lambda concurrency work and how do you size it?

Concurrency is the number of execution environments processing requests at the same moment; one environment handles one request at a time. By Little's law, `concurrency = requests per second x average duration in seconds`, so 500 req/s at 200 ms needs 100 environments. All functions in a Region share an account quota (1,000 by default, raisable), and each function can add up to 1,000 environments every 10 seconds.

**Reserved concurrency** gives a function a dedicated slice of the pool and also caps it, which protects downstream databases. **Provisioned concurrency** keeps environments initialised to remove cold starts and is billed per hour. The starter's `/compute/lambda-concurrency` endpoint and `lambda_gb_seconds()` show the arithmetic used in capacity reviews.

#### Q13. How do you handle hot partitions in DynamoDB?

DynamoDB hashes the partition key to place items on physical partitions, each with its own throughput limits (about 3,000 read units and 1,000 write units per second). A single very popular key concentrates traffic on one partition. Adaptive capacity shifts throughput to hot partitions and splits them automatically, but it cannot split one item's key.

Fixes, in order of preference: choose a higher-cardinality key; for write-heavy hot keys, shard the key with a suffix (`ORDER#2026-11-03#7`, N from 0 to 9) and read all shards in parallel; for read-heavy hot keys, cache in DAX or ElastiCache. CloudWatch Contributor Insights for DynamoDB shows the most-accessed keys.

#### Q14. How does KMS support separation of duties?

KMS key policies are the primary access control for a key, so you can grant **key administrators** permissions such as `kms:PutKeyPolicy`, `kms:EnableKeyRotation` and `kms:ScheduleKeyDeletion` without `kms:Decrypt`, and grant **key users** (application roles) `kms:Encrypt`, `kms:Decrypt` and `kms:GenerateDataKey*` without any management permissions. Grants delegate narrow, temporary use to services. Encryption context conditions (`kms:EncryptionContext:tenant`) further restrict which data a principal can decrypt, and every use appears in CloudTrail.

#### Q15. Compare EBS gp3 and io2 Block Express.

**gp3** is general-purpose SSD with a baseline of 3,000 IOPS and 125 MiB/s regardless of size; you provision more IOPS and throughput separately from capacity, and it costs less per GB than gp2. It fits boot volumes, most databases and general workloads. **io2 Block Express** is provisioned-IOPS SSD with sub-millisecond latency, much higher per-volume IOPS and throughput limits, 99.999% durability, and multi-attach. It fits large relational databases with strict latency requirements. Check the current per-volume maximums in the EBS documentation before quoting numbers; AWS has raised them over time.

#### Q16. What is the difference between Graviton and x86 instances?

Graviton instances (`m7g`, `c8g`, `r8g` and others) use AWS-designed arm64 processors. For workloads that build for arm64 they typically deliver better price-performance and use less energy than comparable x86 instances. The cost of moving is compatibility work: native libraries and container images must be built for arm64, and some commercial software is x86-only. Each vCPU on Graviton is a physical core, while x86 vCPUs are usually hyperthreads, which changes how CPU-bound benchmarks compare.

#### Q17. How does an Auto Scaling group choose which instance to terminate on scale-in?

With the default termination policy, the ASG first picks the AZ with the most instances (to keep AZs balanced), then, for groups with mixed instance types or purchase options, follows the allocation strategy, then prefers instances launched from the oldest launch template or configuration, and finally instances closest to the next billing hour. You can choose other policies (`OldestInstance`, `NewestInstance`, a custom Lambda), mark instances with **scale-in protection**, and use **lifecycle hooks** to drain connections or finish work before termination.

#### Q18. What is CloudWatch Logs Insights and what does a useful query look like?

Logs Insights is an interactive query engine over CloudWatch Logs with a pipe-based language: `fields`, `filter`, `parse`, `stats`, `sort`, `limit`. It auto-discovers fields in JSON logs and special fields such as `@timestamp`, `@message` and, for Lambda, `@duration` and `@initDuration`. You pay per GB scanned, so narrow the time range and log groups.

```text
fields @timestamp, @message
| filter @message like /ERROR/
| stats count(*) as errors by bin(5m)
| sort errors desc
| limit 20
```

#### Q19. How does Signature Version 4 work, and what problems does it cause in practice?

The client builds a canonical request (method, URI, sorted query string, signed headers, SHA-256 of the payload), hashes it, and builds a string to sign that includes the timestamp and a credential scope of date, Region and service. A signing key is derived by chaining HMAC-SHA256 over the secret key, date, Region, service and the literal `aws4_request`. The signature goes into the `Authorization` header (or the query string for presigned URLs). The service repeats the computation with its copy of the secret.

Consequences: requests are bound to a Region and service, so signing for the wrong Region fails; requests expire, so clock skew over about five minutes fails with `RequestTimeTooSkewed` or `SignatureDoesNotMatch`; proxies that change signed headers or the body break signatures; and the secret never crosses the network. SigV4a, used for multi-Region access points, signs for a set of Regions with an asymmetric key.

#### Q20. Security groups are "stateful". What does that mean mechanically, and when does it matter?

Each ENI tracks connections. When an allowed packet starts a flow, the flow is recorded, and packets in the reverse direction for that flow are allowed without matching any rule. That is why you rarely write outbound rules for replies. Tracking has limits: each instance size has a maximum number of tracked connections, and when it is exceeded new connections are dropped (visible in the `conntrack_allowance_exceeded` ENA metric).

Some flows are **untracked**: if a rule allows all traffic (`0.0.0.0/0` and `::/0`) in both directions for a protocol, the flow is not tracked. Removing a rule does not cut an existing tracked connection immediately; it keeps working until it goes idle. NACLs, being stateless, cut traffic at once, which is why they are the tool for an emergency block.

### 7.3 Architecture & Design (Q21-Q30)

#### Q21. How do you design an active-active multi-Region data tier?

The two common building blocks are **DynamoDB global tables** and **Aurora Global Database**. Global tables replicate every write to the other Regions, typically within a second, and accept writes in all Regions; with the default multi-Region eventual consistency, concurrent writes to the same item are resolved by last writer wins, so design keys so each item has a home Region or tolerate that rule. Newer multi-Region strong consistency trades write latency for no conflicts. Aurora Global Database has one writer Region; secondary Regions are read-only until promoted, so it suits active-passive writes with active-active reads.

Route users with Route 53 latency or geolocation records plus health checks, keep every Region independently deployable from the same IaC, and make writes idempotent so retries during failover are safe.

#### Q22. Why deploy a NAT gateway per AZ instead of sharing one?

A NAT gateway lives in one AZ. If every private subnet routes through a gateway in AZ a, an AZ a failure removes internet egress from all AZs: a single point of failure in a design that is otherwise multi-AZ. Traffic from AZs b and c also crosses AZ boundaries and pays inter-AZ transfer in both directions on top of NAT processing. One NAT gateway per AZ, with a private route table per AZ, keeps failure domains aligned. The trade-off is the hourly charge per gateway, which is why dev accounts often use one shared gateway (the module's `single_nat_gateway`).

#### Q23. How do you upgrade an RDS or Aurora database with near-zero downtime?

Use **RDS Blue/Green Deployments**. RDS creates a green copy of the production (blue) environment and keeps it in sync with logical replication. You upgrade the engine version, change parameters or apply schema changes on green and test against it. The switchover checks replication lag and health guardrails, blocks writes briefly, renames endpoints so applications reconnect to green without configuration changes, and usually completes in under a minute. Blue is kept for rollback. Watch for changes logical replication does not carry (some DDL and objects without primary keys), and rehearse in staging.

#### Q24. When is Shield Advanced worth its cost?

Shield Standard protects every customer at no extra charge against common layer 3 and 4 attacks. **Shield Advanced** (a monthly subscription per organization with a one-year commitment, plus data transfer fees) adds enhanced detection for protected resources (CloudFront, Route 53, Global Accelerator, ALB, Elastic IPs), automatic layer 7 mitigation through AWS WAF rules, access to the Shield Response Team, cost protection against scaling charges caused by an attack, and AWS WAF and Firewall Manager usage at no extra charge for protected resources. It pays off for internet-facing businesses where an hour of downtime costs more than the subscription.

#### Q25. When should Transit Gateway replace VPC peering?

Peering is point-to-point and non-transitive: every pair of VPCs that must talk needs its own connection and route entries, so a full mesh of N VPCs needs N(N-1)/2 links (1,225 for 50 VPCs). **Transit Gateway** is a Regional router: each VPC, VPN and Direct Connect gateway attaches once, and TGW route tables decide who can reach whom, which also gives you segmentation (prod and non-prod route tables). Choose TGW beyond a handful of VPCs or as soon as on-premises connectivity is shared. Keep peering for a few high-bandwidth pairs, since it has no per-GB processing charge.

#### Q26. Why use Step Functions instead of orchestrating in a Lambda function?

A Lambda function that calls service A, waits, calls B and polls C pays for idle time, is capped at 15 minutes, and loses its state on failure. **Step Functions** stores workflow state, retries each step with backoff, catches errors into compensation paths, runs branches in parallel or over a list (`Map`, including distributed map for millions of items), waits for callbacks for human approval for up to a year with Standard workflows, and calls over 200 AWS services directly without Lambda. Express workflows handle high-volume, short workflows at a lower per-execution price.

#### Q27. Can Aurora give you RPO = 0?

**Within a Region, effectively yes.** A commit is acknowledged only after four of six storage copies across three AZs have the log record, so losing an AZ, or an instance, loses no committed data. **Across Regions, no**: Aurora Global Database replicates asynchronously, typically with under a second of lag, so an unplanned Regional failover can lose the last second or so of writes. You can bound that with the `rpo` setting for Aurora PostgreSQL global databases, which makes the primary pause commits if secondaries fall behind the target. A managed planned switchover (for drills or migrations) waits for secondaries to catch up and loses nothing.

#### Q28. How would you cut an AWS bill by 30%?

Start with data, not guesses: Cost Explorer by service and by usage type, cost allocation tags by team, Compute Optimizer and Trusted Advisor findings. Then take the cheap wins first: delete unattached EBS volumes and old snapshots, migrate gp2 to gp3, set CloudWatch Logs retention, add S3 and DynamoDB gateway endpoints to remove NAT processing, and schedule non-production environments to stop outside working hours.

Next, structural levers: rightsize instances and databases, move compatible workloads to Graviton, move stateless and batch work to Spot, add S3 lifecycle or Intelligent-Tiering, and cut cross-AZ chatter. Only after rightsizing, buy Compute Savings Plans for the remaining baseline, so you do not commit to waste. M4 has the playbook and the commands.

#### Q29. Design an AWS account strategy for a 300-engineer company.

Use AWS Organizations with OUs by function and environment: Security (log archive, security tooling), Infrastructure (network hub, shared services), Workloads (prod and non-prod OUs, one account per workload per environment), Sandbox (personal or team experiments with budgets and auto-cleanup), and Suspended. People sign in through IAM Identity Center with permission sets mapped to groups in the corporate IdP. Accounts are vended by Control Tower or a Terraform pipeline, which applies a baseline: CloudTrail, Config, GuardDuty, default IAM roles, a VPC from the standard module, budgets.

Guardrails are SCPs and RCPs managed as code with tests, plus declarative policies for service settings. Networking goes through a hub (Transit Gateway or Cloud WAN) with centralised egress and inspection. Explain the trade-off: more accounts mean better blast-radius isolation and clearer cost ownership, at the price of more cross-account wiring, which the vending pipeline automates.

#### Q30. How do you give CI/CD pipelines AWS access without long-lived keys?

Register the CI system's OIDC issuer as an IAM identity provider (for GitHub, `token.actions.githubusercontent.com` with audience `sts.amazonaws.com`). Create roles whose trust policies allow `sts:AssumeRoleWithWebIdentity` only when the token's `sub` matches a specific repository and branch or environment. The job requests an OIDC token, exchanges it for temporary credentials, and they expire after the job.

Use separate roles for plan (read-only, any pull request) and apply (write, `main` or a protected environment only), and add `aws:SourceIdentity` or session tags to trace actions in CloudTrail. `policies/trust-github-oidc.json` and its test in this repo show the exact trust policy and the fork-rejection case.

### 7.4 Scenario & Debugging Questions (Q31-Q40)

#### Q31. A developer gets `AccessDenied` on `s3:PutObject` even though their role policy allows `s3:*`. How do you debug it?

**Diagnose.** Read the error message first: current S3 errors say whether the deny came from an identity policy, a resource policy, a permissions boundary, a session policy, an SCP or an RCP, and whether it was explicit or implicit. Confirm who is calling with `aws sts get-caller-identity` (stale environment variables are common). Then check, in order: SCPs and RCPs on the account's OUs (region guards, encryption requirements), the bucket policy (TLS and `x-amz-server-side-encryption` denies, `aws:SourceVpce` or `aws:PrincipalOrgID` conditions), the role's permissions boundary, the KMS key policy if the bucket uses SSE-KMS (the role needs `kms:GenerateDataKey` on the key), the VPC endpoint policy if the call goes through one, and Block Public Access if the request sets a public ACL.

**Fix.** Change the policy that actually denies; do not widen the identity policy, which already allows. A very common case is the bucket policy requiring `aws:kms` while the client sends no encryption header: send the header, or rely on bucket default encryption and remove that deny statement.

**Prevent.** Simulate before shipping (`aws iam simulate-principal-policy` with context keys, or the starter's `/iam/simulate` in tests), and use IAM Access Analyzer policy validation in CI.

#### Q32. Instances in a private subnet cannot reach the internet. Walk through it.

**Diagnose.** Check the route table associated with the subnet (not the one you think it uses): it needs `0.0.0.0/0` to a NAT gateway that is `available` and sits in a **public** subnet whose route table points to the IGW. Check the NAT gateway's CloudWatch metrics (`ErrorPortAllocation`, `PacketsDropCount`). Check NACLs on both subnets for ephemeral port returns, and the instance's security group egress. Run Reachability Analyzer from the instance ENI to the IGW, and look at flow logs for `REJECT`. Rule out DNS (`dig amazon.com` from the instance) and proxy settings.

**Fix.** Usually one of: the subnet uses the main route table with no NAT route; the NAT gateway was created in a private subnet; a custom NACL lacks `1024-65535` inbound.

**Prevent.** Create subnets and routes only through the tested module, keep the main route table isolated, and add a synthetic egress check per AZ.

#### Q33. The NAT gateway line on the bill tripled this month. What do you do?

**Diagnose.** NAT charges are hourly plus per GB processed, so find the bytes. Enable or query VPC flow logs on the NAT gateway's ENI and aggregate by destination; resolve the top destination IPs against AWS's published IP ranges (`ip-ranges.json`). The usual culprits are S3 (backups, data lake jobs), ECR image pulls from autoscaling nodes, CloudWatch Logs, and cross-AZ traffic to a NAT gateway in another AZ.

**Fix.** Add S3 and DynamoDB gateway endpoints (free), interface endpoints for ECR, Logs and STS where volume justifies their hourly cost, a NAT gateway per AZ so traffic stays local, and image caching (larger, longer-lived nodes or pull-through cache) for ECR.

**Prevent.** A monthly cost anomaly monitor per account, a CloudWatch alarm on NAT `BytesOutToDestination`, and endpoints included in the standard VPC module.

#### Q34. Lambda returns `TooManyRequestsException` during a marketing campaign. How do you respond?

**Diagnose.** Look at `ConcurrentExecutions` and `Throttles` for the function and at the account level. If the account total is at the quota, every function is competing for the same pool; if the function has reserved concurrency, it is capped at that number. Check whether the spike was sudden: each function can only add 1,000 environments every 10 seconds. Compute the need with Little's law: 3,000 req/s at 400 ms needs 1,200 concurrent environments.

**Fix.** Short term: raise reserved concurrency for the function if the account has headroom, lower other functions' reserved slices, and add client retries with backoff. Then request an account quota increase and, for latency-critical paths, configure provisioned concurrency ahead of the campaign. If the downstream is the bottleneck, put SQS in between to absorb the burst.

**Prevent.** Capacity plans from the concurrency formula, quota increases filed before launches, and alarms at 80% of the account concurrency quota.

#### Q35. New instances in an Auto Scaling group keep getting terminated and replaced. Why?

**Diagnose.** Open the ASG activity history: messages such as "an instance was taken out of service in response to an ELB system health check failure" or "EC2 health check failure" tell you which check failed. Compare the **health check grace period** with real boot time (user data plus application start). Check the target group's health check path, port, matcher and timeout, and whether the app listens on `0.0.0.0` on that port. Look at the console output and the user data log (`/var/log/cloud-init-output.log`) of a terminated instance.

**Fix.** Lengthen the grace period or add a launch lifecycle hook that completes when the app is ready, fix the health check path to a cheap liveness endpoint, and fix the boot script failure.

**Prevent.** Bake AMIs so boot is short and predictable, roll out launch template versions with instance refresh and a minimum healthy percentage, and test the image in a staging ASG.

#### Q36. EKS pods are stuck in `ContainerCreating` with "failed to assign an IP address to container". What is happening?

**Diagnose.** With the Amazon VPC CNI every pod takes a real VPC IP, and each node can hold only as many IPs as its ENIs and per-ENI address limits allow. Check free addresses per subnet (`aws ec2 describe-subnets --query "Subnets[].[SubnetId,AvailableIpAddressCount]"`) and the CNI's logs on the node. If subnets are exhausted, the cluster has outgrown its address plan; if subnets have space but the node does not, you hit the per-instance ENI limit.

**Fix.** Enable **prefix delegation** (each ENI slot gets a /28 prefix instead of one IP), add larger subnets or a secondary VPC CIDR such as `100.64.0.0/16` for pods with custom networking, or use larger instance types with more ENIs.

**Prevent.** Size EKS subnets for maximum pod count during planning (Stage 2.1), alarm on `AvailableIpAddressCount`, and use IPv6 clusters where the ecosystem allows.

#### Q37. An access key was pushed to a public GitHub repository. What do you do in the first hour?

**Contain.** Deactivate the key immediately (`aws iam update-access-key --status Inactive`), then delete it after confirming nothing legitimate breaks. If AWS has already attached the `AWSCompromisedKeyQuarantine` managed policy, keep it until the investigation is done. Revoke any sessions the key may have created: for roles it could assume, use "Revoke active sessions", which adds a deny for tokens issued before now.

**Investigate.** Query CloudTrail (Lake or Athena) for all events with that access key ID since the commit time: new IAM users, keys or roles (persistence), `RunInstances` in unusual Regions (crypto mining), S3 `GetObject` bursts (exfiltration), and changes to CloudTrail or GuardDuty. Check GuardDuty findings and the bill for every Region. Remove anything the attacker created.

**Prevent.** Remove long-lived keys from the design: IAM Identity Center for people, roles for workloads, OIDC for CI. Turn on GitHub secret scanning push protection, add an SCP that denies `iam:CreateAccessKey` outside a break-glass role, and alert on any `AKIA` key use.

#### Q38. After a deployment, p99 latency of a Lambda-backed API doubled while the average barely moved. Why?

**Diagnose.** A p99-only regression with a stable average usually means cold starts got longer or more frequent. Query REPORT lines for `@initDuration` before and after the deploy (3.7 has the query) and compare the package size and dependencies. Typical causes: a heavy new import at module scope, a bigger package, a change from zip to a large container image, a new VPC attachment without endpoints causing slow first calls, or a deploy pattern that recycles all environments at once.

**Fix.** Move rarely used imports into the code paths that need them, trim dependencies, enable SnapStart (Python, Java, .NET) or provisioned concurrency on the `live` alias, and shift traffic gradually with weighted aliases so environments warm up incrementally.

**Prevent.** Track `InitDuration` p99 as a deployment metric, set a package-size budget in CI, and use CodeDeploy canary deployments with an alarm on p99 latency for automatic rollback.

#### Q39. EC2 instances in a private subnet with an S3 gateway endpoint still cannot read a bucket. What do you check?

**Diagnose.** Confirm the endpoint is associated with **the route table of that subnet**, not another one. Confirm the bucket is in the **same Region** as the endpoint; gateway endpoints do not reach buckets in other Regions, and those requests fall through to the NAT gateway or fail. Read the **endpoint policy** (it may allow only specific buckets) and the **bucket policy** (an `aws:SourceVpce` condition pointing at a different endpoint, or `aws:SourceIp`, which never matches through an endpoint because the source becomes a private address). Check that the instance's security group egress allows the S3 prefix list on 443 and that the SDK uses the Regional endpoint.

**Fix.** Associate the endpoint with the right route tables, change `aws:SourceIp` conditions to `aws:SourceVpce` or `aws:SourceVpc`, and align the endpoint and bucket policies.

**Prevent.** Manage endpoints in the VPC module (as `infra/terraform/vpc` does for every private and isolated route table) and keep bucket policy templates that use `aws:SourceVpce`.

#### Q40. A pipeline in account A fails to assume a role in account B with `AccessDenied` on `sts:AssumeRole`. How do you fix it?

**Diagnose.** Both sides must allow it. In account B, read the role's **trust policy**: is the principal exactly the caller (role ARN or account root), and do the conditions match what the caller sends (`sts:ExternalId`, `aws:PrincipalOrgID`, MFA, session tags)? A trust policy that names a role ARN breaks if that role was deleted and recreated, because IAM stores the role's unique ID, not its name. In account A, check that the pipeline role's identity policy allows `sts:AssumeRole` on that role ARN and that no SCP or permissions boundary denies `sts:AssumeRole`. Check `DurationSeconds` against the role's maximum session duration and, for role chaining, the one-hour limit. CloudTrail in account B records the failed `AssumeRole` with the error code.

**Fix.** Correct whichever side is wrong; usually a missing `sts:AssumeRole` allow in account A or a condition mismatch in the trust policy. Re-save the trust policy if the source role was recreated.

**Prevent.** Manage cross-account roles in IaC from both sides, test them in a pipeline that assumes each role with `aws sts get-caller-identity`, and prefer `aws:PrincipalArn` with `ArnLike` patterns plus `aws:PrincipalOrgID` over brittle exact ARNs where appropriate.

### 7.5 Staff Cheatsheet

| Need | AWS answer | Gotcha |
| --- | --- | --- |
| Human access | IAM Identity Center permission sets | Group-based assignment; no IAM users |
| CI access | OIDC provider + role with `sub` condition | Without `sub`, any repo on the platform can assume it |
| Workload access | EC2 instance profile, ECS task role, EKS Pod Identity, Lambda execution role | ECS execution role is for the agent, not your code |
| Org guardrail on principals | SCP (deny-list) | Does not affect the management account or service-linked roles |
| Org guardrail on resources | RCP | Only for supported services |
| Delegate role creation safely | Permissions boundary + `iam:PermissionsBoundary` condition | Without the condition, teams can create unbounded roles |
| Debug `AccessDenied` | Error message policy type, `simulate-principal-policy`, CloudTrail | Check KMS key policies and VPC endpoint policies too |
| VPC size | `/16` VPC, `/20` subnets, three AZs | Five reserved IPs per subnet; avoid `172.17.0.0/16` |
| Private egress | NAT gateway per AZ | Per-GB processing; use gateway endpoints for S3/DynamoDB |
| Private AWS API access | Interface endpoints with private DNS | Hourly per AZ; centralise when many VPCs |
| Many VPCs + on-premises | Transit Gateway with route tables per segment | Per-GB processing charge |
| Instance firewall | Security groups referencing security groups | Removing a rule does not kill tracked connections |
| Emergency block of a CIDR | NACL deny with a low rule number | Stateless: remember ephemeral ports |
| Instance metadata | IMDSv2 required, hop limit 1 (2 for containers) | IMDSv1 scripts fail on new instance types |
| Web tier scaling | ASG target tracking on CPU or requests per target | Grace period longer than boot |
| Containers, least ops | ECS on Fargate | `awsvpc` needs subnet IPs per task |
| Lambda sizing | concurrency = rps x duration(s) | 1,000 default account quota; 1,000 per 10 s scale rate |
| Lambda cold starts | Module-scope init, SnapStart, provisioned concurrency | SnapStart needs restore hooks for uniqueness and connections |
| Cheapest compute | Savings Plans baseline + Spot burst + Graviton | Commit to the floor, not the average |
| DR choice | RTO/RPO per workload: backup, pilot light, warm standby, active-active | Untested DR is no DR |

[Back to top ⤴️](#-table-of-contents)

---

## 🧪 Example Projects

| Project | Builds on | What you practise | Stretch goal |
| --- | --- | --- | --- |
| [Starter project](./app) (in this repo): IAM simulator, VPC planner, compute maths, plus the [Terraform VPC module](./infra/terraform/vpc) | [Stage 1](#1-stage-1-accounts-cli-global-infrastructure--iam), [Stage 2](#2-stage-2-networking--vpc-architecture), [Stage 3](#3-stage-3-compute-ec2-containers--lambda) | Policy evaluation order, CIDR maths, target tracking and Lambda sizing, `terraform test` with mock providers | Add `DateLessThan`/`DateGreaterThan` condition operators and a `/iam/explain` endpoint that lists every matching statement |
| Least-privilege policy generator | [1.7](#17-the-policy-language-line-by-line), [1.14](#114-best-practices) | Turning CloudTrail activity into a minimal policy, Access Analyzer validation | Generate a permissions boundary for a whole team from 90 days of activity |
| Three-tier VPC with endpoints and flow-log analysis | [2.5](#25-vpc-endpoints--privatelink), [2.9](#29-flow-logs-reachability-analyzer--troubleshooting) | Fully private subnets, interface endpoints, Logs Insights over flow logs | Centralise endpoints in a shared VPC behind Transit Gateway |
| Auto-scaled web tier on Graviton | [3.3](#33-launch-templates-amis-user-data--imdsv2), [3.4](#34-auto-scaling-groups--target-tracking) | Launch templates, IMDSv2, ALB health checks, instance refresh | Mixed On-Demand/Spot with `price-capacity-optimized` and interruption handling |
| Containerised API on ECS Fargate | [3.6](#36-containers-ecs-eks--fargate), [3.5](#35-load-balancers-alb-nlb--gwlb) | Task vs execution roles, circuit-breaker deployments, awslogs | Blue/green deployments with CodeDeploy and automatic rollback on alarms |
| Serverless order API | [3.9](#39-a-production-lambda-handler), [4.4](#44-dynamodb-queries--global-secondary-indexes) | Lambda + DynamoDB single-table, aliases, HTTP API | SnapStart and provisioned concurrency with a p99 budget enforced in CI |
| Event-driven fulfilment pipeline | [5.2](#52-amazon-sns--sqs-fanout), [5.3](#53-dead-letter-queues--redrive) | SNS fanout, SQS DLQs, idempotent consumers, partial batch responses | Replace fanout with EventBridge rules and archive/replay |
| Landing zone in a box | [M1](#m1-masterclass-multi-account-landing-zones--organization-policies), [M2](#m2-masterclass-infrastructure-as-code--deployment-pipelines) | Organizations, SCPs as tested code, OIDC pipelines | Account vending with a baseline and drift detection |

## 📝 Cheat Sheets

### CLI / Commands

```bash
# Identity and configuration
aws configure sso                                   # create an SSO profile
aws sso login --sso-session acme                    # refresh the SSO token
aws sts get-caller-identity                         # who am I (cannot be denied)
aws configure list                                  # where each setting comes from
export AWS_PROFILE=dev AWS_PAGER=""                 # select profile, disable pager
aws sts assume-role --role-arn arn:aws:iam::444455556666:role/ReadOnly --role-session-name me

# IAM
aws iam list-attached-role-policies --role-name Deployer
aws iam get-role --role-name Deployer --query Role.AssumeRolePolicyDocument
aws iam simulate-principal-policy --policy-source-arn ROLE_ARN --action-names s3:GetObject --resource-arns OBJ_ARN
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY --policy-document file://policy.json
aws sts decode-authorization-message --encoded-message "$MSG"

# Networking
aws ec2 describe-vpcs --query "Vpcs[].[VpcId,CidrBlock,IsDefault]" --output table
aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC \
  --query "Subnets[].[SubnetId,AvailabilityZone,CidrBlock,AvailableIpAddressCount]" --output table
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=$SUBNET
aws ec2 describe-security-group-rules --filters Name=group-id,Values=$SG
aws ec2 describe-vpc-endpoints --query "VpcEndpoints[].[VpcEndpointId,ServiceName,VpcEndpointType,State]"

# Compute
aws ec2 describe-instances --filters Name=instance-state-name,Values=running \
  --query "Reservations[].Instances[].[InstanceId,InstanceType,PrivateIpAddress,Tags[?Key=='Name']|[0].Value]" --output table
aws ssm start-session --target i-0123456789abcdef0
aws autoscaling describe-scaling-activities --auto-scaling-group-name orders-app --max-items 5
aws ecs describe-services --cluster orders --services learn-aws --query "services[].deployments"
aws lambda invoke --function-name orders-api --cli-binary-format raw-in-base64-out \
  --payload '{"pathParameters":{"userId":"42"}}' out.json && cat out.json
aws lambda get-function-concurrency --function-name orders-api

# Storage and logs
aws s3 sync ./dist s3://my-site-bucket --delete
aws s3 presign s3://orders-prod/reports/q3.csv --expires-in 600
aws logs tail /aws/lambda/orders-api --follow --since 10m
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=DeleteBucket --max-results 5
```

### IAM Policy & Terraform Quick Reference

| Task | Code |
| --- | --- |
| Require TLS | `"Condition": {"Bool": {"aws:SecureTransport": "false"}}` on a `Deny` |
| Restrict to your organization | `"Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-xxxxxxxxxx"}}` |
| Per-user prefix | `"Resource": "arn:aws:s3:::bucket/home/${aws:username}/*"` |
| ABAC by team tag | `"StringEquals": {"aws:ResourceTag/team": "${aws:PrincipalTag/team}"}` |
| Require MFA for sensitive actions | `"BoolIfExists": {"aws:MultiFactorAuthPresent": "false"}` on a `Deny` |
| Only through a VPC endpoint | `"StringNotEquals": {"aws:SourceVpce": "vpce-..."}` on a `Deny` |
| Third-party role | `"StringEquals": {"sts:ExternalId": "..."}` in the trust policy |
| Partition-safe ARN in Terraform | `"arn:${data.aws_partition.current.partition}:s3:::${var.bucket}"` |
| Subnet CIDR in Terraform | `cidrsubnet("10.0.0.0/16", 4, 3)` returns `"10.0.48.0/20"` |
| Latest AL2023 AMI | `data "aws_ssm_parameter"` with `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64` |
| IMDSv2 in a launch template | `metadata_options { http_tokens = "required" }` |
| S3 state with native locking | `backend "s3" { use_lockfile = true }` |

## 📚 Resources

- [AWS documentation](https://docs.aws.amazon.com/)
- [IAM User Guide: policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Service Authorization Reference (actions, resources, condition keys)](https://docs.aws.amazon.com/service-authorization/latest/reference/reference.html)
- [Amazon VPC User Guide](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [Amazon EC2 User Guide](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
- [AWS CLI v2 User Guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html)
- [Boto3 documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [What's New with AWS](https://aws.amazon.com/new/)
- [AWS News Blog](https://aws.amazon.com/blogs/aws/)
- [Terraform AWS provider documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS CLI source repository](https://github.com/aws/aws-cli)

## 🤝 Contributing

Contributions are welcome. Read the [contributing guide](https://github.com/TheLearningHubOrg/.github/blob/main/CONTRIBUTING.md) and the [code of conduct](https://github.com/TheLearningHubOrg/.github/blob/main/CODE_OF_CONDUCT.md) before you open a pull request. Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), which drive the automated changelog.

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Amazon Web Services](https://aws.amazon.com/) and the teams behind its documentation
- [Boto3](https://github.com/boto/boto3) and [botocore](https://github.com/boto/botocore)
- [FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/), [pytest](https://docs.pytest.org/) and [Ruff](https://docs.astral.sh/ruff/)
- [Terraform](https://developer.hashicorp.com/terraform) and the [Terraform AWS provider](https://github.com/hashicorp/terraform-provider-aws)

## 🌐 Connect with me

- [Twitter](https://twitter.com/manthan_ank)
- [LinkedIn](https://www.linkedin.com/in/manthanank)
- [Facebook](https://www.facebook.com/manthanank/)
- [Instagram](https://www.instagram.com/manthan_ank/)
- [YouTube](https://www.youtube.com/@manthanank)
- [GitHub](https://github.com/manthanank)

## ☕ Support

If you like this learning repository and find it useful, consider buying me a coffee or sponsoring me through GitHub Sponsors. Your support helps me keep these guides up to date. Thank you!

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-donate-FFDD00?logo=buymeacoffee&logoColor=000)](https://www.buymeacoffee.com/manthanank)

[![Sponsor Me](https://img.shields.io/badge/Sponsor-GitHub-green?logo=github)](https://github.com/sponsors/manthanank)

---

Show your support by 🌟 the repository.
