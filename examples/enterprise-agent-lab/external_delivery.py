"""Local-only integration of approved intents with the mock HTTP downstream.

This demonstration assumes one worker and a fixed loopback service; it is not production code.
"""
def dispatch(service, identity, operation_id, downstream, *, lose_response=False):
    claim = service.claim_external_submission(identity, operation_id)
    if not claim['claimed']:
        return {'state': claim['state'], 'receipt': claim['receipt']}
    payload = claim['payload']
    try:
        receipt = downstream.create(operation_id, payload, lose_response=lose_response)
    except TimeoutError:
        return {'state': 'unknown', 'receipt': None}
    if receipt != operation_id:
        raise ValueError('unexpected downstream receipt')
    # A receipt alone does not prove what the downstream stored. Confirm from
    # an independent lookup; if it is unavailable, keep the outcome unknown.
    return reconcile(service, identity, operation_id, downstream)


def reconcile(service, identity, operation_id, downstream):
    current = service.get_external_submission(identity, operation_id)
    if current['state'] == 'confirmed':
        return current
    if current['state'] != 'unknown':
        raise ValueError('only an unknown operation can be reconciled')
    try:
        found = downstream.lookup(operation_id)
    except TimeoutError:
        return current
    if found is None:
        return current
    return service.confirm_external_submission(identity, operation_id, found['receipt'], found['digest'])
