"""检查演练来源和本地回放端。"""
import json
import subprocess
import threading
import unittest
from urllib.request import urlopen

from replay import ROOT, ReplayHandler, ThreadingHTTPServer


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.data = {p.stem: json.loads(p.read_bytes()) for p in (ROOT / "data").glob("*.json")}

    def test_replay_source(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), ReplayHandler) as server:
            worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
            worker.start()
            try:
                prefix = "http://127.0.0.1:" + str(server.server_port)
                with urlopen(prefix + "/streams", timeout=5) as response:
                    self.assertEqual(set(json.load(response)), set(self.data))
                first = self.data["timeline"][0]
                with urlopen(prefix + "/timeline?through=" + str(first["at"]), timeout=5) as response:
                    events = json.load(response)
                self.assertIn(first, events)
                self.assertLess(len(events), len(self.data["timeline"]))
            finally:
                server.shutdown()
                worker.join()

    def test_source_relationships(self):
        d = self.data
        orders = {r["order"]: r for r in d["runs"]}
        self.assertEqual(len({v["apparatus"] for v in orders.values()}), 2)
        self.assertTrue(all(r["order"] in orders for r in d["dispatch"]))
        action_reports = [r["facts"]["wire"] for r in d["timeline"] if r["facts"].get("id") == "op8"]
        self.assertTrue({"timeout", "running", "done"}.issubset(action_reports))
        for machine in d["controllers"]:
            public = ROOT / "tls/public"
            certificate = public / f"{machine['id']}.crt"
            result = subprocess.run(["openssl", "verify", "-purpose", "sslclient", "-CAfile",
                                     str(public / "ca.crt"), str(certificate)], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
