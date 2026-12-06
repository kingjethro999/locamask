import json, tempfile, threading, unittest, urllib.request
from pathlib import Path
from locamask.models import Profile
from locamask.server import make_server
from locamask.state import StateStore
class TestServer(unittest.TestCase):
    def test_endpoints_and_localhost_guard(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d); store = StateStore(base/"s.json", base/"h.json")
            store.activate(Profile("school-gate", 8.84979, 7.87825))
            srv = make_server("127.0.0.1", 0, store)
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
            try:
                loc = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/location", timeout=5))
                self.assertTrue(loc["enabled"]); self.assertEqual(loc["latitude"], 8.84979)
                health = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5))
                self.assertEqual(health["status"], "ok")
                with self.assertRaises(Exception):
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/nope", timeout=5)
            finally:
                srv.shutdown(); srv.server_close()
            with self.assertRaises(Exception): make_server("0.0.0.0", 0, store)
if __name__ == "__main__": unittest.main()

class TestServerPages(unittest.TestCase):
    def test_demo_page_payload(self):
        from locamask.models import LocationState as _LS
        from locamask.server import demo_html as _demo
        page = _demo(_LS(True, "school-gate", 8.84979, 7.87825))
        self.assertIn("school-gate", page); self.assertIn("8.84979", page); self.assertIn("LocaMask", page)

class TestServerDemoAssets(unittest.TestCase):
    def test_demo_assets_served(self):
        import threading as _t, urllib.request as _u
        with tempfile.TemporaryDirectory() as d:
            base = Path(d); store = StateStore(base/"s.json", base/"h.json")
            srv = make_server("127.0.0.1", 0, store); port = srv.server_address[1]
            t = _t.Thread(target=srv.serve_forever, daemon=True); t.start()
            try:
                js = _u.urlopen(f"http://127.0.0.1:{port}/demo/demo.js", timeout=5).read().decode()
                self.assertIn("getCurrentPosition", js)
                html = _u.urlopen(f"http://127.0.0.1:{port}/demo", timeout=5).read().decode()
                self.assertIn("What location does this page see", html)
            finally:
                srv.shutdown(); srv.server_close()

class TestServerCors(unittest.TestCase):
    def test_cors_headers_and_options_preflight(self):
        import threading as _t, urllib.request as _u
        with tempfile.TemporaryDirectory() as d:
            base = Path(d); store = StateStore(base/"s.json", base/"h.json")
            srv = make_server("127.0.0.1", 0, store); port = srv.server_address[1]
            t = _t.Thread(target=srv.serve_forever, daemon=True); t.start()
            try:
                resp = _u.urlopen(f"http://127.0.0.1:{port}/location", timeout=5)
                self.assertEqual(resp.headers.get("Access-Control-Allow-Origin"), "*")
                self.assertEqual(resp.headers.get("Access-Control-Allow-Private-Network"), "true")
                req = _u.Request(f"http://127.0.0.1:{port}/location", method="OPTIONS")
                pre = _u.urlopen(req, timeout=5)
                self.assertEqual(pre.status, 204)
                self.assertIn("OPTIONS", pre.headers.get("Access-Control-Allow-Methods"))
            finally:
                srv.shutdown(); srv.server_close()
