from unittest import TestCase
from unittest.mock import patch,Mock
import hashlib
import panel


class Panel(TestCase):
    def test_manifest(self):
        rows=[[str(i),'h','a'] for i in range(100)]
        digest=hashlib.sha256(','.join(r[0] for r in rows).encode()).hexdigest()
        with patch('panel.MANIFEST',digest),patch('panel.send') as submit:
            for scope in [rows[:-1],rows[::-1],rows[:-1]+[rows[0]]]:
                submit.return_value=scope
                b=Mock()
                with self.assertRaises(ValueError):
                    panel.study(b)
                b.get.assert_not_called()
            submit.return_value=rows
            b=Mock()
            b.get.return_value={'error':True}
            with self.assertRaises(ValueError):
                panel.study(b)
            self.assertEqual(b.get.call_count,1)
            self.assertEqual(submit.call_count,4)
