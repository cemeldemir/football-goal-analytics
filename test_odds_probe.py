import json
import unittest
from unittest.mock import patch
import odds_probe as af


class Probe(unittest.TestCase):
    def test_book_scope(self):
        def book(*values):
            return {'bets':[{'name':'Both Teams Score','id':8,
                'values':[{'value':v,'odd':'2.0'} for v in values]}]}
        self.assertFalse(any(af.paired(b,8) for b in (book('Yes'),book('No'))))
        self.assertTrue(af.paired(book('Yes','No'),8))
        self.assertFalse(af.paired(book('Yes','No'),9))

    def test_stop(self):
        for code,errors,balance in [(200,{},'97'),(200,{},None),(200,{},'24'),
                                    (403,{},'96'),(429,{},'96'),(200,{'plan':'season'},'96')]:
            with patch.object(af,'HTTPSConnection') as conn, patch('builtins.print'), \
                 patch.dict('os.environ',FGA_API_FOOTBALL_KEY='unit-test'), \
                 patch.object(af,'calls',3),patch.object(af,'left',97), \
                 patch.object(af,'datetime') as dt,patch('time.sleep') as wait:
                dt.now.return_value.date.return_value.isoformat.return_value='2026-12-12'
                r=conn.return_value.getresponse.return_value
                r.status=code
                r.read.return_value=json.dumps({'errors':errors,'response':[]})
                r.getheader.side_effect=['100',balance,'10','9']
                with self.assertRaises(ValueError):
                    af.get('fixtures')
                wait.assert_called_once_with(9)
                conn.return_value.request.assert_called_once()
                self.assertEqual(af.left,97)
