import unittest
from memory_access import Memory, Principal, SourceVersion, read_memory


class DerivedMemoryTests(unittest.TestCase):
    def setUp(self):
        self.principal = Principal('a', 'u1')
        self.memory = Memory('a', '合成摘要', (SourceVersion('one', 1), SourceVersion('two', 1)))
        self.records = {('a', 'one'): {'active': True, 'revision': 1, 'readers': {'u1'}},
                        ('a', 'two'): {'active': True, 'revision': 1, 'readers': {'u1'}}}

    def read(self):
        return read_memory(self.principal, self.memory, self.records)

    def test_both_sources_required_after_one_is_revoked(self):
        self.assertEqual(self.read(), '合成摘要')
        self.records[('a', 'two')]['readers'].remove('u1')
        self.assertIsNone(self.read())

    def test_revisions_and_withdrawal_invalidate_cached_summary(self):
        self.records[('a', 'one')]['revision'] = 2
        self.assertIsNone(self.read())
        self.records[('a', 'one')]['revision'] = 1
        self.records[('a', 'two')]['active'] = False
        self.assertIsNone(self.read())

    def test_missing_or_empty_provenance_is_denied(self):
        del self.records[('a', 'one')]
        self.assertIsNone(self.read())
        self.assertIsNone(read_memory(self.principal, Memory('a', '未知来源', ()), self.records))

    def test_same_user_name_different_tenant_does_not_grant_access(self):
        self.assertIsNone(read_memory(Principal('b', 'u1'), self.memory, self.records))

    def test_cache_cannot_be_shared_with_another_user(self):
        self.assertIsNone(read_memory(Principal('a', 'u2'), self.memory, self.records))


if __name__ == '__main__':
    unittest.main()
