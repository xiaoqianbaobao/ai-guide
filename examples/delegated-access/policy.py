"""Offline authorization exercise; identity inputs are assumed already verified.

No HTTP authentication, identity federation, signature, durable storage or
production authorization infrastructure is implemented in this teaching code.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Principal:
    tenant: str
    user: str
    channel: str


def permitted(principal, action, resource_id, channels, users, resources):
    """Deny unless channel, user, action and explicit resource grant all match."""
    channel = channels.get((principal.tenant, principal.channel))
    user = users.get((principal.tenant, principal.user))
    resource = resources.get((principal.tenant, resource_id))
    if not channel or not user or not resource or not channel['active'] or not user['active']:
        return False
    if action not in channel['actions'] or action not in user['actions']:
        return False
    return action in resource['actions'] and principal.user in resource['allowed_users']


def demo():
    channels = {('org-a', 'portal'): {'active': True, 'actions': {'read'}}}
    users = {('org-a', 'reader'): {'active': True, 'actions': {'read', 'write'}},
             ('org-a', 'other'): {'active': True, 'actions': {'read'}}}
    resources = {('org-a', 'guide'): {'actions': {'read'}, 'allowed_users': {'reader'}}}
    for user in ('reader', 'other'):
        principal = Principal('org-a', user, 'portal')
        print(f'{user}:', permitted(principal, 'read', 'guide', channels, users, resources))


if __name__ == '__main__':
    demo()
