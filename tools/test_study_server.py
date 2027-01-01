"""Zero-dependency unit and HTTP integration tests for tools/study_server."""
from __future__ import annotations

import json
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from study_server import catalog, config
from study_server.http_handler import Handler, StudyHTTPServer, _resolve_within


class CatalogHelpersTest(unittest.TestCase):
    def test_is_public_boundaries(self) -> None:
        self.assertTrue(catalog.is_public("01-音视频基础/PCM 与采样.md"))
        self.assertTrue(catalog.is_public("09-测试与排障/RTC 故障树.md"))
        self.assertTrue(catalog.is_public("10-课程/音视频与RTC/零基础自学指南.md"))
        self.assertFalse(catalog.is_public("00-知识地图/学习路线/我的 RTC 学习进度.md"))
        self.assertFalse(catalog.is_public("learning-records/0001-starting-background.md"))
        self.assertFalse(catalog.is_public(".git/config"))
        self.assertFalse(catalog.is_public("90-参考资料/index.md"))
        self.assertFalse(catalog.is_public("MISSION.md"))
        self.assertFalse(catalog.is_public("NOTES.md"))

    def test_read_frontmatter_and_clean_inline(self) -> None:
        meta, body = catalog.read_frontmatter(
            "---\naliases: [A, B]\ntype: concept\nstatus: stable\n---\n\n# 标题\n正文\n"
        )
        self.assertEqual(meta["type"], "concept")
        self.assertEqual(meta["status"], "stable")
        self.assertTrue(body.startswith("# 标题"))

        no_meta, raw = catalog.read_frontmatter("# 无 frontmatter\n内容")
        self.assertEqual(no_meta, {})
        self.assertEqual(raw, "# 无 frontmatter\n内容")

        cleaned = catalog.clean_inline("见 [[01-音视频基础/PCM 与采样|PCM]] 和 **`RTP`**")
        self.assertEqual(cleaned, "见 PCM 和 RTP")

    def test_resolve_within_blocks_traversal(self) -> None:
        self.assertIsNotNone(_resolve_within(config.ROOT, "README.md"))
        self.assertIsNone(_resolve_within(config.ROOT, "../outside.txt"))
        self.assertIsNone(_resolve_within(config.MEDIA_DEMO_DIR, "../manifest.json"))

    def test_demo_manifest_integrity(self) -> None:
        manifest = catalog.load_demo_manifest()
        tracks = manifest.get("tracks", [])
        demos = manifest.get("demos", [])
        self.assertGreaterEqual(len(tracks), 9)
        self.assertGreaterEqual(len(demos), 22)

        track_ids = {t["id"] for t in tracks}
        self.assertIn("testing", track_ids)

        seen_ids: set[str] = set()
        for demo in demos:
            did = demo["id"]
            self.assertNotIn(did, seen_ids)
            seen_ids.add(did)
            self.assertIn(demo["track"], track_ids)
            self.assertTrue((config.MEDIA_DEMO_DIR / f"{did}.html").is_file(), did)
            self.assertTrue((config.ROOT / demo["concept"]).is_file(), demo["concept"])
            for rel in demo.get("related_docs", []):
                self.assertTrue((config.ROOT / rel).is_file(), rel)


class StudyServerHTTPTest(unittest.TestCase):
    server: StudyHTTPServer
    thread: threading.Thread
    base_url: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = StudyHTTPServer(("127.0.0.1", 0), Handler)
        port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def _get(self, path: str) -> tuple[int, str, bytes]:
        url = self.base_url + path
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                return resp.status, resp.headers.get("Content-Type", ""), resp.read()
        except urllib.error.HTTPError as err:
            try:
                return err.code, err.headers.get("Content-Type", ""), err.read()
            finally:
                err.close()

    def test_index_and_catalog(self) -> None:
        status, ctype, data = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertIn(b"<html", data.lower())

        status, _, data = self._get("/api/catalog")
        self.assertEqual(status, 200)
        payload = json.loads(data.decode("utf-8"))
        self.assertGreaterEqual(len(payload["tracks"]), 9)
        self.assertGreaterEqual(len(payload["documents"]), 100)

    def test_interactive_catalog_includes_testing_demos(self) -> None:
        status, _, data = self._get("/api/interactive")
        self.assertEqual(status, 200)
        payload = json.loads(data.decode("utf-8"))
        track_ids = [t["id"] for t in payload["tracks"]]
        self.assertIn("testing", track_ids)
        demo_ids = {d["id"] for d in payload["demos"]}
        self.assertIn("rtc-fault-tree", demo_ids)
        self.assertIn("stats-metrics-lab", demo_ids)

    def test_public_documents_and_demo_binding(self) -> None:
        for rel, expected_demo in (
            ("09-测试与排障/RTC 故障树.md", "rtc-fault-tree"),
            ("09-测试与排障/Stats 指标与故障映射.md", "stats-metrics-lab"),
            ("09-测试与排障/RTC Event Log.md", "stats-metrics-lab"),
        ):
            qs = urllib.parse.urlencode({"path": rel})
            status, _, data = self._get(f"/api/document?{qs}")
            self.assertEqual(status, 200, rel)
            payload = json.loads(data.decode("utf-8"))
            self.assertEqual(payload.get("media_demo_id"), expected_demo, rel)

    def test_private_and_traversal_paths_blocked(self) -> None:
        for blocked in (
            "00-知识地图/学习路线/我的 RTC 学习进度.md",
            "learning-records/0001-starting-background.md",
            "../README.md",
            "MISSION.md",
        ):
            qs = urllib.parse.urlencode({"path": blocked})
            status, _, _ = self._get(f"/api/document?{qs}")
            self.assertEqual(status, 404, blocked)

        status, _, _ = self._get("/asset?path=" + urllib.parse.quote("../README.md"))
        self.assertEqual(status, 403)

        status, _, _ = self._get("/asset?path=" + urllib.parse.quote("README.md"))
        self.assertEqual(status, 404)

        status, _, _ = self._get("/lessons/demos/../manifest.json")
        self.assertEqual(status, 404)

    def test_testing_demo_html_served(self) -> None:
        for name in ("rtc-fault-tree.html", "stats-metrics-lab.html"):
            status, ctype, data = self._get(f"/lessons/demos/{name}")
            self.assertEqual(status, 200, name)
            self.assertIn("text/html", ctype)
            self.assertIn("<!doctype html>".encode("utf-8"), data.lower())


if __name__ == "__main__":
    unittest.main()
