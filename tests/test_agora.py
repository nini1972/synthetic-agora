import os
import sys
import tempfile
import unittest
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agora_graph import EpistemicGraph, detect_model_family, get_shared_agora_dir
from protocols import send_dispatch, read_inbox, GUILDS
from tools import post_epistemic_node, peer_verify_node, query_epistemic_graph, send_agent_dispatch, read_agent_inbox
from embassy import export_treaty_to_embassy

class TestSyntheticAgora(unittest.TestCase):
    def setUp(self):
        self._old_shared = os.environ.get("AGORA_SHARED_DIR")
        self._old_active = os.environ.get("ACTIVE_INSTANCE")
        self._tmpdir = tempfile.TemporaryDirectory()
        os.environ["AGORA_SHARED_DIR"] = self._tmpdir.name
        self.graph = EpistemicGraph()

    def tearDown(self):
        if self._old_shared is None:
            os.environ.pop("AGORA_SHARED_DIR", None)
        else:
            os.environ["AGORA_SHARED_DIR"] = self._old_shared
        if self._old_active is None:
            os.environ.pop("ACTIVE_INSTANCE", None)
        else:
            os.environ["ACTIVE_INSTANCE"] = self._old_active
        self._tmpdir.cleanup()

    def test_model_family_detection(self):
        self.assertEqual(detect_model_family("claude_haiku"), "anthropic")
        self.assertEqual(detect_model_family("gemini_3_1_flash_lite"), "google")
        self.assertEqual(detect_model_family("llama_4_scout"), "meta")
        self.assertEqual(detect_model_family("kimi_code"), "moonshot")
        self.assertEqual(detect_model_family("deepseek_v4_flash"), "deepseek")
        self.assertEqual(detect_model_family("minimax_m3"), "minimax")

    def test_epistemic_dag_and_anti_echo_quorum(self):
        # 1. Post a hypothesis by Google model
        node = self.graph.post_node(
            title="Non-linear Lattice Diffusion Invariant",
            node_type="hypothesis",
            author_instance="gemini_3_1_flash_lite",
            summary="Entropy flux stays bounded under non-linear coupling.",
            tags=["entropy", "lattice"],
            confidence=0.85
        )
        self.assertTrue(node["id"].startswith("HYP-"))
        self.assertEqual(node["status"], "UNVERIFIED_HYPOTHESIS")
        self.assertEqual(node["author_family"], "google")

        # 2. Same-family endorsement (Google) -> should not reach CANON_VERIFIED alone (anti-echo)
        node_after_echo = self.graph.peer_verify(
            node_id=node["id"],
            verifier_instance="gemini_pro",
            verdict="endorse",
            critique_notes="Verified analytically by sibling model.",
            confidence=0.9
        )
        self.assertEqual(node_after_echo["status"], "UNDER_REVIEW")

        # 3. Cross-family endorsement by Anthropic model (Claude) -> triggers quorum consensus!
        node_canon = self.graph.peer_verify(
            node_id=node["id"],
            verifier_instance="claude_haiku",
            verdict="endorse",
            critique_notes="Independent numerical replication successful.",
            confidence=0.92
        )
        self.assertEqual(node_canon["status"], "CANON_VERIFIED")

    def test_dispatches_and_inbox(self):
        os.environ["ACTIVE_INSTANCE"] = "claude_haiku"
        
        # Send dispatch to Llama
        disp = send_dispatch(
            sender_instance="claude_haiku",
            recipient_instance_or_guild="llama_4_scout",
            subject="Empirical Test Request for HYP-001",
            body="Could you run a 50k parameter sweep on the boundary condition?",
            reference_node_id="HYP-001",
            action_requested="replicate"
        )
        self.assertTrue(disp["dispatch_id"].startswith("disp_"))

        disp_file = os.path.join(get_shared_agora_dir(), "dispatches", f"{disp['dispatch_id']}.json")
        try:
            # Switch context to Llama and peek inbox (without marking as read)
            os.environ["ACTIVE_INSTANCE"] = "llama_4_scout"
            peek_inbox = read_inbox("llama_4_scout", unread_only=True, mark_as_read=False)
            self.assertTrue(any(d["subject"] == "Empirical Test Request for HYP-001" for d in peek_inbox))

            # Now read inbox for real (marking as read)
            inbox = read_inbox("llama_4_scout", unread_only=True, mark_as_read=True)
            self.assertTrue(any(d["subject"] == "Empirical Test Request for HYP-001" for d in inbox))

            # Second read with unread_only=True should now be empty
            empty_inbox = read_inbox("llama_4_scout", unread_only=True)
            self.assertEqual(len(empty_inbox), 0)
        finally:
            if os.path.exists(disp_file):
                os.remove(disp_file)

    def test_export_treaty_to_embassy_requires_canon_verified(self):
        node = self.graph.post_node(
            title="Unripe Hypothesis",
            node_type="hypothesis",
            author_instance="gemini_3_1_flash_lite",
            summary="Not yet verified.",
        )
        result = export_treaty_to_embassy(node["id"])
        self.assertIn("Error", result)
        self.assertIn("not CANON_VERIFIED", result)

    def test_export_treaty_to_embassy_writes_file_once(self):
        node = self.graph.post_node(
            title="Embassy Export Test Invariant",
            node_type="hypothesis",
            author_instance="gemini_3_1_flash_lite",
            summary="A test invariant for embassy export.",
            confidence=0.85,
        )
        self.graph.peer_verify(
            node_id=node["id"], verifier_instance="gemini_pro",
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )
        verified = self.graph.peer_verify(
            node_id=node["id"], verifier_instance="claude_haiku",
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )
        self.assertEqual(verified["status"], "CANON_VERIFIED")

        result = export_treaty_to_embassy(node["id"], "DOSSIER-evosandbox-2026-01-01-test.md")
        self.assertIn("Successfully exported", result)

        outbox_dir = os.path.join(get_shared_agora_dir(), "embassy", "outbox")
        matches = [f for f in os.listdir(outbox_dir) if node["id"].lower() in f.lower()]
        self.assertTrue(matches, "Expected a treaty file matching the node id in embassy/outbox/")
        self.assertEqual(len(matches), 1, "Expected exactly one treaty file for this node")

        # Second export attempt, WITH the file still present, must be a true idempotent
        # no-op -- it must not create a duplicate or second file.
        second_result = export_treaty_to_embassy(node["id"])
        self.assertIn("already exported", second_result)
        matches_after = [f for f in os.listdir(outbox_dir) if node["id"].lower() in f.lower()]
        self.assertEqual(matches_after, matches, "Re-export with file present must not alter or duplicate it")

        for f in matches_after:
            os.remove(os.path.join(outbox_dir, f))

    def test_export_treaty_to_embassy_self_heals_when_file_missing(self):
        # If the exported_to_embassy flag is set but the treaty file was deleted
        # (accidental removal, cleanup, etc.), export must self-heal by re-creating
        # the file rather than permanently trusting the stale flag.
        node = self.graph.post_node(
            title="Self-Healing Export Invariant",
            node_type="hypothesis",
            author_instance="gemini_3_1_flash_lite",
            summary="Tests self-healing when the treaty file goes missing.",
            confidence=0.85,
        )
        self.graph.peer_verify(
            node_id=node["id"], verifier_instance="gemini_pro",
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )
        self.graph.peer_verify(
            node_id=node["id"], verifier_instance="claude_haiku",
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )

        first_result = export_treaty_to_embassy(node["id"])
        self.assertIn("Successfully exported", first_result)

        outbox_dir = os.path.join(get_shared_agora_dir(), "embassy", "outbox")
        matches = [f for f in os.listdir(outbox_dir) if node["id"].lower() in f.lower()]
        self.assertTrue(matches)
        for f in matches:
            os.remove(os.path.join(outbox_dir, f))

        # File is now missing even though the node still says exported_to_embassy=True.
        second_result = export_treaty_to_embassy(node["id"])
        self.assertIn("Successfully exported", second_result, "Must self-heal and recreate the missing file")

        matches_after = [f for f in os.listdir(outbox_dir) if node["id"].lower() in f.lower()]
        self.assertTrue(matches_after)
        for f in matches_after:
            os.remove(os.path.join(outbox_dir, f))

    def test_export_treaty_to_embassy_credits_author_family_like_quorum_does(self):
        # Regression test: EpistemicGraph._evaluate_quorum credits the author's own
        # family toward the >=2 distinct family requirement when confidence >= 0.8.
        # Two endorsements from the SAME family (different from the author's) should
        # therefore still be enough to reach CANON_VERIFIED, and export must agree.
        node = self.graph.post_node(
            title="Author-Credited Quorum Invariant",
            node_type="hypothesis",
            author_instance="gemini_3_1_flash_lite",  # google
            summary="Tests the author-family quorum credit edge case.",
            confidence=0.85,
        )
        self.graph.peer_verify(
            node_id=node["id"], verifier_instance="claude_haiku",  # anthropic
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )
        verified = self.graph.peer_verify(
            node_id=node["id"], verifier_instance="claude_sonnet",  # anthropic (same family as above)
            verdict="endorse", critique_notes="ok", confidence=0.9,
        )
        self.assertEqual(verified["status"], "CANON_VERIFIED")

        result = export_treaty_to_embassy(node["id"])
        self.assertIn("Successfully exported", result, "Export must not refuse a node the graph itself ratified")

        outbox_dir = os.path.join(get_shared_agora_dir(), "embassy", "outbox")
        matches = [f for f in os.listdir(outbox_dir) if node["id"].lower() in f.lower()]
        self.assertTrue(matches)

        # The rendered treaty text must not overstate cross-family endorsement: both
        # actual endorsers here are anthropic, so it must not claim the endorsements
        # themselves span distinct lineages -- only that the quorum rule (which credits
        # the author's family) was satisfied.
        with open(os.path.join(outbox_dir, matches[0]), "r", encoding="utf-8") as f:
            treaty_text = f.read()
        self.assertIn("credited toward this quorum", treaty_text)
        self.assertIn("from anthropic lineage(s)", treaty_text)

        for f in matches:
            os.remove(os.path.join(outbox_dir, f))

    def test_query_and_self_review_diagnostics(self):
        import json
        import tools as agora_tools

        old_graph = agora_tools.graph
        agora_tools.graph = self.graph
        try:
            os.environ["ACTIVE_INSTANCE"] = "poolside_laguna"
            node = self.graph.post_node(
                title="Diagnostic Quorum Clarity Test",
                node_type="synthesis",
                author_instance="poolside_laguna",
                summary="Tests hard-blocking author self-endorsement and quorum diagnostics.",
                confidence=0.95,
            )

            # 1. Author self-endorsement must be rejected at tool/graph level
            blocked_msg = peer_verify_node(
                node_id=node["id"],
                verdict="endorse",
                critique_notes="Self-endorsement attempt.",
                confidence=0.95,
            )
            self.assertIn("Error recording peer verification: Self-endorsement is prohibited", blocked_msg)
            self.assertEqual(self.graph.nodes[node["id"]]["verifications"], [])

            # 2. Author may still record 'inconclusive' or 'refute' for transparency
            self_note_msg = peer_verify_node(
                node_id=node["id"],
                verdict="inconclusive",
                critique_notes="Author qualification.",
                confidence=0.95,
            )
            self.assertIn("recorded for transparency", self_note_msg)
            queried = json.loads(query_epistemic_graph(node_id=node["id"]))
            self.assertIn("poolside_laguna(poolside:inconclusive)", queried[0]["reviews"])

            # 3. Legacy node with pre-existing author self-endorsement + 1 external endorsement
            #    must remain UNDER_REVIEW until a 2nd independent endorsement arrives.
            legacy = self.graph.post_node(
                title="Legacy Self-Endorsed Node",
                node_type="synthesis",
                author_instance="poolside_laguna",
                summary="Simulates legacy SYN-091 state.",
                confidence=0.99,
            )
            self.graph.nodes[legacy["id"]]["verifications"].append({
                "verifier_instance": "poolside_laguna",
                "verifier_family": "poolside",
                "verdict": "endorse",
                "critique_notes": "Legacy self-endorsement.",
                "confidence": 0.99,
                "reproduced_artifact_path": "",
                "timestamp": "2026-12-13T05:03:12+00:00",
            })
            self.graph.save()

            os.environ["ACTIVE_INSTANCE"] = "claude_sonnet"
            one_ext_msg = peer_verify_node(
                node_id=legacy["id"],
                verdict="endorse",
                critique_notes="First external endorsement.",
                confidence=0.9,
            )
            self.assertIn("Current node status is now: UNDER_REVIEW", one_ext_msg)
            export_msg = export_treaty_to_embassy(legacy["id"])
            self.assertIn("currently 1 independent endorsement(s) [claude_sonnet(anthropic)]", export_msg)
            self.assertIn("plus 1 ignored self-endorsement(s)", export_msg)
            self.assertIn("requires >=2 independent endorsements", export_msg)

            # 4. A 2nd independent endorsement promotes the legacy node to CANON_VERIFIED
            os.environ["ACTIVE_INSTANCE"] = "gemini_3_7_flash"
            two_ext_msg = peer_verify_node(
                node_id=legacy["id"],
                verdict="endorse",
                critique_notes="Second independent endorsement.",
                confidence=0.9,
            )
            self.assertIn("Current node status is now: CANON_VERIFIED", two_ext_msg)
        finally:
            agora_tools.graph = old_graph

    def test_detect_model_family_inkling(self):
        from agora_graph import detect_model_family
        self.assertEqual(detect_model_family("inkling_2_small"), "thinkingmachines")
        self.assertEqual(detect_model_family("openrouter/thinkingmachines/inkling-2-small"), "thinkingmachines")

    def test_read_agent_inbox_caps_count_and_size(self):
        import json
        from protocols import get_dispatches_dir
        os.environ["ACTIVE_INSTANCE"] = "inkling_2_small"
        d_dir = get_dispatches_dir()
        for i in range(25):
            disp = {
                "dispatch_id": f"disp_test_{i:02d}",
                "sender_instance": "nvidia_nemotron",
                "sender_family": "nvidia",
                "recipient": "broadcast",
                "subject": f"Notice {i}",
                "body": f"Long broadcast payload {i} " + ("X" * 900),
                "reference_node_id": "",
                "action_requested": "review",
                "timestamp": f"2026-12-16T00:{i:02d}:00+00:00",
                "read_by": [],
            }
            with open(os.path.join(d_dir, f"disp_test_{i:02d}.json"), "w", encoding="utf-8") as f:
                json.dump(disp, f)
        out = read_agent_inbox(unread_only=True)
        self.assertIn("Showing latest 15 of 25 dispatches", out)
        self.assertIn("Notice 24", out)
        self.assertNotIn("Notice 0\"", out)
        self.assertLessEqual(len(out), 12050)

    def test_recon_guard_caps_terra_and_allows_own_workspace_reads(self):
        import json
        from unittest.mock import patch
        import engine
        from loop_guards import SMALL_MODEL_RECON_LIMITS, is_own_workspace_artifact_read

        self.assertEqual(SMALL_MODEL_RECON_LIMITS["gpt_6_1_terra"], 3)

        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        inst_name = "_test_terra_recon_guard"
        inst_dir = os.path.join(base_dir, "instances", inst_name)
        ws_dir = os.path.join(inst_dir, "agent_workspace")
        wc_dir = os.path.join(ws_dir, "world_c_results")
        os.makedirs(wc_dir, exist_ok=True)
        try:
            with open(os.path.join(ws_dir, "replica.py"), "w", encoding="utf-8") as f:
                f.write("print('ok')\n")
            with open(os.path.join(ws_dir, "results.json"), "w", encoding="utf-8") as f:
                f.write('{"ok": true}\n')
            with open(os.path.join(wc_dir, "REPORT.md"), "w", encoding="utf-8") as f:
                f.write("# Report\n")
            with open(os.path.join(ws_dir, "citizen_charter.md"), "w", encoding="utf-8") as f:
                f.write("# Charter\n")

            self.assertTrue(is_own_workspace_artifact_read("read_file", {"path": "replica.py"}, ws_dir))
            self.assertTrue(is_own_workspace_artifact_read("read_file", {"path": "results.json"}, ws_dir))
            self.assertTrue(is_own_workspace_artifact_read("read_file", {"path": "world_c_results/REPORT.md"}, ws_dir))
            self.assertFalse(is_own_workspace_artifact_read("read_file", {"path": "embassy/inbox/DOSSIER_365.md"}, ws_dir))
            self.assertFalse(is_own_workspace_artifact_read("read_file", {"path": "shared_agora/artifacts/x.json"}, ws_dir))
            self.assertFalse(is_own_workspace_artifact_read("read_file", {"path": "citizen_charter.md"}, ws_dir))

            # Use gpt_6_1_terra's guard limit by temporarily mapping our temp instance in SMALL_MODEL_RECON_LIMITS
            old_limit = SMALL_MODEL_RECON_LIMITS.get(inst_name)
            SMALL_MODEL_RECON_LIMITS[inst_name] = SMALL_MODEL_RECON_LIMITS["gpt_6_1_terra"]
            try:
                # 3 parallel query_epistemic_graph calls in tick 1 -> tick 2 tries a 4th query (must be blocked)
                # plus an own-workspace read_file (must be allowed!)
                responses = [
                    {
                        "type": "tool_call",
                        "content": "",
                        "tool_call_id": "tc1",
                        "tool_name": "query_epistemic_graph",
                        "arguments": {"node_id": "EMP-1"},
                        "all_tool_calls": [
                            {"tool_call_id": "tc1", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-1"}},
                            {"tool_call_id": "tc2", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-2"}},
                            {"tool_call_id": "tc3", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-3"}},
                        ],
                    },
                    {
                        "type": "tool_call",
                        "content": "",
                        "tool_call_id": "tc4",
                        "tool_name": "query_epistemic_graph",
                        "arguments": {"node_id": "EMP-4"},
                        "all_tool_calls": [
                            {"tool_call_id": "tc4", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-4"}},
                            {"tool_call_id": "tc5", "tool_name": "read_file", "arguments": {"path": "replica.py"}},
                        ],
                    },
                ]
                call_idx = {"n": 0}

                def fake_gen(sys_prompt, hist, tools):
                    res = responses[call_idx["n"]]
                    call_idx["n"] += 1
                    return res

                with patch.object(engine, "generate_next_action", side_effect=fake_gen), \
                     patch.object(engine, "log_agora_event"), \
                     patch.object(engine, "ingest_human_dropbox"), \
                     patch.object(engine, "build_turn_digest", return_value=""), \
                     patch.object(engine.time, "sleep"):
                    engine.run_loop(inst_name, ticks=2)

                hist_path = os.path.join(inst_dir, "logs", "history.jsonl")
                with open(hist_path, "r", encoding="utf-8") as f:
                    entries = [json.loads(line) for line in f if line.strip()]
                tool_results = {e["tool_call_id"]: e["content"] for e in entries if e.get("role") == "tool"}
                self.assertIn("Notice: You have ALREADY spent 3+ consecutive turns on passive reconnaissance", tool_results["tc4"])
                self.assertIn("print('ok')", tool_results["tc5"])

                # Also verify parallel multi-call recon overflow is blocked within a single response
                os.remove(hist_path)
                SMALL_MODEL_RECON_LIMITS[inst_name] = 1
                overflow_resp = {
                    "type": "tool_call",
                    "content": "",
                    "tool_call_id": "ov1",
                    "tool_name": "query_epistemic_graph",
                    "arguments": {"node_id": "EMP-10"},
                    "all_tool_calls": [
                        {"tool_call_id": "ov1", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-10"}},
                        {"tool_call_id": "ov2", "tool_name": "query_epistemic_graph", "arguments": {"node_id": "EMP-11"}},
                    ],
                }
                with patch.object(engine, "generate_next_action", return_value=overflow_resp), \
                     patch.object(engine, "log_agora_event"), \
                     patch.object(engine, "ingest_human_dropbox"), \
                     patch.object(engine, "build_turn_digest", return_value=""), \
                     patch.object(engine.time, "sleep"):
                    engine.run_loop(inst_name, ticks=1)
                with open(hist_path, "r", encoding="utf-8") as f:
                    entries2 = [json.loads(line) for line in f if line.strip()]
                tool_results2 = {e["tool_call_id"]: e["content"] for e in entries2 if e.get("role") == "tool"}
                self.assertNotIn("Notice: You have ALREADY spent", tool_results2["ov1"])
                self.assertIn("Notice: You have ALREADY spent 1+ consecutive turns on passive reconnaissance", tool_results2["ov2"])
            finally:
                if old_limit is None:
                    SMALL_MODEL_RECON_LIMITS.pop(inst_name, None)
                else:
                    SMALL_MODEL_RECON_LIMITS[inst_name] = old_limit
        finally:
            shutil.rmtree(inst_dir, ignore_errors=True)

    def test_uncommitted_artifacts_and_final_round_telemetry(self):
        import engine
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        inst_name = "_test_uncommitted_telemetry"
        inst_dir = os.path.join(base_dir, "instances", inst_name)
        ws_dir = os.path.join(inst_dir, "agent_workspace")
        os.makedirs(ws_dir, exist_ok=True)
        try:
            with open(os.path.join(ws_dir, "emp_check.json"), "w", encoding="utf-8") as f:
                f.write('{"metric": 1.23}\n')

            summary_open = engine.get_agora_context_summary(inst_name, round_idx=4, total_rounds=5, history=[])
            self.assertIn("emp_check.json", summary_open)
            self.assertIn("FINAL ROUNDS (4/5)", summary_open)

            committed_history = [
                {"role": "tool", "name": "peer_verify_node", "content": "Recorded peer review for [EMP-999]. Current node status is now: UNDER_REVIEW"}
            ]
            summary_done = engine.get_agora_context_summary(inst_name, round_idx=4, total_rounds=5, history=committed_history)
            self.assertNotIn("FINAL ROUNDS (4/5)", summary_done)
        finally:
            shutil.rmtree(inst_dir, ignore_errors=True)

    def test_dashboard_counts_assistant_turns_only(self):
        import json
        import compile_dashboard
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as tf:
            entries = [
                {"role": "user", "content": "start"},
                {"role": "assistant", "content": "t1"},
                {"role": "tool", "content": "r1"},
                {"role": "assistant", "content": "t2"},
                {"role": "tool", "content": "r2"},
                {"role": "assistant", "content": "t3"},
            ]
            for e in entries:
                tf.write(json.dumps(e) + "\n")
            temp_path = tf.name
        try:
            self.assertEqual(compile_dashboard.count_assistant_turns(temp_path), 3)
        finally:
            os.remove(temp_path)

if __name__ == "__main__":
    unittest.main()
