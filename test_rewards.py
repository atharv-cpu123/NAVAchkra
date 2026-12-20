import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from rewards_server import initialize, rewards, points, USERS


class RewardTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "ledger.db"
        initialize(self.path)
        self.event = dict(listing=1201,state="Completed",buyer="b0",
                          weights={"s0":80},approved=["s0","b0"])

    def call(self,user,confirm=True):
        areas = {u:int(u=="s3") for u in USERS}
        return rewards(dict(demo=1,user=user,areas=areas,
                            event=self.event if confirm else None),self.path)

    def test_boundaries(self):
        for weight,expected in [(9,0),(10,5),(50,5),(51,20),(60,20),(150,20),
                                (151,45),(160,45),(250,45),(251,60)]:
            self.assertEqual(points(weight),expected)

    def test_concurrent_replay(self):
        self.assertEqual(self.call("s0")["history"],[(1201,80,None)])
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(self.call,["s0","b0"]*15))
        board=self.call("s0",False)
        self.assertEqual(board["rows"][:2],[("b0",20,80,1),("s0",20,80,1)])
        self.assertEqual(self.call("s3",False)["rows"],[("s3",0,0,0)])
        self.event["weights"]["s0"]=300
        with self.assertRaises(ValueError):
            self.call("b0")

    def test_pool(self):
        self.event["weights"]["s1"]=180
        self.event["approved"].append("s1")
        self.call("b0")
        self.assertIsNone(self.call("s0")["history"][0][2])
        self.assertEqual(self.call("s1")["history"],[(1201,260,60)])
        for user in self.event["approved"]:
            self.assertEqual(self.call(user,False)["history"],[(1201,260,60)])

    def test_reject(self):
        with self.assertRaises(ValueError):
            self.call("b1")
        self.event["state"]="Scheduled"
        with self.assertRaises(ValueError):
            self.call("s0")
        self.event["state"]="Completed"
        self.event["points"]=999
        with self.assertRaises(ValueError):
            self.call("s0")

    def test_separate_exchanges(self):
        for n,w in enumerate([5,10,60,160,260],1201):
            self.event.update(listing=n,weights={"s0":w})
            self.call("s0")
            self.call("b0")
        self.assertEqual(self.call("s0",False)["rows"][:2],
                         [("b0",130,495,5),("s0",130,495,5)])
