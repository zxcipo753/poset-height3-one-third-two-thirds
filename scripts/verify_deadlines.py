"""Exact certificates for the simultaneous insertion of chosen minima."""

from fractions import Fraction
from itertools import combinations, permutations
from math import prod
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
require = suite['require']


def scores(times):
    scale = prod(times)
    multiplier = scale
    result = []
    for place in reversed(times):
        result.append((place + 1) * multiplier)
        multiplier = multiplier // place * (place + 1)
    return tuple(reversed(result)), scale


def cost_matrix(times):
    values, scale = scores(times)
    size = len(times)
    costs = [[0] * size for _ in times]
    for first, second in combinations(range(size), 2):
        ratio, remainder = divmod(scale * values[first], values[second])
        require(remainder == 0 and 0 < ratio <= scale, 'invalid scaled ratio')
        costs[first][second] = ratio
        costs[second][first] = 2 * scale - ratio
    return values, scale, costs


def certificate(times, weights, penalty, target):
    values, scale, costs = cost_matrix(times)
    size = len(times)
    full = (1 << size) - 1
    infinity = (2 * sum(weights) + 1) * scale
    states = [[infinity] * size for _ in range(full + 1)]
    for vertex in range(size):
        states[1 << vertex][vertex] = 0
    for mask in range(1, full):
        weight = weights[bin(mask).count('1') - 1]
        unused = tuple(suite['bits'](full ^ mask))
        for vertex in suite['bits'](mask):
            base = states[mask][vertex]
            for other in unused:
                new_mask = mask | (1 << other)
                amount = base + weight * costs[vertex][other]
                if amount < states[new_mask][other]:
                    states[new_mask][other] = amount
    minimum = min(amount + penalty * value for amount, value in zip(states[-1], values))
    require(3 * minimum >= (2 * sum(weights) + 3 * target) * scale, ('path certificate', times))
    return minimum, scale


def controls():
    for times in ((1, 2, 3), (1, 4, 5), (2, 4, 7), (1, 3, 4, 8), (3, 4, 5, 6)):
        size = len(times)
        initial = tuple(range(size, times[-1]))
        words = [initial]
        for vertex, place in enumerate(times):
            words = [word[:slot] + (vertex,) + word[slot:] for word in words for slot in range(place)]
        values, scale, costs = cost_matrix(times)
        require(len(words) == len(set(words)) == scale, 'insertion bijection')
        for first in range(size):
            require(2 * sum(word.index(first) + 1 for word in words) == values[first], 'mean rank')
            for second in range(size):
                count = sum(word.index(second) < word.index(first) for word in words)
                require(2 * count == costs[first][second], 'comparison formula')
        weights = (1, 2, 3)[:size - 1]
        direct = min(sum(weight * costs[first][second]
                         for weight, first, second in zip(weights, order, order[1:])) + values[order[-1]]
                     for order in permutations(range(size)))
        require(direct == certificate(times, weights, 1, -100)[0], 'permutation dynamic program')
    times = (1, 3, 6, 11, 20)
    try:
        certificate(times, (81, 108, 126, 138), 0, 0)
    except ValueError as error:
        require(error.args[0][0] == 'path certificate', 'negative control failed for wrong reason')
    else:
        raise ValueError('missing last-score penalty')
    require(Fraction(2 * 18, 21) > Fraction(46, 27), 'opposite-end bound')


def main():
    controls()
    tested = 0
    for times in combinations(range(1, 18), 4):
        certificate(times, (81, 108, 126), 8, 92)
        tested += 1
    require(tested == 2380, 'four-minimum enumeration')
    print('Four minima, uncompressed:', tested)
    tested = 0
    for interior in combinations(range(2, 24), 4):
        certificate((1,) + interior + (24,), (81, 108, 126, 138, 146), 0, 0)
        tested += 1
    require(tested == 7315, 'six-minimum enumeration')
    print('Six minima, compressed endpoints:', tested, flush=True)
    tested = 0
    for rest in combinations(range(2, 21), 4):
        certificate((1,) + rest, (243, 324, 378, 414), 16, 288)
        tested += 1
    require(tested == 3876, 'five-minimum enumeration')
    print('Five minima, compressed first endpoint:', tested)
    print('Deadline certificates and insertion controls passed.')


if __name__ == '__main__':
    main()
