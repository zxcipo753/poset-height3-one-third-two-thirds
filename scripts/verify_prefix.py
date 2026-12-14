"""Search majority prefixes, using the full distribution of orders at an ideal cut."""

from functools import lru_cache
from math import factorial
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
bits = suite['bits']
require = suite['require']


def statistics(lower):
    size = len(lower)
    whole = (1 << size) - 1
    upper = suite['dual'](lower)
    inc = tuple(whole ^ (lower[vertex] | upper[vertex] | (1 << vertex)) for vertex in range(size))
    return whole, upper, inc


def cuts(lower, degree, stats):
    whole, upper, inc = stats
    allowed = sum(1 << vertex for vertex, mask in enumerate(inc) if bin(mask).count('1') < degree)
    movable = tuple(vertex for vertex in bits(allowed)
                    if not upper[vertex] & ~allowed and bin(upper[vertex]).count('1') < degree)
    filters = [0]
    for vertex in reversed(movable):
        filters.extend([mask | (1 << vertex) for mask in filters
                        if not upper[vertex] & ~mask and bin(mask).count('1') < degree])
    return [whole ^ mask for mask in filters]


def capacities(lower, degree, stats):
    whole, upper, inc = stats
    remaining = tuple(degree - bin(mask).count('1') for mask in inc)
    tops = tuple(mask | (1 << vertex) for vertex, mask in enumerate(upper))
    capacity = tuple(min(remaining[vertex] for vertex in bits(mask))
                     if bin(mask).count('1') <= degree else 0 for mask in tops)
    if not inc[0] and (not capacity[0] or len(lower) > degree - 2):
        return None
    for late in range(len(lower)):
        for early in bits(inc[late] & ((1 << late) - 1)):
            exclusive = upper[early] & ~upper[late]
            if not exclusive and not capacity[late] and suite['chain'](lower, upper, lower[late] & ~lower[early]):
                return None
            if lower[late] & ~lower[early]:
                continue
            if not suite['chain'](lower, upper, exclusive):
                continue
            if capacity[late] >= 2:
                continue
            if not capacity[late] or not exclusive:
                return None
            top = exclusive.bit_length() - 1
            if not capacity[top] or bin(tops[late] | tops[top]).count('1') > degree:
                return None
    return capacity


FIELD = factorial(20).bit_length()
MASK = (1 << FIELD) - 1


