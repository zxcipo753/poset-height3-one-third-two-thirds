"""Small common-rank ranges and the two order-statistic endpoint estimates."""

from fractions import Fraction
from itertools import product
from pathlib import Path
from runpy import run_path


prefix = run_path(str(Path(__file__).with_name('verify_prefix.py')))
suite = prefix['suite']
bits = suite['bits']
require = suite['require']


def orders(amount):
    for outside in suite['natural'](amount - 1):
        reverse = suite['dual'](outside)
        for split in range(amount):
            left = (1 << split) - 1
            right = ((1 << (amount - 1)) - 1) ^ left
            choices = []
            for partition in range(1 << (amount - 1)):
                down = left & partition
                up = right & partition
                if any(outside[vertex] & ~down for vertex in bits(down)):
                    continue
                if any(reverse[vertex] & ~up or down & ~outside[vertex] for vertex in bits(up)):
                    continue
                choices.append((down, up))
            for block in product(choices, repeat=amount):
                lower = outside[:split] + tuple(down for down, up in block)
                for vertex in range(split, amount - 1):
                    mask = (outside[vertex] & left) | ((outside[vertex] & right) << amount)
                    mask |= sum(1 << (split + index) for index, (_, up) in enumerate(block)
                                if up & (1 << vertex))
                    lower += (mask,)
                yield lower, split


def small():
    for amount, expected in ((2, 8), (3, 273), (4, 37960)):
        checked = 0
        best = Fraction(0)
        for lower, split in orders(amount):
            total, packed = prefix['ways'](lower)
            adjacent = range(split, split + amount - 1)
            forward = sum(total - ((packed >> prefix['shift'](first, first + 1)) & prefix['MASK'])
                          for first in adjacent)
            require(3 * forward <= 2 * (amount - 1) * total, ('adjacent sum', lower, split))
            best = max(best, Fraction(forward, total))
            if checked % 173 == 0:
                count, before = suite['counts'](lower)
                require(total == count and forward == sum(before[first][first + 1] for first in adjacent),
                        'alternate count')
            checked += 1
        require(checked == expected, 'small range enumeration')
        require(best == {2: Fraction(2, 3), 3: Fraction(4, 3), 4: Fraction(29, 15)}[amount],
                'small range extremum')
        print('Antichain', amount, 'patterns', checked, 'largest sum', best)


def endpoints():
    for amount in (9, 10):
        size = 2 * amount - 1
        rate = Fraction(size + 1, 4 * (size + 2))
        maximum = Fraction(0)
        for missing in range(size):
            mean = Fraction(missing, size + 1)
            square = Fraction(missing * (missing + 1), (size + 1) * (size + 2))
            price = Fraction(missing, size - missing)
            require(square <= rate * price, 'interior moment')
            maximum = max(maximum, mean + square / 2 - rate * price)
        require(rate * (size - amount) + 2 * maximum <= Fraction(amount - 1, 3), 'endpoint moment')
        print('Antichain', amount, 'endpoint allowance', maximum)
    require(Fraction(8, 4) + Fraction(5, 6) > Fraction(8, 3), 'coarse bound should fail for nine')
    total, before = suite['counts']((0, 0, 1, 1))
    require(3 * before[1][0] < total, 'two vertices in four positions are insufficient')


if __name__ == '__main__':
    small()
    endpoints()
