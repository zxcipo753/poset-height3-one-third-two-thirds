"""Checks for chain/weak-order decompositions and the insertion lemma."""

from itertools import product
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
bits = suite['bits']
require = suite['require']


def construct(length, blocks):
    count = sum(len(block) for block in blocks)
    edges = [(place - 1, place) for place in range(1, length)]
    first = length
    for block in blocks:
        for offset, (left, right) in enumerate(block):
            vertex = first + offset
            edges.extend((earlier, vertex) for earlier in range(length, first))
            if left:
                edges.append((left - 1, vertex))
            if right != length:
                edges.append((vertex, right))
        first += len(block)
    lower = suite['closure'](length + count, edges)
    upper = suite['dual'](lower)
    chain_mask = (1 << length) - 1
    vertices = (index for block in blocks for index in block)
    for vertex, (left, right) in enumerate(vertices, length):
        require(lower[vertex] & chain_mask == (1 << left) - 1, 'left window')
        require(upper[vertex] & chain_mask == chain_mask ^ ((1 << right) - 1), 'right window')
    return lower


def window_checks():
    checked = 0
    tight = 0
    for length in range(1, 5):
        windows = [(left, right) for left in range(length + 1) for right in range(left, length + 1)]
        for first, second, third in product(windows, repeat=3):
            if not (first[0] < second[0] <= first[1] < second[1]):
                continue
            if third[0] < second[0] or third[1] < second[1]:
                continue
            lower = construct(length, ((first, second), (third,)))
            require(suite['exchange_cycle'](lower), ('missed forced cycle', lower))
            total, before = suite['counts'](lower)
            require(3 * suite['best'](total, before) >= total, 'window decomposition')
            checked += 1
            if second[0] == first[1]:
                tight += 1
                require(3 * before[length][second[0] - 1] >= total, 'tight window comparison')
    require(0 < tight < checked, 'both overlap regimes needed')
    for width in range(2, 9):
        first = tuple((index, index + width - 1) for index in range(width))
        second = tuple((index + width - 1, index + 2 * width - 2) for index in range(width))
        lower = construct(3 * width - 3, (first, second))
        require(suite['exchange_cycle'](lower), 'large touching windows')
        if width <= 6:
            total, before = suite['counts'](lower)
            require(3 * before[3 * width - 3][width - 2] >= total, 'large insertion comparison')
    return checked, tight


def insertion_checks():
    verified = 0
    for size in range(2, 7):
        for lower in suite['natural'](size):
            upper = suite['dual'](lower)
            total, before = suite['counts'](lower)
            for first in range(size):
                available = size - bin(lower[first] | upper[first]).count('1')
                for second in range(size):
                    if not 0 < before[first][second] < total:
                        continue
                    if lower[first] & ~lower[second] or upper[first] & ~upper[second]:
                        continue
                    extra = lower[second] & ~lower[first]
                    if any(lower[first] & ~lower[vertex] for vertex in bits(extra)):
                        continue
                    if not suite['chain'](lower, upper, extra):
                        continue
                    needed = bin(extra).count('1') + 1
                    require(before[first][second] * available >= total * needed, 'insertion lower bound')
                    verified += 1
    total, before = suite['counts']((0, 0, 1, 3))
    require(total == 5 and before[2][3] * 3 < 2 * total, 'missing predecessor-order control')
    return verified


if __name__ == '__main__':
    print('Windows (total, touching):', window_checks())
    print('Insertion bound instances:', insertion_checks())
