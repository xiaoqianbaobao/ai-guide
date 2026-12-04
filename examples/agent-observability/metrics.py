"""Synthetic single-clock timing calculations; not a tracing SDK."""
from math import isfinite


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def coverage(run_start, run_end, spans):
    """Measure union of complete, same-clock spans within a run, in milliseconds."""
    if not _number(run_start) or not _number(run_end) or run_end <= run_start:
        raise ValueError('invalid run interval')
    intervals = []
    for start, end in spans:
        if not _number(start) or not _number(end) or not run_start <= start < end <= run_end:
            raise ValueError('span is invalid or outside the run')
        intervals.append((start, end))
    intervals.sort()
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    covered = sum(end - start for start, end in merged)
    return {'covered_ms': covered, 'unattributed_ms': (run_end - run_start) - covered}


def streaming_metrics(start, finish, first_content, output_tokens):
    """Return first-content latency and an approximate post-first-chunk rate."""
    if not _number(start) or not _number(finish) or finish <= start:
        raise ValueError('invalid request interval')
    if output_tokens is not None and (type(output_tokens) is not int or output_tokens < 0):
        raise ValueError('invalid output token count')
    if first_content is None:
        return {'ttfc_ms': None, 'approx_output_tokens_per_second': None}
    if not _number(first_content) or not start <= first_content <= finish:
        raise ValueError('first content outside request interval')
    generation_ms = finish - first_content
    return {'ttfc_ms': first_content - start,
            'approx_output_tokens_per_second': (output_tokens * 1000 / generation_ms
                                                 if output_tokens is not None and generation_ms > 0 else None)}


if __name__ == '__main__':
    print(coverage(0, 1000, [(100, 700), (400, 900)]))
    print(streaming_metrics(0, 1000, 200, 40))
