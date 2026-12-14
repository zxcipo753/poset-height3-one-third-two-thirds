"""Exact finite checks for the claims in PROOF.md. No third-party dependencies."""

from functools import lru_cache
from itertools import permutations


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def closure(size, edges):
    lower = [0] * size
    for source, target in edges:
        require(0 <= source < size and 0 <= target < size, 'vertex out of bounds')
        lower[target] |= 1 << source
    for pivot in range(size):
        for target in range(size):
            if lower[target] & (1 << pivot):
                lower[target] |= lower[pivot]
    require(not any(mask & (1 << vertex) for vertex, mask in enumerate(lower)), 'cycle')
    return tuple(lower)


def dual(lower):
    upper = [0] * len(lower)
    for target, mask in enumerate(lower):
        for source in bits(mask):
            upper[source] |= 1 << target
    return tuple(upper)


def counts(lower):
    size = len(lower)
    whole = (1 << size) - 1
    levels = [{0: 1}]
    for depth in range(size):
        next_level = {}
        for ideal, ways in levels[depth].items():
            for vertex in bits(whole ^ ideal):
                if not lower[vertex] & ~ideal:
                    child = ideal | (1 << vertex)
                    next_level[child] = next_level.get(child, 0) + ways
        levels.append(next_level)
    require(whole in levels[-1], 'no extension')
    total = levels[-1][whole]
    before = [[0] * size for _ in range(size)]
    suffix = {whole: 1}
    for level in reversed(levels[:-1]):
        smaller = {}
        for ideal, ways in level.items():
            completions = 0
            for vertex in bits(whole ^ ideal):
                if lower[vertex] & ~ideal:
                    continue
                tail = suffix[ideal | (1 << vertex)]
                completions += tail
                for source in bits(ideal):
                    before[source][vertex] += ways * tail
            smaller[ideal] = completions
        suffix = smaller
    require(suffix[0] == total, 'inconsistent path counts')
    for first in range(size):
        for second in range(first):
            require(before[first][second] + before[second][first] == total, 'pair count')
            if lower[first] & (1 << second):
                require(before[first][second] == 0, 'violated precedence')
    return total, before


def brute_counts(lower):
    size = len(lower)
    total = 0
    before = [[0] * size for _ in range(size)]
    for order in permutations(range(size)):
        ideal = 0
        for vertex in order:
            if lower[vertex] & ~ideal:
                break
            ideal |= 1 << vertex
        else:
            total += 1
            for place, first in enumerate(order):
                for second in order[place + 1:]:
                    before[first][second] += 1
    return total, before


def best(total, before):
    return max((min(number, total - number) for row in before for number in row), default=0)


def natural(size):
    if not size:
        yield ()
        return
    for lower in natural(size - 1):
        for mask in range(1 << (size - 1)):
            if all(not lower[vertex] & ~mask for vertex in bits(mask)):
                yield lower + (mask,)


def chain(lower, upper, mask):
    return all(not mask & ~(lower[vertex] | upper[vertex] | (1 << vertex))
               for vertex in bits(mask))


def exchange_cycle(lower):
    upper = dual(lower)
    forced = list(lower)
    for down, up in ((lower, upper), (upper, lower)):
        for first in range(len(down)):
            for second in range(len(down)):
                if first == second or (down[first] | up[first]) & (1 << second):
                    continue
                if down[first] & ~down[second]:
                    continue
                if chain(lower, upper, up[second] & ~up[first]):
                    if down is lower:
                        forced[second] |= 1 << first
                    else:
                        forced[first] |= 1 << second
    for pivot in range(len(lower)):
        for vertex in range(len(lower)):
            if forced[vertex] & (1 << pivot):
                forced[vertex] |= forced[pivot]
    return any(mask & (1 << vertex) for vertex, mask in enumerate(forced))


