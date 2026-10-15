/**
 * AWS Infrastructure & Capacity Calculations
 */

export function calculateUsableIPs(prefixLength) {
  if (prefixLength < 16 || prefixLength > 28) {
    throw new Error('VPC Subnet mask must be between /16 and /28');
  }
  const totalIPs = 2 ** (32 - prefixLength);
  // AWS reserves 5 IPs: Network (0), VPC Router (1), DNS Server (2), Future Use (3), Broadcast (255)
  return totalIPs - 5;
}

export function calculateRCUs(itemSizeBytes, itemsPerSecond, isStronglyConsistent = false) {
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

export function calculateWCUs(itemSizeBytes, itemsPerSecond) {
  const itemSizeKB = Math.ceil(itemSizeBytes / 1024);
  // 1 WCU per 1KB write
  return itemSizeKB * itemsPerSecond;
}

export function routeMessage(receiveCount, maxReceiveCount) {
  if (receiveCount >= maxReceiveCount) {
    return 'DEAD_LETTER_QUEUE';
  }
  return 'PRIMARY_QUEUE';
}
