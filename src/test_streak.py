"""python src/test_streak.py"""
from datetime import date, timedelta
from streak import stats
T = date(2026, 12, 16); d = lambda *ago: {T-timedelta(a): 1 for a in ago}
assert stats(d(0, 1, 2), T) == (3, 3, 3)
assert stats(d(1, 2), T) == (2, 2, 2)            # no commit yet today keeps the streak
assert stats(d(2, 3, 4), T) == (0, 3, 3)         # a missed day ends it
assert stats(d(0, 5, 6, 7, 8), T) == (1, 4, 5)
assert stats({}, T) == (0, 0, 0)
print("ok")
