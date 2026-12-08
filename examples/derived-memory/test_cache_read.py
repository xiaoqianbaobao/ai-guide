import unittest
from cache_read import AuthorityUnavailable, CachedMemoryStore
from memory_access import Memory, Principal, SourceVersion


class CacheReadTests(unittest.TestCase):
    def setUp(self):
        self.records = {('a', 'policy'): {'active': True, 'revision': 1, 'readers': {'u1'}}}
        self.cache = CachedMemoryStore(lambda: self.records)
        self.cache.put('answer', Memory('a', '虚构摘要', (SourceVersion('policy', 1),)))
        self.user = Principal('a', 'u1')

    def test_revocation_without_invalidation_event(self):
        self.assertEqual(self.cache.read(self.user, 'answer'), '虚构摘要')
        self.records[('a', 'policy')]['readers'].clear()
        self.assertIsNone(self.cache.read(self.user, 'answer'))

    def test_updated_or_withdrawn_source_blocks_old_entry(self):
        self.records[('a', 'policy')]['revision'] = 2
        self.assertIsNone(self.cache.read(self.user, 'answer'))
        self.records[('a', 'policy')]['revision'] = 1
        self.records[('a', 'policy')]['active'] = False
        self.assertIsNone(self.cache.read(self.user, 'answer'))

    def test_authority_unavailable_does_not_use_previous_grant(self):
        self.assertEqual(self.cache.read(self.user, 'answer'), '虚构摘要')
        def unavailable():
            raise AuthorityUnavailable()
        self.cache._load_snapshot = unavailable
        self.assertIsNone(self.cache.read(self.user, 'answer'))

    def test_cache_key_does_not_grant_user_or_other_tenant_access(self):
        self.assertIsNone(self.cache.read(Principal('a', 'u2'), 'answer'))
        self.assertIsNone(self.cache.read(Principal('b', 'u1'), 'answer'))
        self.assertEqual(self.cache.read(self.user, 'answer'), '虚构摘要')

    def test_missing_source_or_empty_provenance_denied(self):
        self.records.clear()
        self.assertIsNone(self.cache.read(self.user, 'answer'))
        self.cache.put('empty', Memory('a', '无来源', ()))
        self.assertIsNone(self.cache.read(self.user, 'empty'))


if __name__ == '__main__':
    unittest.main()
