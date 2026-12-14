"""Integer potential certificates for antichains with a bounded slot range."""

from fractions import Fraction
from itertools import product
from pathlib import Path
from runpy import run_path


require = run_path(str(Path(__file__).with_name('verify_extensions.py')))['require']
SCALE = 10000
TABLE = {
    (5, 9): ((18242, 27161), (25000, 34928),
             ((37708, 2275, 36304), (48951, 0, 8761))),
    (6, 11): ((12053, 30224, 30997), (24648, 38387, 41969),
              ((50880, -18091, 0), (61729, -343, 0))),
    (7, 13): ((11126, 29712, 30977), (26267, 38860, 41369),
              ((55593, -12802, 0), (61623, -4450, 0), (61623, 0, 0))),
    (8, 15): ((11268, 27120, 31222, 31066), (23870, 36642, 41027, 40906),
              ((52085, -21438, 0), (61828, -16348, 0), (61828, -4969, 0))),
}


def expand(amount, row):
    constants, weights, features = row
    offset = amount - 1 - len(constants)
    constants = constants + constants[:offset][::-1]
    weights = weights + weights[:offset][::-1]
    profiles = [(0, 0, 0)] + list(features)
    for vertex in range(len(profiles), amount):
        slope, reciprocal, mixed = profiles[amount - 1 - vertex]
        profiles.append((slope, -reciprocal, mixed))
    return constants, weights, profiles


def context(frame, first, second):
    left, right = first
    start, stop = second
    below = max(0, min(left, stop + 1) - start)
    above = max(0, stop - max(right, start - 1))
    hit = stop - start + 1 - below - above
    linear, constant, mixed = 0, 0, 0
    for count, low, high in ((below, left + 1, right + 1), (hit, left, right + 1), (above, left, right)):
        centered = low + high + 1 - frame
        linear += count * centered * (high - low + 1)
        constant += count * frame
        mixed += count * centered
    return linear, constant, mixed


def evaluate(profile, data):
    return profile[0] * data[0] + profile[1] * data[1] + profile[2] * data[2]


def check(amount, frame, row):
    constants, weights, profiles = expand(amount, row)
    require(len(constants) == len(weights) == amount - 1 and min(weights) > 0, 'edge dimensions')
    require(sum(constants) > frame * SCALE, 'insufficient sum')
    require(profiles[0] == profiles[-1] == (0, 0, 0), 'telescoping endpoints')
    intervals = [(low, high) for low in range(frame - 1) for high in range(low, frame - 1)]
    tested = 0
    for first, second in product(intervals, repeat=2):
        left, right = first
        start, stop = second
        width = right - left + 1
        length = stop - start + 1
        total = width * length + max(0, min(right, stop) - max(left, start) + 1)
        forward = sum(max(0, stop - max(place, start) + 1) for place in range(left, right + 1))
        first_data = context(frame, first, second)
        second_data = context(frame, second, first)
        for edge, (base, weight) in enumerate(zip(constants, weights)):
            numerator = frame * (base * total + weight * (3 * forward - 2 * total))
            numerator += evaluate(profiles[edge], first_data) - evaluate(profiles[edge + 1], second_data)
            price = (2 if not edge else 1) * length + (2 if edge == amount - 2 else 1) * width
            require(2 * numerator <= frame * frame * SCALE * price, ('invalid edge', edge, first, second))
            tested += 1
    return tested


def controls():
    for frame in range(2, 8):
        intervals = [(low, high) for low in range(frame - 1) for high in range(low, frame - 1)]
        for first, second in product(intervals, repeat=2):
            words = []
            initial = list(range(frame - 2))
            for slot in range(second[0], second[1] + 1):
                smaller = initial[:slot] + ['second'] + initial[slot:]
                valid = []
                for index in range(len(smaller) + 1):
                    place = index - int(index > slot)
                    if first[0] <= place <= first[1]:
                        valid.append(index)
                for index in valid:
                    word = smaller[:index] + ['first'] + smaller[index:]
                    words.append((word.index('first') < word.index('second'), min(valid), max(valid)))
            direct = sum(result for result, _, _ in words)
            count = sum(max(0, second[1] - max(place, second[0]) + 1)
                        for place in range(first[0], first[1] + 1))
            require(count == direct, 'forward count')
            require(len(words) == (first[1] - first[0] + 1) * (second[1] - second[0] + 1)
                    + len(set(range(first[0], first[1] + 1)) & set(range(second[0], second[1] + 1))),
                    'total count')
            actual = (sum(low + high + 1 - frame for _, low, high in words),
                      sum(Fraction(frame, high - low + 1) for _, low, high in words),
                      sum(Fraction(low + high + 1 - frame, high - low + 1) for _, low, high in words))
            require(actual == context(frame, first, second), 'context by direct reinsertion')
    constants, weights, profiles = TABLE[5, 9]
    try:
        check(5, 9, ((99999, constants[1]), weights, profiles))
    except ValueError as error:
        require(error.args[0][0] == 'invalid edge', 'bad corruption control')
    else:
        raise ValueError('corrupt certificate accepted')


if __name__ == '__main__':
    controls()
    for (amount, frame), row in TABLE.items():
        print('Antichain', amount, 'frame', frame, 'integer inequalities', check(amount, frame, row))
