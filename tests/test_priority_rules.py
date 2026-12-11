"""
Unit Tests for Priority Engine Rules and Validation
Verifies:
1. All four weights sum to exactly 1.0 and invalid weights are rejected.
2. Every normalized factor remains between 0.0 and 100.0.
3. Zero count and zero affected users produce zero factor scores.
4. Severity scores follow (S / 5) * 100 for 1..5.
5. Recency evaluates elapsed hours from creation time to current time,
   decreasing linearly and reaching 0.0 at >= 50 hours.
6. Final weighted priority score and classifications match Config.PRIORITY_LEVELS.
7. Invalid inputs (negatives, out-of-range severity, current_time < created_at) raise ValueError.
"""
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from config import Config
from app.services.pipeline import calculate_priority_score


def get_current_time():
    """Returns timezone-naive UTC datetime for consistent test comparison."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TestPriorityRules(unittest.TestCase):

    def test_weights_sum_to_one(self):
        """Verifies that all 4 priority weights sum to exactly 1.0."""
        total = sum(Config.PRIORITY_WEIGHTS.values())
        self.assertAlmostEqual(total, 1.0, places=5, msg="Priority weights must sum to 1.0")
        self.assertTrue(Config.validate_weights())

    def test_invalid_priority_weights_rejected(self):
        """Verifies that invalid weight sums or negative weights raise ValueError."""
        now = get_current_time()
        with patch.object(
            Config,
            'PRIORITY_WEIGHTS',
            {'count': 0.50, 'severity': 0.25, 'affected': 0.25, 'recency': 0.15}
        ):
            with self.assertRaises(ValueError):
                Config.validate_weights()
            with self.assertRaises(ValueError):
                calculate_priority_score(count=1, severity=3, affected=5, created_at=now, current_time=now)

        with patch.object(
            Config,
            'PRIORITY_WEIGHTS',
            {'count': 1.25, 'severity': -0.25, 'affected': 0.0, 'recency': 0.0}
        ):
            with self.assertRaises(ValueError):
                calculate_priority_score(count=1, severity=3, affected=5, created_at=now, current_time=now)

    def test_factor_normalization_bounds(self):
        """Verifies that every normalized factor remains clamped in [0.0, 100.0]."""
        now = get_current_time()

        # Test valid lower boundary (count=0, severity=1, affected=0, aged)
        res_low = calculate_priority_score(
            count=0,
            severity=1,
            affected=0,
            created_at=now - timedelta(days=30),  # very old
            current_time=now
        )
        for key, val in res_low['normalized_factors'].items():
            self.assertGreaterEqual(val, 0.0, f"Factor {key} dropped below 0")
            self.assertLessEqual(val, 100.0, f"Factor {key} exceeded 100")
        self.assertEqual(res_low['normalized_factors']['count'], 0.0)
        self.assertEqual(res_low['normalized_factors']['affected'], 0.0)
        self.assertEqual(res_low['normalized_factors']['recency'], 0.0)

        # Test valid upper boundary
        res_high = calculate_priority_score(
            count=1000,
            severity=5,
            affected=5000,
            created_at=now,  # fresh
            current_time=now
        )
        for key, val in res_high['normalized_factors'].items():
            self.assertGreaterEqual(val, 0.0, f"Factor {key} dropped below 0")
            self.assertLessEqual(val, 100.0, f"Factor {key} exceeded 100")
            self.assertEqual(val, 100.0)

    def test_zero_count_and_zero_affected(self):
        """Verifies C=0 and U=0 produce exact zero scores without max(1, ...) clamping."""
        now = get_current_time()
        res = calculate_priority_score(
            count=0, severity=3, affected=0, created_at=now, current_time=now
        )
        self.assertEqual(res['normalized_factors']['count'], 0.0)
        self.assertEqual(res['normalized_factors']['affected'], 0.0)

    def test_severity_scores(self):
        """Verifies severity normalization (S / 5) * 100 across valid 1..5 range."""
        now = get_current_time()
        for sev in [1, 2, 3, 4, 5]:
            res = calculate_priority_score(
                count=1, severity=sev, affected=1, created_at=now, current_time=now
            )
            self.assertEqual(res['normalized_factors']['severity'], round((sev / 5.0) * 100.0, 2))

    def test_final_score_bounds(self):
        """Verifies that the final score remains strictly in [0.00, 100.00]."""
        now = get_current_time()
        for count in [0, 1, 5, 10, 50]:
            for sev in [1, 2, 3, 4, 5]:
                for aff in [0, 1, 10, 50, 100]:
                    for hours in [0, 5, 24, 50, 72]:
                        res = calculate_priority_score(
                            count=count,
                            severity=sev,
                            affected=aff,
                            created_at=now - timedelta(hours=hours),
                            current_time=now
                        )
                        score = res['priority_score']
                        self.assertGreaterEqual(score, 0.0, f"Score {score} is negative")
                        self.assertLessEqual(score, 100.0, f"Score {score} exceeded 100")

    def test_priority_classifications_and_weighted_score(self):
        """
        Verifies exact weighted score and classification boundaries:
        Low:      [0.00, 40.00)
        Medium:   [40.00, 70.00)
        High:     [70.00, 85.00)
        Critical: [85.00, 100.00]
        """
        now = get_current_time()

        # 1. Low Priority Case: Count=1, Severity=1, Affected=1, Old (60h ago)
        low_res = calculate_priority_score(
            count=1, severity=1, affected=1,
            created_at=now - timedelta(hours=60), current_time=now
        )
        self.assertEqual(low_res['priority_score'], 9.0)
        self.assertEqual(low_res['priority_level'], 'Low')

        # 2. Medium Priority Case: Count=5 (50), Sev=4 (80), Aff=25 (50), T=10h (80)
        # Score = 0.35*50 + 0.25*80 + 0.25*50 + 0.15*80 = 62.00
        med_res = calculate_priority_score(
            count=5, severity=4, affected=25,
            created_at=now - timedelta(hours=10), current_time=now
        )
        self.assertEqual(med_res['priority_score'], 62.0)
        self.assertEqual(med_res['priority_level'], 'Medium')

        # 3. High Priority Case: Count=8 (80), Sev=4 (80), Aff=30 (60), T=5h (90)
        # Score = 0.35*80 + 0.25*80 + 0.25*60 + 0.15*90 = 76.50
        high_res = calculate_priority_score(
            count=8, severity=4, affected=30,
            created_at=now - timedelta(hours=5), current_time=now
        )
        self.assertEqual(high_res['priority_score'], 76.5)
        self.assertEqual(high_res['priority_level'], 'High')

        # 4. Critical Priority Case: Count=15, Severity=5, Affected=60, Fresh (0h)
        crit_res = calculate_priority_score(
            count=15, severity=5, affected=60,
            created_at=now, current_time=now
        )
        self.assertEqual(crit_res['priority_score'], 100.0)
        self.assertEqual(crit_res['priority_level'], 'Critical')

    def test_recency_decay_in_hours(self):
        """Verifies recency evaluates elapsed hours and hits 0.0 at >= 50 hours."""
        now = get_current_time()
        fresh = calculate_priority_score(count=2, severity=3, affected=5, created_at=now, current_time=now)
        after_10h = calculate_priority_score(count=2, severity=3, affected=5, created_at=now - timedelta(hours=10), current_time=now)
        after_24h = calculate_priority_score(count=2, severity=3, affected=5, created_at=now - timedelta(hours=24), current_time=now)
        after_50h = calculate_priority_score(count=2, severity=3, affected=5, created_at=now - timedelta(hours=50), current_time=now)
        after_72h = calculate_priority_score(count=2, severity=3, affected=5, created_at=now - timedelta(hours=72), current_time=now)

        self.assertEqual(fresh['normalized_factors']['recency'], 100.0)
        self.assertEqual(after_10h['normalized_factors']['recency'], 80.0)
        self.assertEqual(after_24h['normalized_factors']['recency'], 52.0)
        self.assertEqual(after_50h['normalized_factors']['recency'], 0.0)
        self.assertEqual(after_72h['normalized_factors']['recency'], 0.0)
        self.assertGreater(fresh['priority_score'], after_24h['priority_score'])

    def test_invalid_inputs_raise_value_error(self):
        """Verifies negative counts, out-of-range severity, and invalid timestamps raise ValueError."""
        now = get_current_time()

        with self.assertRaises(ValueError):
            calculate_priority_score(count=-1, severity=3, affected=1, created_at=now, current_time=now)
        with self.assertRaises(ValueError):
            calculate_priority_score(count=1, severity=3, affected=-1, created_at=now, current_time=now)
        for bad_sev in [0, -1, 6, 10, True]:
            with self.assertRaises(ValueError):
                calculate_priority_score(count=1, severity=bad_sev, affected=1, created_at=now, current_time=now)
        with self.assertRaises(ValueError):
            calculate_priority_score(count=True, severity=3, affected=1, created_at=now, current_time=now)
        with self.assertRaises(ValueError):
            calculate_priority_score(count=1, severity=3, affected=False, created_at=now, current_time=now)
        with self.assertRaises(ValueError):
            calculate_priority_score(count=1, severity=3, affected=1, created_at=None, current_time=now)
        with self.assertRaises(ValueError):
            calculate_priority_score(
                count=1, severity=3, affected=1,
                created_at=now, current_time=now - timedelta(seconds=1)
            )


if __name__ == '__main__':
    unittest.main()
