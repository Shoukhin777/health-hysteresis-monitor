# Created and owned by Shoukhin.
import unittest
from tool import replay
def samples(*states):
    return [{"at":i*5,"ok":v} for i,v in enumerate(states)]
class Tests(unittest.TestCase):
    def test_transitions(self):
        r=replay(samples(True,True,False,False,False,True,True))
        self.assertEqual([x["to"] for x in r["transitions"]],["healthy","unhealthy","healthy"])
    def test_no_flapping(self):
        r=replay(samples(True,True,False,True,False,False,True))
        self.assertEqual(r["state"],"healthy")
        self.assertEqual(len(r["transitions"]),1)
    def test_initial_unknown(self):
        self.assertEqual(replay(samples(False,False))["state"],"unknown")
    def test_gap(self):
        r=replay([{"at":0,"ok":True},{"at":5,"ok":True},{"at":100,"ok":True}])
        self.assertEqual(r["state"],"unknown")
        self.assertEqual(r["success_streak"],1)
        self.assertEqual(r["transitions"][-1]["reason"],"sample_gap")
    def test_gap_boundary(self):
        r=replay([{"at":0,"ok":True},{"at":30,"ok":True}])
        self.assertEqual(r["state"],"healthy")
    def test_empty(self):
        self.assertEqual(replay([])["last_observed_at"],None)
    def test_invalid(self):
        for s in (None,[{"at":0,"ok":1}],[{"at":float("nan"),"ok":True}],[{"at":0,"ok":True}]*2):
            with self.assertRaises(ValueError): replay(s)
        with self.assertRaises(ValueError): replay([],failure_threshold=0)
        with self.assertRaises(ValueError): replay([],max_gap_seconds=0)
