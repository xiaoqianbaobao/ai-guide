"""Connect two offline teaching exercises; this is not a security protocol.

The issuer and simulated downstream share a demonstration key in one process.
No real authentication, revocation, transport, key rotation, or trusted clock exists.
"""
import math

from authorized_downstream import sign_intent


def dispatch_authorized(service, identity, operation_id, downstream, key, *, lose_response=False):
    claim = service.claim_external_submission(identity, operation_id)
    if not claim['claimed']:
        return {'state': claim['state'], 'receipt': claim['receipt']}
    payload = claim['payload']
    # Rounding down cannot extend the recorded approval lifetime.
    expiry = math.floor(claim['approved_until'])
    signature = sign_intent(key, identity.tenant, operation_id, payload, expiry)
    try:
        downstream.create(identity.tenant, operation_id, payload, expiry, signature)
        if lose_response:
            raise TimeoutError('simulated lost response after write')
    except (TimeoutError, PermissionError):
        # Even a rejection leaves the caller uncertain in this simplified bridge.
        return {'state': 'unknown', 'receipt': None}
    return reconcile_authorized(service, identity, operation_id, downstream)


def reconcile_authorized(service, identity, operation_id, downstream):
    current = service.get_external_submission(identity, operation_id)
    if current['state'] == 'confirmed':
        return current
    if current['state'] != 'unknown':
        raise ValueError('only an unknown operation can be reconciled')
    try:
        found = downstream.lookup(identity.tenant, operation_id)
    except TimeoutError:
        return current
    if found is None:
        return current
    return service.confirm_external_submission(identity, operation_id, found['receipt'], found['digest'])
