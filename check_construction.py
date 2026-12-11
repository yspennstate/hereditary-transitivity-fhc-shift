"""Exact finite checks of the height lemma and the shift identities."""

import random
from fractions import Fraction


SEED = 45002
MAX_TIME = 2**16
WORD_DEPTH = 8
PERIOD_LIMIT = 12


def words(depth):
    result = [(0,)]
    for level in range(1, depth + 1):
        previous = result[-1]
        result.append(previous + (level,) * level + previous)
    return result


def check_word_gaps(word_list):
    word = word_list[-1]
    pairs = 0
    for level in range(1, len(word_list)):
        low = word_list[level - 1]
        eligible = [
            end for end in range(level, len(word) + 1)
            if min(word[end - level:end]) >= level
        ]
        assert eligible[0] == len(low) + level
        assert all(right - left <= len(low) + level
                   for left, right in zip(eligible, eligible[1:]))
        for larger_word in word_list[level - 1:]:
            start = len(larger_word) - len(low)
            assert larger_word[start:] == low
            assert max(larger_word[start:]) < level
            for scale in (0, 1, 7):
                earlier = 2**scale - 1
                last = 2**(scale + len(low)) - 1
                assert Fraction(earlier, last) <= Fraction(1, 2**len(low))
        pairs += len(eligible)
    return pairs


def raw_height(word, index):
    return word[index.bit_length() - 1] if index else 0


def check_smoothing(word, sample):
    raw = [raw_height(word, index) for index in range(MAX_TIME + 33)]
    height = raw.copy()
    for index in range(1, len(height)):
        height[index] = min(height[index], height[index - 1] + 1)
    for index in range(len(height) - 2, -1, -1):
        height[index] = min(height[index], height[index + 1] + 1)

    assert height[0] == 0
    assert all(0 <= low <= high for low, high in zip(height, raw))
    assert all(abs(left - right) <= 1 for left, right in zip(height, height[1:]))
    positions = {0, 1, MAX_TIME - 1, MAX_TIME}
    for exponent in range(1, 17):
        positions.update(range(2**exponent - 2, 2**exponent + 3))
    positions.update(sample.randrange(MAX_TIME + 1) for _ in range(100))
    for index in positions:
        radius = raw[index]
        # The competitor m = n makes more distant terms irrelevant.
        direct = min(
            raw[other] + abs(index - other)
            for other in range(max(0, index - radius), index + radius + 1)
        )
        assert height[index] == direct

    intervals = 0
    for level in range(1, 4):
        for end in range(level, 17):
            if min(word[end - level:end]) < level:
                continue
            for support in (0, 1, 3):
                cutoff = 2**end
                start = 2**(end - level) + level
                finish = cutoff - 1 - level - support
                if start > finish:
                    continue
                assert (start - 1) + (cutoff - finish) == 2**(end - level) + 2*level + support
                assert min(height[start:finish + support + 1]) >= level
                intervals += 1
    return len(positions), intervals


def check_periodic_gaps():
    counts = 0
    for level in range(1, PERIOD_LIMIT):
        period = 2**(2*level + 2)
        for large in range(level + 1, PERIOD_LIMIT + 1):
            large_period = 2**(2*large + 2)
            left = large_period // 2
            right = left + period // 2
            for candidate in range(level, PERIOD_LIMIT + 5):
                candidate_period = 2**(2*candidate + 2)
                next_end = (left // candidate_period + 1) * candidate_period
                assert next_end - candidate > right
                counts += 1
    return counts


def check_operator(sample):
    cases = 200
    for _ in range(cases):
        support = sample.randrange(6)
        time = sample.randrange(support + 1, support + 9)
        size = time + support + 1
        original = [Fraction(1)]
        enlarged = [Fraction(1)]
        height = 0
        for _ in range(1, size):
            original.append(original[-1] * sample.choice((Fraction(1, 2), 1, 2)))
            height = max(0, height + sample.choice((-1, 0, 1)))
            enlarged.append(max(original[-1], Fraction(2**height)))
        assert all(right <= 2*left for left, right in zip(enlarged, enlarged[1:]))
        x = [Fraction(sample.randrange(-5, 6)) for _ in range(size)]
        dx = [original[j] * x[j] / enlarged[j] for j in range(size)]
        target = [Fraction(sample.randrange(-5, 6)) for _ in range(support + 1)]
        for j in range(support + 1):
            transferred = enlarged[time + j] * dx[time + j] / enlarged[j]
            original_image = original[time + j] * x[time + j] / original[j]
            assert transferred == original[j] * original_image / enlarged[j]
            correction = enlarged[j] * target[j] / enlarged[time + j]
            assert enlarged[time + j] * correction / enlarged[j] == target[j]
    return cases


def main():
    print(f'seed={SEED}; max_time={MAX_TIME}; word_depth={WORD_DEPTH}; '
          f'period_limit={PERIOD_LIMIT}')
    sample = random.Random(SEED)
    word_list = words(WORD_DEPTH)
    eligible = check_word_gaps(word_list)
    print(f'word_lengths={[len(word) for word in word_list]}; eligible_ends={eligible}')
    positions, intervals = check_smoothing(word_list[-1], sample)
    print(f'exact_smoothing_positions={positions}; trimmed_intervals={intervals}; adjacent_steps={MAX_TIME + 32}')
    print(f'periodic_gap_inequalities={check_periodic_gaps()}; exact_operator_cases={check_operator(sample)}')
    print('PASS')


if __name__ == '__main__':
    main()
