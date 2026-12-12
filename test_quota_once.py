import unittest
from unittest.mock import patch

import quota_once
from cells import Budget


class QuotaDiagnostic(unittest.TestCase):
    def test_reset_boundary(self):
        fields = {'Date': 'Sat, 12 Dec 2026 10:03:15 GMT',
                  'X-Quota-Limit': '15000', 'X-Quota-Remaining': '14914',
                  'X-Quota-Reset': '53804'}
        budget = Budget()
        budget.calls = 1
        with patch('builtins.print') as log, self.assertRaises(ValueError):
            budget.check(fields)
        log.assert_called_once_with('Inconsistent quota', 'reset')
        self.assertIsNone(budget.remaining)
        with patch('builtins.print'):
            budget.check({**fields, 'X-Quota-Reset': '50205'})
        self.assertEqual(budget.remaining, 14914)

    def test_single_request_no_body(self):
        for status in (200, 403, 429):
            with self.subTest(status=status), patch('quota_once.HTTPSConnection') as client, \
                    patch.dict('os.environ', PITCH_API_KEY='unit-test'), patch('builtins.print') as log:
                response = client.return_value.getresponse.return_value
                response.status = status
                response.getheader.return_value = 'discard-me'
                self.assertEqual(quota_once.probe(), status == 200)
                client.return_value.request.assert_called_once()
                response.read.assert_not_called()
                self.assertEqual(response.getheader.call_count, 4 if status == 200 else 0)
                self.assertNotIn('discard-me', str(log.call_args_list))
                self.assertNotIn('unit-test', str(log.call_args_list))

    def test_transport_error_redacted(self):
        with patch('quota_once.HTTPSConnection') as client, patch('builtins.print') as log, \
                patch.dict('os.environ', PITCH_API_KEY='unit-test'):
            client.return_value.request.side_effect = TimeoutError('discard-me')
            self.assertFalse(quota_once.probe())
            log.assert_called_once_with('Diagnostic HTTP', None, 'request', 'TimeoutError')
            client.return_value.request.assert_called_once()
