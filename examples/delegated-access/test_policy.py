import unittest
from policy import Principal, permitted


class DelegatedAccessTests(unittest.TestCase):
    def setUp(self):
        self.channels = {('a', 'portal'): {'active': True, 'actions': {'read'}}}
        self.users = {('a', 'u1'): {'active': True, 'actions': {'read', 'write'}},
                      ('a', 'u2'): {'active': True, 'actions': {'read'}}}
        self.resources = {('a', 'doc'): {'actions': {'read', 'write'}, 'allowed_users': {'u1'}}}

    def check(self, principal, action='read', resource='doc'):
        return permitted(principal, action, resource, self.channels, self.users, self.resources)

    def test_explicit_grant_permits_read_but_other_user_is_denied(self):
        self.assertTrue(self.check(Principal('a', 'u1', 'portal')))
        self.assertFalse(self.check(Principal('a', 'u2', 'portal')))

    def test_channel_ceiling_prevents_write_even_if_user_and_resource_allow(self):
        self.assertFalse(self.check(Principal('a', 'u1', 'portal'), 'write'))

    def test_same_user_id_in_different_tenant_does_not_inherit_grant(self):
        self.channels[('b', 'portal')] = {'active': True, 'actions': {'read'}}
        self.users[('b', 'u1')] = {'active': True, 'actions': {'read'}}
        self.assertFalse(self.check(Principal('b', 'u1', 'portal')))

    def test_disabled_or_unknown_subject_and_resource_fail_closed(self):
        self.users[('a', 'u1')]['active'] = False
        self.assertFalse(self.check(Principal('a', 'u1', 'portal')))
        self.users[('a', 'u1')]['active'] = True
        self.channels[('a', 'portal')]['active'] = False
        self.assertFalse(self.check(Principal('a', 'u1', 'portal')))
        self.assertFalse(self.check(Principal('a', 'u1', 'unknown')))
        self.assertFalse(self.check(Principal('a', 'u1', 'portal'), resource='unknown'))

    def test_revocation_takes_effect_on_next_decision(self):
        principal = Principal('a', 'u1', 'portal')
        self.assertTrue(self.check(principal))
        self.resources[('a', 'doc')]['allowed_users'].remove('u1')
        self.assertFalse(self.check(principal))


if __name__ == '__main__':
    unittest.main()
