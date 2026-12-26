import json
import os
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import post_festival_recap as pfr  # noqa: E402


class FestivalRecapPosterTests(unittest.TestCase):
    def test_posts_each_recap_once_and_only_mentions_world_b_residents(self):
        calls = []
        fake_chat = types.ModuleType("commons_chat")
        fake_chat.post_chat = lambda **kw: calls.append(kw) or "posted"
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "instances", "tencent_hy3"))
            os.makedirs(os.path.join(tmp, "instances", "shared_agora", "commons"))
            recaps = os.path.join(tmp, "recaps")
            os.makedirs(recaps)
            with open(os.path.join(recaps, "2026-christmas.json"), "w", encoding="utf-8") as fh:
                json.dump({"event_id": "2026-christmas", "markdown": "party!", "mentions_world_b": ["tencent_hy3", "claude_haiku"]}, fh)
            with open(os.path.join(recaps, "2026-christmas-keepsake.md"), "w", encoding="utf-8") as fh:
                fh.write("# Keepsake v1\n20 tracks\n")
            ledger = os.path.join(tmp, "instances", "shared_agora", "commons", ".festival_recaps_posted.json")
            keepsake_dest = os.path.join(tmp, "instances", "shared_agora", "festival_keepsakes", "2026-christmas-keepsake.md")
            with patch.object(pfr, "REPO_ROOT", tmp), patch.object(pfr, "LEDGER", ledger), \
                    patch.dict(sys.modules, {"commons_chat": fake_chat}):
                first = pfr.post_pending_recaps(recaps)
                self.assertEqual(open(keepsake_dest, encoding="utf-8").read(), "# Keepsake v1\n20 tracks\n")
                # Updating the keepsake later refreshes shared_agora/festival_keepsakes without re-posting #lounge
                with open(os.path.join(recaps, "2026-christmas-keepsake.md"), "w", encoding="utf-8") as fh:
                    fh.write("# Keepsake v2\n23 tracks\n")
                second = pfr.post_pending_recaps(recaps)
                self.assertEqual(open(keepsake_dest, encoding="utf-8").read(), "# Keepsake v2\n23 tracks\n")
            self.assertTrue(os.path.exists(ledger))
        self.assertEqual(first, ["2026-christmas"])
        self.assertEqual(second, [])
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["channel"], "#lounge")
        self.assertEqual(calls[0]["mentions"], ["tencent_hy3"])
        self.assertEqual(calls[0]["base_dir"], tmp)


if __name__ == "__main__":
    unittest.main()
