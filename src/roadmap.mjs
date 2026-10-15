/**
 * The Learning Hub - Amazon Web Services (AWS) Solutions Architecture & SRE Roadmap
 */

export const AWS_STAGES = [
  {
    stageNumber: 1,
    title: "Global Infrastructure, IAM & Security Governance",
    domainFocus: "Regions, Availability Zones, Edge locations, AWS Organizations, SCPs, IAM Policy evaluation logic",
    completed: true,
    keyTopics: ["Explicit Deny Overrides", "AWS Organizations Service Control Policies", "Multi-Account AWS Control Tower", "KMS Customer Managed Keys (CMK)"]
  },
  {
    stageNumber: 2,
    title: "Networking, VPC Architecture & Hybrid Connectivity",
    domainFocus: "VPCs, Public/Private subnets, Route Tables, NAT Gateways, Security Groups, Transit Gateway, Direct Connect",
    completed: true,
    keyTopics: ["VPC 5 Reserved IP Addresses", "Stateful SGs vs Stateless NACLs", "Transit Gateway Hub-and-Spoke", "VPC Flow Logs & Traffic Mirroring"]
  },
  {
    stageNumber: 3,
    title: "Compute Platforms: EC2, ECS & EKS",
    domainFocus: "EC2 instance types, Auto Scaling Groups, Launch Templates, ECS Fargate serverless containers, Amazon EKS",
    completed: true,
    keyTopics: ["EC2 Spot vs On-Demand vs Savings Plans", "Target Tracking Auto Scaling", "ECS Task Definitions & IAM Roles", "EKS Managed Node Groups & Karpenter"]
  },
  {
    stageNumber: 4,
    title: "Storage & Databases: S3, EBS, Aurora & DynamoDB",
    domainFocus: "S3 storage tiers & lifecycle, EBS gp3/io2 volumes, Amazon Aurora serverless v2, DynamoDB single-table design",
    completed: true,
    keyTopics: ["S3 Intelligent-Tiering & Multipart Uploads", "DynamoDB RCU/WCU Capacity Math", "Global Secondary Indexes (GSI)", "Aurora Global Databases"]
  },
  {
    stageNumber: 5,
    title: "Event-Driven & Serverless Systems",
    domainFocus: "AWS Lambda execution environment, EventBridge event bus, SQS DLQ poison message handling, SNS fanout",
    completed: true,
    keyTopics: ["Lambda Cold Starts & SnapStart", "SQS Visibility Timeout & Dead-Letter Queues", "EventBridge Schema Registry", "Step Functions Distributed Workflows"]
  },
  {
    stageNumber: 6,
    title: "Edge Delivery, CDN & Application Gateways",
    domainFocus: "CloudFront edge caching, Route 53 latency/geolocation routing, AWS WAF rate-limiting, ALB vs NLB",
    completed: true,
    keyTopics: ["CloudFront Origin Request Policies", "Route 53 DNS Failover Checks", "ALB Path-Based Routing", "AWS Shield DDoS Protection"]
  },
  {
    stageNumber: 7,
    title: "Staff Cloud Solutions Architect Interview Handbook",
    domainFocus: "Well-Architected Framework (6 Pillars), multi-region disaster recovery (Pilot Light vs Multi-Site Active-Active)",
    completed: true,
    keyTopics: ["RPO & RTO Disaster Recovery Calculus", "Cost Optimization FinOps", "Chaos Engineering via AWS Fault Injection", "Staff Architect Scenarios"]
  }
];

export function getCompletedCount() {
  return AWS_STAGES.filter(s => s.completed).length;
}

export function getProgressPercentage() {
  return Math.round((getCompletedCount() / AWS_STAGES.length) * 100);
}
