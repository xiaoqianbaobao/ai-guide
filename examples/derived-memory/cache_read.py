"""Offline cache-read exercise; no real authentication or distributed consistency."""
from memory_access import Memory, Principal, SourceVersion, read_memory


class AuthorityUnavailable(Exception):
    """The current source/permission snapshot could not be obtained."""


class CachedMemoryStore:
    def __init__(self, load_snapshot):
        self._load_snapshot = load_snapshot
        self._entries = {}

    def put(self, key, memory):
        self._entries[(memory.tenant, key)] = memory

    def read(self, principal, key):
        memory = self._entries.get((principal.tenant, key))
        if memory is None:
            return None
        try:
            # The callback must provide a trusted, current, internally consistent
            # snapshot; this local exercise cannot establish those properties.
            records = self._load_snapshot()
        except AuthorityUnavailable:
            return None  # Do not serve the prior authorized result on failure.
        return read_memory(principal, memory, records)


if __name__ == '__main__':
    user = Principal('a', 'u1')
    records = {('a', 'policy'): {'active': True, 'revision': 1, 'readers': {'u1'}}}
    cache = CachedMemoryStore(lambda: records)
    cache.put('answer', Memory('a', '虚构摘要', (SourceVersion('policy', 1),)))
    print('预热：', cache.read(user, 'answer'))
    records[('a', 'policy')]['readers'].clear()  # no invalidation event delivered
    print('事件丢失但已撤权：', cache.read(user, 'answer'))