def shift(first, second):
    return FIELD * (second * (second - 1) // 2 + first)


@lru_cache(16384)
def inversions(last, greater):
    return sum(1 << shift(last, vertex) for vertex in bits(greater))


@lru_cache(65536)
def ways(restricted):
    if not restricted:
        return 1, 0
    present = 0
    nonmaximal = 0
    for vertex, down in enumerate(restricted):
        if down >= 0:
            present |= 1 << vertex
            nonmaximal |= down
    total, packed = 0, 0
    for last in bits(present & ~nonmaximal):
        rest = present ^ (1 << last)
        if last + 1 == len(restricted):
            smaller = restricted[:rest.bit_length()]
        else:
            smaller = restricted[:last] + (-1,) + restricted[last + 1:]
        count, partial = ways(smaller)
        total += count
        packed += partial + count * inversions(last, rest & ~((2 << last) - 1))
    return total, packed


def margins(lower, ideals, stats, capacity):
    whole, upper, inc = stats
    pairs = [(1 << first, 1 << second, shift(first, second)) for second in range(len(lower))
             for first in bits(inc[second] & ((1 << second) - 1))]
    bounds = [(1 << vertex, free) for vertex, free in enumerate(capacity) if 0 < free < 3]
    vectors = []
    for ideal in ideals:
        restricted = lower[:ideal.bit_length()]
        if ideal & (ideal + 1):
            restricted = tuple(down if ideal & (1 << vertex) else -1
                               for vertex, down in enumerate(restricted))
        total, packed = ways(restricted)
        vector = tuple(total if not ideal & second else
                       total - 3 * ((packed >> offset) & MASK) if ideal & first else -2 * total
                       for first, second, offset in pairs)
        omission = tuple(total * (free if ideal & bit else free - 3) for bit, free in bounds)
        vectors.append(vector + omission)
    return vectors


def possible(vectors):
    if not vectors or not vectors[0]:
        return True
    columns = []
    for column in zip(*vectors):
        if max(column) <= 0:
            return False
        if min(column) >= 0:
            continue
        positive = sum(1 << index for index, value in enumerate(column) if value > 0)
        for other, mask in columns:
            if mask & positive:
                continue
            low_num, low_den = 0, 1
            high_num, high_den = 1, 0
            for first, second in zip(column, other):
                if first > 0 and -second * high_den < first * high_num:
                    high_num, high_den = -second, first
                if second > 0 and second * low_den > -first * low_num:
                    low_num, low_den = second, -first
            if high_num * low_den >= low_num * high_den and low_den:
                require(all(low_num * first + low_den * second <= 0
                            for first, second in zip(column, other)), 'invalid separating weights')
                return False
        columns.append((column, positive))
    return True


def search(degree, limit):
    require(1 <= limit <= 20, 'count field width')
    frontier = [((), [0])]
    sizes = []
    for size in range(1, limit + 1):
        following = []
        tested = 0
        for prefix, ideals in frontier:
            for down in ideals:
                lower = prefix + (down,)
                stats = statistics(lower)
                capacity = capacities(lower, degree, stats)
                if capacity is None:
                    continue
                tested += 1
                new_cuts = cuts(lower, degree, stats)
                require(new_cuts[0] == stats[0], 'whole prefix must be tested first')
                vectors = margins(lower, new_cuts, stats, capacity)
                if stats[2][0] and all(value > 0 for value in vectors[0]):
                    raise ValueError(('potential counterexample', lower))
                if possible(vectors):
                    following.append((lower, new_cuts))
        sizes.append(len(following))
        print('depth', size, 'tested', tested, 'survivors', len(following), flush=True)
        frontier = following
        if not frontier:
            return sizes
    raise ValueError(('nonempty frontier', frontier[0][0]))


def controls():
    require(possible([(2, -1), (-1, 2)]), 'strictly feasible mixture lost')
    require(possible([(1, 0), (0, 1)]), 'zero endpoint in feasible mixture')
    require(not possible([(2, -1), (-2, 1)]), 'non-strict mixture accepted')
    require(not possible([(0,), (-1,)]), 'boundary column accepted')
    require(not possible([(2, -3), (-1, 1)]), 'infeasible mixture accepted')
    require(possible([(1,)]), 'positive singleton')
    example = (0, 0, 1, 0, 7)
    stats = statistics(example)
    rows = margins(example, cuts(example, 5, stats), stats, capacities(example, 5, stats))
    require(all(max(column) > 0 for column in zip(*rows)) and not possible(rows), 'joint cut control')
    for size in range(1, 6):
        for lower in suite['natural'](size):
            stats = statistics(lower)
            whole, upper, inc = stats
            capacity = capacities(lower, 5, stats)
            if capacity is None:
                continue
            ideals = cuts(lower, 5, stats)
            rows = margins(lower, ideals, stats, capacity)
            brute_ideals = [mask for mask in range(whole + 1)
                            if all(not lower[vertex] & ~mask for vertex in bits(mask))]
            require(sorted(ideals) == brute_ideals, 'full small ideal list')
            for ideal, row in zip(ideals, rows):
                vertices = list(bits(ideal))
                induced = suite['closure'](len(vertices), ((vertices.index(first), vertices.index(second))
                                          for second in vertices for first in bits(lower[second])))
                total, before = suite['counts'](induced)
                direct = []
                for second in range(size):
                    for first in range(second):
                        if lower[second] & (1 << first):
                            continue
                        if second not in vertices:
                            direct.append(total)
                        elif first not in vertices:
                            direct.append(-2 * total)
                        else:
                            direct.append(3 * before[vertices.index(first)][vertices.index(second)] - 2 * total)
                require(tuple(direct) == row[:len(direct)], 'packed count mismatch')
    require(cuts((0, 0, 0, 0, 0, 0), 5, statistics((0,) * 6)) == [63], 'saturated antichain')


if __name__ == '__main__':
    controls()
    result = search(5, 12)
    require(result == [1, 2, 7, 33, 229, 1406, 2965, 5103, 1451, 764, 373, 0], 'frontiers')
    print('Degree-five obstruction tree and controls passed.')