def sp_distance(lower):
    upper = dual(lower)
    whole = (1 << len(lower)) - 1

    @lru_cache(None)
    def series_parallel(mask):
        if not mask & (mask - 1):
            return True
        for complement in (0, whole):
            pending = mask & -mask
            seen = 0
            while pending:
                bit = pending & -pending
                vertex = bit.bit_length() - 1
                seen |= bit
                pending = (pending | ((lower[vertex] | upper[vertex]) ^ complement)) & mask & ~seen
            if seen != mask:
                return series_parallel(seen) and series_parallel(mask ^ seen)
        return False

    return min(len(lower) - bin(mask).count('1') for mask in range(whole, -1, -1)
               if series_parallel(mask))


def named_examples():
    for size in range(10, 21):
        yield 'Fibonacci', closure(size, ((first, second) for first in range(size)
                                         for second in range(first + 2, size)))
    for width in (3, 4, 5):
        yield 'crown', closure(2 * width, ((first, width + second) for first in range(width)
                                          for second in (first, (first + 1) % width)))
        yield 'semiorder', closure(3 * width, ((first, second) for first in range(3 * width)
                                               for second in range(first + width, 3 * width)))
    yield 'ordinal thirds', closure(12, [(3 * block, 3 * block + 1) for block in range(4)] +
                                    [(first, second) for first in range(12) for second in range(12)
                                     if first // 3 < second // 3])
    yield 'broken rungs', closure(16, [(index, index + 2) for index in range(14)] +
                                  [(index, index + 3) for index in (0, 3, 7, 10)])


def controls():
    try:
        closure(2, [(0, 1), (1, 0)])
    except ValueError as error:
        require(str(error) == 'cycle', 'wrong rejection')
    else:
        raise ValueError('cycle accepted')
    total, before = counts((0, 1, 3))
    require(total == 1 and not best(total, before), 'chain is not a positive example')
    total, before = counts((0, 1, 0))
    require(total == 3 and best(total, before) == 1, 'strict thirds would be false')
    stalled = (0, 1, 0, 1, 3, 13, 63, 7)
    total, before = counts(stalled)
    require(sp_distance(stalled) == 2 and not exchange_cycle(stalled), 'exchange control')
    require(total == 107 and best(total, before) == 44, 'stalled is not a counterexample')
    fork = (0, 0, 2, 2, 0, 17, 11, 11)
    total, before = counts(fork)
    require(dual(fork)[1] & ~dual(fork)[0] == 12, 'exclusive fork')
    require((total, before[0][1], before[2][0], before[3][0], before[2][3]) ==
            (664, 216, 116, 204, 184), 'two-branch control')
    shared = (0, 0, 0, 0, 7, 7)
    total, before = counts(shared)
    first_counts = [counts(tuple(mask & ~(1 << vertex) for mask in shared))[0] // len(shared)
                    for vertex in (0, 3)]
    require((total, before[0][3], first_counts) == (72, 48, [20, 12]), 'odds control')
    for name, lower in named_examples():
        total, before = counts(lower)
        require(3 * best(total, before) >= total, name)
        if name == 'Fibonacci':
            fibonacci = [0, 1]
            for _ in lower:
                fibonacci.append(sum(fibonacci[-2:]))
            require(total == fibonacci[-1], name)
            for index in range(len(lower) - 1):
                require(before[index + 1][index] == fibonacci[index + 1] * fibonacci[len(lower) - index - 1], name)
            middle = len(lower) // 2
            require(3 * before[middle][middle - 1] < total, 'interior comparison is not enough')
        if name == 'ordinal thirds':
            require(total == 81 and 3 * best(total, before) == total, name)


def main():
    controls()
    for size, expected in enumerate((1, 2, 7, 40, 357, 4824), 1):
        tested = 0
        deletion = 0
        for lower in natural(size):
            tested += 1
            total, before = counts(lower)
            if size <= 5:
                require((total, before) == brute_counts(lower), 'independent enumeration')
            if total == 1:
                continue
            require(3 * best(total, before) >= total, ('thirds', lower))
            if sp_distance(lower) <= 1:
                deletion += 1
                require(exchange_cycle(lower), ('missing exchange certificate', lower))
        require(tested == expected, 'natural labeling enumeration')
        print('size', size, 'tested', tested, 'SP deletion <= 1 nonchains', deletion)
    print('Exact counts, independent checks, named examples and controls passed.')


if __name__ == '__main__':
    main()
