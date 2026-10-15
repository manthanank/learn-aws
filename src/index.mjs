import { evaluateAccess } from './aws/iam-evaluator.mjs';
import { calculateUsableIPs, calculateRCUs, calculateWCUs, routeMessage } from './aws/cloud-math.mjs';
import { AWS_STAGES, getCompletedCount, getProgressPercentage } from './roadmap.mjs';

console.log('======================================================');
console.log('  The Learning Hub - Amazon Web Services (AWS) Architecture');
console.log('======================================================');
console.log('Topology: Multi-Region, Multi-AZ High Availability');
console.log('Framework: AWS Well-Architected 6 Pillars & Zero-Trust\n');

// 1. IAM Policy Engine Evaluation
console.log('--- 1. AWS IAM Policy Evaluation Simulator ---');
const samplePolicies = [
  { effect: 'Allow', action: 's3:GetObject', resource: 'arn:aws:s3:::production-assets/*' },
  { effect: 'Allow', action: 's3:PutObject', resource: 'arn:aws:s3:::production-assets/uploads/*' },
  { effect: 'Deny', action: 's3:GetObject', resource: 'arn:aws:s3:::production-assets/confidential/*' }
];

const reqAllow = evaluateAccess(samplePolicies, 's3:GetObject', 'arn:aws:s3:::production-assets/logo.png');
const reqDeny = evaluateAccess(samplePolicies, 's3:GetObject', 'arn:aws:s3:::production-assets/confidential/keys.pem');
const reqImplicit = evaluateAccess(samplePolicies, 's3:DeleteObject', 'arn:aws:s3:::production-assets/logo.png');

console.log(`  s3:GetObject on logo.png         -> ${reqAllow}`);
console.log(`  s3:GetObject on confidential/*   -> ${reqDeny} (Explicit Deny Overrides)`);
console.log(`  s3:DeleteObject on logo.png      -> ${reqImplicit} (Default Implicit Deny)`);

// 2. VPC Subnet IP Allocation
console.log('\n--- 2. VPC Subnet IP Address Calculator (AWS Reserved 5 IPs) ---');
[28, 24, 20, 16].forEach(cidr => {
  console.log(`  /${cidr} Subnet -> ${calculateUsableIPs(cidr)} usable IPs (out of ${2 ** (32 - cidr)} total)`);
});

// 3. DynamoDB Capacity Provisioning
console.log('\n--- 3. Amazon DynamoDB Provisioned Capacity Calculus ---');
const rcuStrong = calculateRCUs(6144, 100, true);
const rcuEventual = calculateRCUs(6144, 100, false);
const wcus = calculateWCUs(3072, 50);
console.log(`  6 KB items @ 100 reads/sec  -> ${rcuStrong} RCUs (Strong) | ${rcuEventual} RCUs (Eventual)`);
console.log(`  3 KB items @ 50 writes/sec  -> ${wcus} WCUs`);

// 4. SQS Dead-Letter Queue
console.log('\n--- 4. SQS Poison Message Dead-Letter Queue (DLQ) Routing ---');
[1, 2, 3, 4].forEach(attempt => {
  const dest = routeMessage(attempt, 3);
  console.log(`  Delivery Attempt #${attempt} -> Destination: [${dest}]`);
});

// 5. 7-Stage Pedagogical Roadmap
console.log('\n--- 5. 7-Stage AWS Solutions Architect Masterclass Roadmap ---');
for (const stage of AWS_STAGES) {
  const icon = stage.completed ? '[OK]' : '[..]';
  console.log(` ${icon} Stage ${stage.stageNumber}: ${stage.title}`);
  console.log(`      Focus: ${stage.domainFocus}`);
  console.log(`      Topics: ${stage.keyTopics.join(', ')}`);
}

const completed = getCompletedCount();
const percent = getProgressPercentage();
console.log('------------------------------------------------------');
console.log(`Progress: ${completed}/7 Stages Complete (${percent}%)`);
console.log('======================================================\n');
