"""Rational checks for the geometric reduction and independent finite controls."""

from fractions import Fraction
from math import factorial
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
bits = suite['bits']
require = suite['require']


def constants():
    left = Fraction(7283, 1000)
    right = Fraction(7284, 1000)
    require(2 * left**2 - 18 * left + 25 < 0 < 2 * right**2 - 18 * right + 25, 'root')
    value = Fraction(25, 9) * (1 - 1 / (2 * left)) + left / 9 - 1
    require(sum(value**power / factorial(power) for power in range(10)) > 3 * right / 2,
            'logarithmic majorant')
    ratio = Fraction(13, 9)
    sums = [sum(ratio**power for power in range(size)) for size in range(9)]
    require(sums[7] > 27 and sums[8] > 40 and ratio**8 > Fraction(7, 2), 'height three')
    require(sums[5] > 10 and ratio**5 > 2 and sums[4] > 7 and 9 * sums[4] > 64, 'height two')
    require(sums[6] < 24, 'packing alone must not rule out the last range')


def interval_controls():
    grid = 16
    intervals = [(start, stop) for start in range(grid) for stop in range(start + 1, grid + 1)]
    tight = False
    for left, right in intervals:
        for start, stop in intervals:
            width = right - left
            length = stop - start
            twice_area = (max(0, stop - left)**2 - max(0, stop - right)**2
                          - max(0, start - left)**2 + max(0, start - right)**2)
            error = (twice_area - width * length) * grid - (start + stop - left - right) * width * length
            limit = (grid - width) * (grid - length) * width * length
            require(abs(error) * grid <= limit, 'interval bound')
            if error * grid == limit > 0:
                tight = True
    require(tight, 'missing strict-improvement control')


def test_poset(lower):
    size = len(lower)
    whole = (1 << size) - 1
    upper = suite['dual'](lower)
    minima = list(vertex for vertex in range(size) if not lower[vertex])
    total, before = suite['counts'](lower)
    deletions = []
    for vertex in range(size):
        restricted = tuple(mask & ~(1 << vertex) for mask in lower)
        rest = whole ^ (1 << vertex)
        ways = {0: 1}
        for ideal in range(1, whole + 1):
            if ideal & ~rest:
                continue
            ways[ideal] = sum(ways[ideal ^ (1 << last)] for last in bits(ideal)
                              if not upper[last] & ideal and not restricted[last] & ~ideal)
        deletions.append(ways[rest])
    require(sum(deletions[vertex] for vertex in minima) == total, 'first probability sum')
    for subset in range(1, whole + 1):
        if all(not lower[vertex] & subset for vertex in bits(subset)):
            require(sum(deletions[vertex] for vertex in bits(subset)) <= total, 'antichain budget')
    paths = {0: 1}
    tails = {whole: 1}
    for ideal in reversed(range(whole)):
        tails[ideal] = sum(tails[ideal | (1 << vertex)] for vertex in bits(whole ^ ideal)
                           if not lower[vertex] & ~ideal)
    require(tails[0] == total, 'path count')
    earlier = [[0] * size for _ in lower]
    adjacency = [[0] * size for _ in lower]
    for ideal in range(whole):
        if ideal not in paths:
            continue
        place = 1 + bin(ideal).count('1')
        available = [vertex for vertex in bits(whole ^ ideal) if not lower[vertex] & ~ideal]
        for first in available:
            child = ideal | (1 << first)
            paths[child] = paths.get(child, 0) + paths[ideal]
            for other in range(size):
                if upper[other] & ideal:
                    earlier[other][first] += paths[ideal] * tails[child]
            for second in available:
                if first != second:
                    adjacency[first][second] += place * paths[ideal] * tails[child | (1 << second)]
    for first in range(size):
        for second in range(size):
            if first == second or (upper[first] | lower[first]) & (1 << second):
                continue
            numerator = before[first][second]
            require(total * adjacency[first][second] >= numerator * (total - numerator), 'ratio slope')
            if not lower[first]:
                require(adjacency[first][second] == numerator - earlier[first][second], 'slope identity')
                require(total * earlier[first][second] <= numerator**2, 'successor union')
    return earlier, total, before


def main():
    constants()
    interval_controls()
    tested = 0
    rejected = False
    for size in range(1, 6):
        for lower in suite['natural'](size):
            earlier, total, before = test_poset(lower)
            tested += 1
            for source, mask in enumerate(lower):
                for target in range(size):
                    if mask and 0 < before[source][target] < total:
                        if total * earlier[source][target] > before[source][target]**2:
                            rejected = True
    require(tested == 407, 'small poset enumeration')
    require(rejected, 'missing nonminimal negative control')
    print('Geometric constants, interval grid, exact ideal checks and controls passed:', tested)


if __name__ == '__main__':
    main()
