/**
 * AWS IAM Policy Evaluation Simulator
 */

export function evaluateAccess(statements, requestedAction, requestedResource) {
  let explicitDeny = false;
  let explicitAllow = false;

  for (const stmt of statements) {
    const matchAction = stmt.action === '*' || stmt.action === requestedAction;
    const matchResource =
      stmt.resource === '*' ||
      stmt.resource === requestedResource ||
      (stmt.resource.endsWith('/*') && requestedResource.startsWith(stmt.resource.slice(0, -1)));

    if (matchAction && matchResource) {
      if (stmt.effect === 'Deny') {
        explicitDeny = true;
        break; // Explicit Deny immediately stops evaluation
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
