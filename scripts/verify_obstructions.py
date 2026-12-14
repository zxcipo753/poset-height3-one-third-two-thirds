"""Adversarial controls for the structural theorems, with exact extension counts."""

from itertools import combinations
from pathlib import Path
from runpy import run_path


suite = run_path(str(Path(__file__).with_name('verify_extensions.py')))
require = suite['require']
bits = suite['bits']


def joined(lower, exit_vertex, upper):
    require(not suite['dual'](lower)[exit_vertex] and not upper[0], 'invalid bridge')
    all_lower = (1 << len(lower)) - 1
    return lower + tuple(((mask << len(lower)) | all_lower) ^ (1 << exit_vertex if index == 0 else 0)
                         for index, mask in enumerate(upper))


def hard_examples(width):
    base = (0, 1, 0, 1, 3, 13, 63, 7)
    prefix = joined(joined(base, 6, base), 14, base)
    cap = suite['closure'](2 * width, [(vertex, width + (vertex + offset) % width)
                                       for vertex in range(width) for offset in (0, 1, 3)])
    return joined(prefix, 22, cap)


def no_modules(lower, upper):
    full = (1 << len(lower)) - 1
    for first, second in combinations(range(len(lower)), 2):
        visited = 1 << first
        pending = 1 << second
        while pending:
            vertex = (pending & -pending).bit_length() - 1
            visited |= 1 << vertex
            pending = (pending | (lower[vertex] ^ lower[first]) | (upper[vertex] ^ upper[first])) & ~visited
        if visited != full:
            return False
    return True


def distinguishable(lower, upper):
    colors = [0] * len(lower)
    for _ in lower:
        classes = {}
        new_colors = []
        for vertex in range(len(lower)):
            signature = (colors[vertex], tuple(sorted(colors[item] for item in bits(lower[vertex]))),
                         tuple(sorted(colors[item] for item in bits(upper[vertex]))))
            new_colors.append(classes.setdefault(signature, len(classes)))
        if colors == new_colors:
            break
        colors = new_colors
    return len(set(colors)) == len(lower)


def local(lower, upper):
    return sum(not mask for mask in lower) >= 2 and all(
        len(lower) - 1 - bin(down | up).count('1') <= 5
        for down, up in zip(lower, upper) if bin(down).count('1') <= 15)


def main():
    cycle = (0, 1, 3, 3, 7, 0, 0, 7, 64, 95, 215, 23)
    total, before = suite['counts'](cycle)
    triple = before[3][4], before[4][5], before[5][3]
    require((total, triple) == (49752, (24912, 25116, 25038)), 'cycle counts')
    require(2 * min(triple) > total and 3 * max(triple) < 2 * total, 'ordinary majority cycle')
    twins = (0, 0, 3)
    require(not no_modules(twins, suite['dual'](twins)), 'module negative control')
    require(not distinguishable(twins, suite['dual'](twins)), 'symmetry negative control')
    require(not local((0,) * 7, (0,) * 7), 'unbounded bottom negative control')
    for width in (9, 10, 11, 13, 17):
        lower = hard_examples(width)
        upper = suite['dual'](lower)
        edges = [(first, second) for second, mask in enumerate(lower) for first in bits(mask)]
        require(suite['closure'](len(lower), edges) == lower, 'not transitive')
        require(local(lower, upper) and not local(upper, lower), 'one-sided hypothesis')
        require(no_modules(lower, upper), 'proper module')
        require(distinguishable(lower, upper), 'color refinement failed')
        require(not suite['exchange_cycle'](lower), 'unexpected exchange certificate')
        require(all(lower[vertex] < 1 << 24 for vertex in range(24, 24 + width)), 'antichain')
        if width <= 11:
            total, before = suite['counts'](lower)
            require(total <= 3 * before[1][2] <= 2 * total, 'explicit comparison')
            print('Vertices', len(lower), 'antichain', width, 'pair (1,2)', before[1][2], '/', total)
    print('Local hypothesis, indecomposability, asymmetry, exchange and cycle controls passed.')


if __name__ == '__main__':
    main()
