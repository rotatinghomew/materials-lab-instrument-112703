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
        histories = [row for row in d["assets"] if row["asset"] == "B51"]
        self.assertEqual(len({row["expected_peer"] for row in histories}), 2)
        self.assertEqual(len({r["identity"] for r in d["staff"] if r["person"] == "eng-a"}), 2)
        events = d["timeline"]
        close = next(event["at"] for event in events if event["kind"] == "结束现场开放")
        transfer = next(event["at"] for event in events if event["kind"] == "设备提交片段")
        self.assertLess(close, transfer)
        public = ROOT / "tls/public"
        for peer in {row["expected_peer"] for row in d["assets"]} | {"bench.local"}:
            name, _ = peer.split(".", 1)
            purpose = "sslserver" if name == "bench" else "sslclient"
            result = subprocess.run(["openssl", "verify", "-purpose", purpose, "-verify_hostname", peer,
                                     "-CAfile", str(public / "ca.crt"), str(public / f"{name}.crt")],
                                    capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
