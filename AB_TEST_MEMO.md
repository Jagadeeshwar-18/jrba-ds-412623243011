# Checkout A/B Test Decision Memo — Nesavu Handlooms

**To:** Mr. Senthil Kumar  
**Subject:** August 2025 One-Page Checkout Experiment Results

## 1. Question
Did the new one-page checkout (Group B) increase the share of website visitors who place an order compared to the old checkout (Group A), and does it improve revenue per user?

## 2. Was the test fair and big enough?
Yes. Across 4 weeks, 12,018 visitors saw Group A and 11,982 saw Group B. The Sample Ratio Mismatch check gives p = 0.8162 (well above 0.01), confirming a fair 50/50 split. Both groups also exceeded the 10,317 users per group required to detect a 0.8 percentage-point lift from a 4% baseline at 80% power.

## 3. Results
| Metric | Group A (Old) | Group B (New) | Difference | p-value |
| :--- | :--- | :--- | :--- | :--- |
| Conversion rate | 3.88% | 4.63% | +0.75 pts (95% CI: +0.24 to +1.27) | 0.0038 (z = 2.896) |
| Revenue per user | Rs 78.45 | Rs 81.56 | +Rs 3.11 | 0.5886 (Welch t-test) |

## 4. Segments
| Device | Users (A / B) | Rate A | Rate B | Lift (pts) | Raw p-value | Bonferroni p-value |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Android | 7,137 / 7,089 | 3.43% | 4.70% | +1.26 | 0.0001 | 0.0003 |
| Desktop | 2,981 / 3,022 | 4.46% | 5.29% | +0.83 | 0.1343 | 0.4029 |
| iOS | 1,900 / 1,871 | 4.63% | 3.31% | -1.32 | 0.0384 | 0.1152 |

## 5. Recommendation
Roll out the new one-page checkout to **Android and Desktop**, where conversion improved significantly on Android (+1.26 points, Bonferroni p = 0.0003) and trended positively on Desktop. Do not roll back iOS permanently yet, as the iOS dip is not statistically significant after Bonferroni correction (p = 0.1152), but monitor iOS checkout logs closely.

## 6. Limits
1. Although conversion rose, revenue per user did not improve significantly (p = 0.5886), meaning new buyers spent slightly less per order.
2. We should not stop future tests early ("peeking") when p falls below 0.05, and we should track average order value and iOS completion rates post-launch.