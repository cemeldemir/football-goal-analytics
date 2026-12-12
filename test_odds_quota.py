import unittest
from odds_probe import conservative_balance

class ConservativeBalanceTest(unittest.TestCase):
    def test_small_reported_increase_never_credits_budget(self):
        self.assertEqual(conservative_balance(95, 96), 94)
    def test_equal_debits_locally(self):
        self.assertEqual(conservative_balance(95, 95), 94)
    def test_smaller_provider_balance_is_honored(self):
        self.assertEqual(conservative_balance(95, 90), 90)
    def test_rejects_unknown_or_large_increase(self):
        for reported in (97, 101, None, "95", True):
            with self.subTest(reported=reported), self.assertRaises(ValueError):
                conservative_balance(95, reported)
    def test_protects_reserve(self):
        self.assertEqual(conservative_balance(26, 25), 25)
        with self.assertRaises(ValueError):
            conservative_balance(25, 25)
        with self.assertRaises(ValueError):
            conservative_balance(27, 24)

if __name__ == "__main__":
    unittest.main()
