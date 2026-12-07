"""Print three offline approval and reconciliation examples with fictional data."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from authorized_delivery import dispatch_authorized, reconcile_authorized
from authorized_downstream import AuthorizedDownstream
from service import IDENTITIES, Service


class Clock:
    def __init__(self):
        self.now = 1000

    def __call__(self):
        return self.now


class DelayedDownstream:
    """Simulate time passing between claim and the local downstream write."""
    def __init__(self, downstream, clock):
        self.downstream, self.clock = downstream, clock

    def create(self, *args, **kwargs):
        self.clock.now = 1300
        return self.downstream.create(*args, **kwargs)

    def lookup(self, *args, **kwargs):
        return self.downstream.lookup(*args, **kwargs)


def run_scenario(name):
    if name not in ('normal', 'expired', 'lost_response'):
        raise ValueError('unknown teaching scenario')
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        clock = Clock()
        key = b'demo-only-not-a-real-secret'
        service = Service(str(root / 'local.sqlite3'), clock=clock)
        remote = AuthorizedDownstream(str(root / 'remote.sqlite3'), key, clock=clock)
        operator = IDENTITIES['demo-support']
        reviewer = IDENTITIES['demo-support-reviewer']
        draft = service.create_draft(operator, '请核实退款')['draft_id']
        version = service.get_draft(reviewer, draft)['version']
        service.approve(reviewer, draft, version)
        service.prepare_external_submission(operator, draft, 'example-1')

        target = DelayedDownstream(remote, clock) if name == 'expired' else remote
        initial = dispatch_authorized(service, operator, 'example-1', target, key,
                                      lose_response=name == 'lost_response')
        exists = remote.lookup(operator.tenant, 'example-1') is not None
        # This is a separate status check, not a second write.
        checked = reconcile_authorized(service, operator, 'example-1', remote)
        return {'scenario': name, 'after_send': initial['state'],
                'downstream_record_exists': exists, 'after_reconcile': checked['state']}


if __name__ == '__main__':
    for scenario in ('normal', 'expired', 'lost_response'):
        print(json.dumps(run_scenario(scenario), ensure_ascii=False))
