"""Offline provenance exercise using fictional data, not a production access layer."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Principal:
    tenant: str
    user: str


@dataclass(frozen=True)
class SourceVersion:
    document_id: str
    revision: int


@dataclass(frozen=True)
class Memory:
    tenant: str
    text: str
    sources: tuple[SourceVersion, ...]


def read_memory(principal, memory, source_records):
    """Release a cached summary only if every recorded source remains accessible.

    source_records represents a trusted, current, single-snapshot lookup keyed by
    (tenant, document_id). A missing record stands for unknown, not permission.
    """
    if principal.tenant != memory.tenant or not memory.sources:
        return None
    for source in memory.sources:
        record = source_records.get((principal.tenant, source.document_id))
        if (record is None or not record['active'] or record['revision'] != source.revision
                or principal.user not in record['readers']):
            return None
    return memory.text


if __name__ == '__main__':
    person = Principal('org-a', 'user-a')
    summary = Memory('org-a', '示例摘要', (SourceVersion('doc-a', 1), SourceVersion('doc-b', 1)))
    documents = {('org-a', 'doc-a'): {'active': True, 'revision': 1, 'readers': {'user-a'}},
                 ('org-a', 'doc-b'): {'active': True, 'revision': 1, 'readers': {'user-a'}}}
    print('授权时：', read_memory(person, summary, documents))
    documents[('org-a', 'doc-b')]['readers'].clear()
    print('来源撤权后：', read_memory(person, summary, documents))
