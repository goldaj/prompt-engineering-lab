import unittest
from tools.evaluate import evaluate

class Scoring(unittest.TestCase):
    def test_paired(self):
        cases={t+v:dict(task_id=t,variant=v) for t in ["1","2","3"] for v in ["a","b"]}
        rows=[dict(run_id="r",model="fixture",synthetic=True,case_id=k,output=o) for k,o in [("1a","7"),("1b","7"),("2a","7"),("2b","0"),("3a","7")]]
        r=evaluate(rows,cases,{"1":"7","2":"7","3":"7"})[0]
        self.assertEqual(r["complete"],2)
        self.assertEqual(r["missing"],1)
        self.assertEqual(r["accuracy"],{"a":1,"b":.5})
        self.assertEqual(r["spread"],.5)
        self.assertEqual(r["discordance"],.5)
        self.assertEqual(r["all_correct"],.5)
        self.assertEqual(r["pairs"]["a vs b"],{"a_only":1,"b_only":0})
        with self.assertRaises(ValueError):
            evaluate(rows+rows[:1],cases,{"1":"7","2":"7","3":"7"})
    def test_no_pairs(self):
        r=evaluate([dict(run_id="r",model="fixture",synthetic=True,case_id="a",output="7")],{"a":dict(task_id="1",variant="a"),"b":dict(task_id="1",variant="b")},{"1":"7"})[0]
        self.assertIsNone(r["spread"])
        self.assertEqual(r["complete"],0)
