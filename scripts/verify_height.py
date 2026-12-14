"""Remaining height-three incidence patterns after the analytic reductions."""

from itertools import combinations, product
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
prefix = run_path(str(Path(__file__).with_name('verify_prefix.py')))
require = suite['require']
bits = suite['bits']


def transpose(rows, count):
    result = [0] * count
    for index, mask in enumerate(rows):
        for vertex in bits(mask):
            result[vertex] |= 1 << index
    return tuple(result)


def candidates(bottoms, tops, interior):
    bottom_range = range(1, 1 << bottoms)
    top_range = range(1, 1 << tops)
    types = tuple(product(bottom_range, top_range))
    pairs_below = tuple(combinations(range(bottoms), 2))
    pairs_above = tuple(combinations(range(tops), 2))
    orders = []
    for rows in product(top_range, repeat=bottoms):
        cols = transpose(rows, tops)
        if not all(cols):
            continue
        missing_below = [(early, late, 2 - bin(rows[early] & ~rows[late]).count('1'))
                         for early, late in pairs_below]
        missing_above = [(early, late, 2 - bin(cols[early] & ~cols[late]).count('1'))
                         for early, late in pairs_above]
        if any(needed > interior for _, _, needed in missing_below + missing_above):
            continue
        allowed = tuple((down, up) for down, up in types
                        if all(not up & ~rows[vertex] for vertex in bits(down)))
        orders.append((cols, missing_below, missing_above, allowed))
    for cols, missing_below, missing_above, allowed in orders:
        for middle in combinations(allowed, interior):
            accepted = True
            for early, late, needed in missing_below:
                if needed > 0 and sum(1 for down, up in middle
                                      if down & (1 << early) and not down & (1 << late)) < needed:
                    accepted = False
                    break
            if not accepted:
                continue
            for early, late, needed in missing_above:
                if needed > 0 and sum(1 for down, up in middle
                                      if up & (1 << early) and not up & (1 << late)) < needed:
                    accepted = False
                    break
            if not accepted:
                continue
            top_middle = transpose([up for down, up in middle], tops)
            lower = (0,) * bottoms + tuple(down for down, up in middle)
            lower += tuple(mask | (above << bottoms) for mask, above in zip(cols, top_middle))
            yield lower


def controls():
    require(list(candidates(1, 1, 0)) == [(0, 1)], 'one edge')
    require(list(candidates(1, 1, 1)) == [(0, 1, 3)], 'three-chain')
    require(not list(candidates(1, 1, 2)), 'identical middle types must be omitted')
    identical = (0, 1, 1, 7)
    total, before = suite['counts'](identical)
    require(2 * before[1][2] == total, 'twin swap')
    require(not list(candidates(2, 1, 0)), 'exchange negative control')
    require(not packed_witness(1, 0, 3), 'chain cannot have a witness')
    require(packed_witness(3, 1, 2), 'inclusive threshold lost')
    require(not packed_witness(4, 1, 2), 'quarter accepted')


def packed_witness(total, packed, size):
    for _ in range(size * (size - 1) // 2):
        if total <= 3 * (packed & prefix['MASK']) <= 2 * total:
            return True
        packed >>= prefix['FIELD']
    return False


def main():
    controls()
    checked = 0
    nonchains = 0
    forced = 0
    for bottoms in range(1, 4):
        for tops in range(1, bottoms + 1):
            for interior in range(5):
                subtotal = 0
                for lower in candidates(bottoms, tops, interior):
                    subtotal += 1
                    checked += 1
                    total, packed = prefix['ways'](lower)
                    if total == 1:
                        require(bottoms == tops == 1 and interior <= 1, 'unexpected chain')
                        continue
                    nonchains += 1
                    require(packed_witness(total, packed, len(lower)), ('potential counterexample', lower))
                    if suite['exchange_cycle'](lower):
                        forced += 1
                    else:
                        alternate, before = suite['counts'](lower)
                        require(alternate == total and 3 * suite['best'](total, before) >= total,
                                ('independent path check', lower))
                if subtotal:
                    print('Bottom, top, middle:', bottoms, tops, interior, 'tested', subtotal, flush=True)
    require((checked, nonchains, forced) == (27514, 27512, 27085), 'enumeration control')
    print('Terminal patterns:', checked, 'counted nonchains:', nonchains, 'exchange certificates:', forced)


if __name__ == '__main__':
    main()
