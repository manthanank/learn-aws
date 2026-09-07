import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

describe('AWS IAM Evaluation Logic', () => {
  function evaluateAccess(statements, requestedAction, requestedResource) {
    let explicitDeny = false;
    let explicitAllow = false;

    for (const stmt of statements) {
      const matchAction = stmt.action === '*' || stmt.action === requestedAction;
      const matchResource = stmt.resource === '*' || 
        stmt.resource === requestedResource || 
        (stmt.resource.endsWith('/*') && requestedResource.startsWith(stmt.resource.slice(0, -1)));

      if (matchAction && matchResource) {
        if (stmt.effect === 'Deny') {
          explicitDeny = true;
          break; // Explicit Deny immediately stops or overrides
        }
        if (stmt.effect === 'Allow') {
          explicitAllow = true;
        }
      }
    }

    if (explicitDeny) return 'DENIED';
    if (explicitAllow) return 'ALLOWED';
    return 'DENIED'; // Default Deny
  }

  it('proves explicit deny overrides explicit allow', () => {
    const policies = [
      { effect: 'Allow', action: 's3:GetObject', resource: 'arn:aws:s3:::finance-bucket/*' },
      { effect: 'Deny', action: 's3:GetObject', resource: 'arn:aws:s3:::finance-bucket/*' }
    ];
    assert.equal(evaluateAccess(policies, 's3:GetObject', 'arn:aws:s3:::finance-bucket/q4.pdf'), 'DENIED');
  });

  it('allows access only with explicit allow', () => {
    const policies = [
      { effect: 'Allow', action: 's3:PutObject', resource: 'arn:aws:s3:::uploads/*' }
    ];
    assert.equal(evaluateAccess(policies, 's3:PutObject', 'arn:aws:s3:::uploads/avatar.png'), 'ALLOWED');
    assert.equal(evaluateAccess(policies, 's3:DeleteObject', 'arn:aws:s3:::uploads/avatar.png'), 'DENIED');
  });
});

describe('AWS VPC Subnet IP Address Allocation', () => {
  function calculateUsableIPs(prefixLength) {
    if (prefixLength < 16 || prefixLength > 28) {
      throw new Error('VPC Subnet mask must be between /16 and /28');
    }
    const totalIPs = 2 ** (32 - prefixLength);
    // AWS reserves 5 IPs: Network (0), VPC Router (1), DNS Server (2), Future Use (3), Broadcast (255)
    return totalIPs - 5;
  }

  it('calculates usable IPs factoring in 5 AWS reserved addresses', () => {
    assert.equal(calculateUsableIPs(24), 251); // 256 - 5 = 251
    assert.equal(calculateUsableIPs(28), 11);  // 16 - 5 = 11
    assert.equal(calculateUsableIPs(20), 4091); // 4096 - 5 = 4091
  });
});

describe('DynamoDB Capacity Unit Provisioning', () => {
  function calculateRCUs(itemSizeBytes, itemsPerSecond, isStronglyConsistent = false) {
    const itemSizeKB = Math.ceil(itemSizeBytes / 1024);
    if (isStronglyConsistent) {
      // 1 RCU per 4KB strongly consistent read
      const rcuPerItem = Math.ceil(itemSizeKB / 4);
      return rcuPerItem * itemsPerSecond;
    } else {
      // 1 RCU per 8KB eventually consistent read (or 0.5 per 4KB)
      const rcuPerItem = Math.ceil(itemSizeKB / 4) * 0.5;
      return rcuPerItem * itemsPerSecond;
    }
  }

  function calculateWCUs(itemSizeBytes, itemsPerSecond) {
    const itemSizeKB = Math.ceil(itemSizeBytes / 1024);
    // 1 WCU per 1KB write
    return itemSizeKB * itemsPerSecond;
  }

  it('calculates RCUs for strongly consistent and eventually consistent reads', () => {
    // 6KB item, 100 reads/sec
    // 6KB rounded to next 4KB boundary = 8KB -> 2 RCUs (Strong), 1 RCU (Eventual)
    assert.equal(calculateRCUs(6144, 100, true), 200);
    assert.equal(calculateRCUs(6144, 100, false), 100);
  });

  it('calculates WCUs for write transactions', () => {
    // 3KB item, 50 writes/sec -> 3 * 50 = 150 WCUs
    assert.equal(calculateWCUs(3072, 50), 150);
  });
});

describe('SQS Dead-Letter Queue (DLQ) Threshold Logic', () => {
  function routeMessage(receiveCount, maxReceiveCount) {
    if (receiveCount >= maxReceiveCount) {
      return 'DEAD_LETTER_QUEUE';
    }
    return 'PRIMARY_QUEUE';
  }

  it('routes poison messages to DLQ when maxReceiveCount reached', () => {
    assert.equal(routeMessage(1, 3), 'PRIMARY_QUEUE');
    assert.equal(routeMessage(2, 3), 'PRIMARY_QUEUE');
    assert.equal(routeMessage(3, 3), 'DEAD_LETTER_QUEUE');
  });
});
