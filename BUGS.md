# Bug Fix Log (`stats_utils.py`)

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `pct_change` | Returns 20.0 instead of 25.0 for `(200, 250)` | Divided by `new` instead of `old` | Changed `/ new` to `/ old` | `test_pct_change_uses_old_value` failed |
| 2 | `sample_std` | Returns 2.0 instead of 2.138 for `[2,4,4,4,5,5,7,9]` | Divided by `len(values)` (population) instead of `n - 1` | Changed to `len(values) - 1` | Compared against `np.std(..., ddof=1)` |
| 3 | `proportion_ci` | Interval too narrow for `(48, 1200)` | `n` was outside `math.sqrt(...)` | Moved `/ n` inside `math.sqrt(p * (1 - p) / n)` | `test_proportion_ci` failed against manual SE |
| 4 | `two_sided_p` | Returns one-sided p-value (0.025 for `z=1.96`) and fails on negative `z` | Missing `abs(z)` and `* 2` | Changed to `2 * (1 - NormalDist().cdf(abs(z)))` | Tested `z = 1.96` and `z = -2.896` |
| 5 | `bonferroni` | Divides p-value by `k` instead of multiplying; no 1.0 cap | Used `p / k` without `min(1.0, ...)` | Changed to `min(1.0, p * k)` | `test_bonferroni_caps_at_one` failed |
| 6 | `mape` | Raises `ZeroDivisionError` when an actual value is `0` | No filter for `a == 0` | Added `if a != 0` in list comprehension | `test_stats_utils_mape_skips_zero` raised traceback |