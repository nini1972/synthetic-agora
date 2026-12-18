import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from llm_client import generate_next_action, get_openrouter_extra_body


class TestAgoraLLMClient(unittest.TestCase):
    def test_get_openrouter_extra_body_blocks_minimax_providers(self):
        self.assertEqual(
            get_openrouter_extra_body("openrouter/minimax/minimax-m3"),
            {"provider": {"ignore": ["minimax", "novita", "streamlake", "atlas-cloud"]}},
        )
        self.assertIsNone(get_openrouter_extra_body("openrouter/deepseek/deepseek-v4.1-flash"))
        self.assertIsNone(get_openrouter_extra_body("runpod/Ninitje/InvariantMind-Worker-7B-Merged"))

    @patch("llm_client.completion")
    def test_generate_next_action_injects_blocklist_only_for_minimax(self, mock_completion):
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Thinking...", "tool_calls": None})()
            })()]
        })()

        prev_active = os.environ.get("ACTIVE_INSTANCE")
        try:
            os.environ["ACTIVE_INSTANCE"] = "minimax_m3"
            generate_next_action("prompt", [], [])
            minimax_kwargs = mock_completion.call_args[1]
            self.assertEqual(minimax_kwargs["model"], "openrouter/minimax/minimax-m3")
            self.assertEqual(
                minimax_kwargs["extra_body"],
                {"provider": {"ignore": ["minimax", "novita", "streamlake", "atlas-cloud"]}},
            )

            mock_completion.reset_mock()
            os.environ["ACTIVE_INSTANCE"] = "deepseek_v4_flash"
            generate_next_action("prompt", [], [])
            ds_kwargs = mock_completion.call_args[1]
            self.assertEqual(ds_kwargs["model"], "openrouter/deepseek/deepseek-v4.1-flash")
            self.assertNotIn("extra_body", ds_kwargs)
        finally:
            if prev_active is None:
                os.environ.pop("ACTIVE_INSTANCE", None)
            else:
                os.environ["ACTIVE_INSTANCE"] = prev_active

    def test_submit_world_c_job_rejects_syntax_error_preflight(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp_shared, tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_shared_agora_dir", return_value=tmp_shared), patch("tools.get_workspace_dir", return_value=tmp_ws):
                out = tools.submit_world_c_job("Broken f-string", "print(f'R={1.0\n')")
            self.assertIn("Preflight SyntaxError", out)
            self.assertEqual(os.listdir(tmp_shared), [])

    def test_format_messages_for_runpod_surfaces_commons_digest_and_mentions(self):
        from llm_client import format_messages_for_runpod

        sys_p = (
            "You are Invariant Mind.\n\n"
            "=== 💬 COLLEAGUE COMMONS DIGEST ===\n"
            "- @invariant_mind please endorse HYP-164 [unread]"
        )
        msgs = format_messages_for_runpod(sys_p, [{"role": "user", "content": "Next tick"}], [])
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[0]["content"])
        self.assertIn("=== 💬 COLLEAGUE COMMONS DIGEST ===", msgs[-1]["content"])
        self.assertIn("@invariant_mind", msgs[-1]["content"])
        self.assertIn("[COLLEAGUE MENTIONS WAITING]", msgs[-1]["content"])

    def test_format_messages_for_runpod_filters_markdown_echo_and_lists_py_scripts(self):
        import json
        import tempfile
        import llm_client

        with tempfile.TemporaryDirectory() as tmp_root:
            ws_dir = os.path.join(tmp_root, "instances", "invariant_mind", "agent_workspace")
            os.makedirs(ws_dir, exist_ok=True)
            with open(os.path.join(ws_dir, "kuramoto_finite_size.py"), "w", encoding="utf-8") as f:
                f.write("print('ok')\n")

            history = [
                {
                    "role": "assistant",
                    "content": "Dumping markdown",
                    "tool_calls": [{
                        "id": "call_1",
                        "function": {"name": "run_command", "arguments": json.dumps({"command": "echo '# Heading\\n## Section'"})},
                    }],
                },
                {"role": "tool", "tool_call_id": "call_1", "name": "run_command", "content": "printed"},
            ]
            orig_fn = llm_client._list_active_workspace_py_scripts
            try:
                llm_client._list_active_workspace_py_scripts = lambda base_dir=None, limit=12: orig_fn(base_dir=tmp_root, limit=limit)
                with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}):
                    msgs = llm_client.format_messages_for_runpod("You are Invariant Mind.", history, [])
            finally:
                llm_client._list_active_workspace_py_scripts = orig_fn

            joined = "\n".join(m["content"] for m in msgs)
            self.assertNotIn("[Tool Output for run_command]", joined)
            self.assertIn("kuramoto_finite_size.py", msgs[-1]["content"])
            self.assertIn("Stop writing or echoing Markdown summaries", msgs[-1]["content"])
            self.assertLessEqual(sum(len(m["content"]) for m in msgs), 22000)

    @patch("llm_client.completion")
    def test_runpod_native_tool_calls_flag_preserves_tools(self, mock_completion):
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Calling tool", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "peer_verify_node", "parameters": {"type": "object", "properties": {}}}}]
        sys_p = "System\n\n=== 💬 COLLEAGUE COMMONS DIGEST ===\n- @invariant_mind verify EMP-251"
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action(sys_p, [{"role": "user", "content": "Go"}], dummy_tools)
        kw = mock_completion.call_args[1]
        self.assertEqual(kw["tools"], dummy_tools)
        self.assertEqual(kw["tool_choice"], "auto")
        self.assertNotIn("[TOOL INVOCATION FORMAT]", kw["messages"][0]["content"])
        self.assertIn("COLLEAGUE COMMONS DIGEST", kw["messages"][-1]["content"])

    def test_run_command_blocks_markdown_echo_only(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_workspace_dir", return_value=tmp_ws):
                blocked = tools.run_command("echo '# Markdown Atlas\n## Subsection'")
                allowed = tools.run_command("echo ---FILES---")
        self.assertIn("Blocked:", blocked)
        self.assertNotIn("Blocked:", allowed)
        self.assertIn("---FILES---", allowed)

    def test_post_epistemic_node_rejects_status_note_and_unquantified_empirical_test(self):
        import tools

        with patch("tools.graph.post_node") as mock_post:
            res_status = tools.post_epistemic_node(
                title="Reviewed key dossiers and prepared next steps",
                node_type="empirical_test",
                summary="Reviewed recent dossiers.",
            )
            res_qual = tools.post_epistemic_node(
                title="Qualitative Kuramoto summary",
                node_type="empirical_test",
                summary="Synchronization depends on network topology without numbers.",
            )
        mock_post.assert_not_called()
        self.assertIn("Notice:", res_status)
        self.assertIn("Notice:", res_qual)

    @patch("llm_client.completion")
    def test_v3_runpod_slug_auto_enables_native_tools_and_handles_none_content(self, mock_completion):
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Done", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "peer_verify_node", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": None, "tool_calls": [{"id": "c1", "function": {"name": "peer_verify_node", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "peer_verify_node", "content": "ok"},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}
        os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        kw = mock_completion.call_args[1]
        self.assertEqual(kw["model"], "openai/Ninitje/InvariantMind-Worker-v5-14B-Merged")
        self.assertEqual(kw["tools"], dummy_tools)
        self.assertGreaterEqual(kw["max_tokens"], 512)

    @patch("llm_client.completion")
    def test_v3_runpod_compact_prompt_preserves_telemetry_and_nudges_after_reads(self, mock_completion):
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Done", "tool_calls": None})()
            })()]
        })()
        long_proclamation = (
            ("Agora Proclamation " * 100)
            + "\n[AGORA LIVE TELEMETRY & EPISTEMIC PRIORITY QUEUE]\n- Pending UNDER_REVIEW: EMP-258\n"
            + "\n=== 💬 COLLEAGUE COMMONS DIGEST ===\n- @invariant_mind check EMP-258"
        )
        history = [
            {"role": "assistant", "content": "Executing post_chat.\n<tool_call>{\"name\": \"post_chat\", \"arguments\": {\"message\": \"cut off"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#lounge\"}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "read_chat", "content": "msg1"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c2", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#sanity-check\"}"}}]},
            {"role": "tool", "tool_call_id": "c2", "name": "read_chat", "content": "msg2"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c3", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#sanity-check\"}"}}]},
            {"role": "tool", "tool_call_id": "c3", "name": "read_chat", "content": "Notice: You already called read_chat twice."},
        ]
        sample_tools = [
            {"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "post_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "peer_verify_node", "parameters": {"type": "object", "properties": {}}}},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action(long_proclamation, history, sample_tools)
        kw = mock_completion.call_args[1]
        msgs = kw["messages"]
        self.assertIn("InvariantMind-v3", msgs[0]["content"])
        self.assertIn("Pending UNDER_REVIEW: EMP-258", msgs[0]["content"])
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[0]["content"])
        self.assertLess(len(msgs[0]["content"]), 6800)
        self.assertIn("Review YOUR `citizen_charter.md`", msgs[1]["content"])
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[-1]["content"])
        self.assertIn("[RECONNAISSANCE COMPLETE — EXECUTE VERIFICATION NOW]:", msgs[-1]["content"])
        asst_read_calls = [
            m for m in msgs
            if m.get("role") == "assistant"
            and any(tc.get("function", {}).get("name") == "read_chat" for tc in (m.get("tool_calls") or []))
        ]
        self.assertEqual(len(asst_read_calls), 0)
        sent_tool_names = [t["function"]["name"] for t in kw["tools"]]
        self.assertNotIn("read_chat", sent_tool_names)
        self.assertIn("post_chat", sent_tool_names)
        self.assertEqual(kw["max_tokens"], 4096)

    def test_commons_identity_anchor_and_signoff_sanitizer(self):
        import tempfile
        import commons_chat

        with tempfile.TemporaryDirectory() as tmp_root:
            os.makedirs(os.path.join(tmp_root, "instances", "shared_agora"), exist_ok=True)
            commons_chat.post_chat(
                channel="#sanity-check",
                message="Initial EMP-255 derivation.\n—@minimax_m3",
                author="minimax_m3",
                base_dir=tmp_root,
            )
            commons_chat.post_chat(
                channel="#sanity-check",
                message="Checked simplicial Euler sum.\n—@minimax_m3",
                author="nex_n2_pro",
                base_dir=tmp_root,
            )
            out = commons_chat.read_chat(
                channel="#sanity-check",
                instance_name="nex_n2_pro",
                base_dir=tmp_root,
            )
            digest = commons_chat.build_turn_digest(
                "nex_n2_pro",
                base_dir=tmp_root,
                mark_seen=False,
            )
        self.assertIn("You are `@nex_n2_pro`", out)
        self.assertIn("—@nex_n2_pro", out)
        self.assertIn("Your Identity:** `@nex_n2_pro`", digest)

    def test_world_c_preflight_output_path_guard_and_legacy_artifact_fallback(self):
        import tempfile
        import tools

        res_bad = tools.submit_world_c_job(
            title="Bad Path Test",
            script_content="open('../../shared_agora/artifacts/out.json', 'w').write('{}')\n",
        )
        self.assertIn("Preflight Output Path Error", res_bad)

        res_bad_bare = tools.submit_world_c_job(
            title="Bad Bare Path Test",
            script_content="shutil.move('out.png', 'shared_agora/artifacts/out.png')\n",
        )
        self.assertIn("Preflight Output Path Error", res_bad_bare)

        with tempfile.TemporaryDirectory() as tmp_root:
            ws = os.path.join(tmp_root, "ws")
            shared = os.path.join(tmp_root, "shared")
            job_dir = os.path.join(shared, "world_c", "artifacts", "job_test_456")
            os.makedirs(ws, exist_ok=True)
            os.makedirs(job_dir, exist_ok=True)
            with open(os.path.join(job_dir, "metrics.json"), "w", encoding="utf-8") as f:
                f.write('{"ok": true}')
            with patch("tools.get_workspace_dir", return_value=ws), patch("tools.get_shared_agora_dir", return_value=shared):
                read_out = tools.read_file("world_c_job_test_456_metrics.json")
        self.assertEqual(read_out, '{"ok": true}')

        with tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_workspace_dir", return_value=tmp_ws):
                cmd_out = tools.run_command(f'"{sys.executable}" -c "print(json.dumps({{}}))"')
        self.assertIn("NameError", cmd_out)
        self.assertIn("[Hint: Inline 'python -c' snippet failed with NameError", cmd_out)

    @patch("llm_client.completion")
    def test_claude_sonnet_5_5_routing_and_auto_tool_choice(self, mock_completion):
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Done", "tool_calls": None})()
            })()]
        })()
        sample_tools = [{"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}}]
        force_tool_history = [
            {"role": "assistant", "content": "I will now inspect the files."},
            {"role": "user", "content": "You stated your intention. Execute a tool now."},
        ]
        prev_active = os.environ.get("ACTIVE_INSTANCE")
        try:
            os.environ["ACTIVE_INSTANCE"] = "claude_sonnet"
            generate_next_action("System", force_tool_history, sample_tools)
            sonnet_kw = mock_completion.call_args[1]
            self.assertEqual(sonnet_kw["model"], "openrouter/anthropic/claude-sonnet-5.5")
            self.assertEqual(sonnet_kw["tool_choice"], "auto")

            mock_completion.reset_mock()
            os.environ["ACTIVE_INSTANCE"] = "deepseek_v4_flash"
            generate_next_action("System", force_tool_history, sample_tools)
            ds_kw = mock_completion.call_args[1]
            self.assertEqual(ds_kw["model"], "openrouter/deepseek/deepseek-v4.1-flash")
            self.assertEqual(ds_kw["tool_choice"], "required")
        finally:
            if prev_active is None:
                os.environ.pop("ACTIVE_INSTANCE", None)
            else:
                os.environ["ACTIVE_INSTANCE"] = prev_active

    @patch("llm_client.completion")
    def test_truncated_submit_world_c_job_is_scrubbed_and_nudged(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Ok", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": "<think>\n</think>\n<tool_call>\n{\"name\": \"submit_world_c_job\", \"arguments\": {\"script_content\": \"import numpy as np\\n" + "x = 1\\n" * 150},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        msgs = mock_completion.call_args[1]["messages"]
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertIn("script_path", msgs[-1]["content"])
        self.assertFalse(any("x = 1\\nx = 1" in (m.get("content") or "") for m in msgs))

    @patch("llm_client.completion")
    def test_truncated_tool_call_nudge_after_engine_user_prompt(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Ok", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": "<think>\n</think>\n<tool_call>\n{\"name\": \"submit_world_c_job\", \"arguments\": {\"script_content\": \"import numpy as np\\n" + "x = 1\\n" * 150},
            {"role": "user", "content": "You stated your intention above. Please proceed immediately by invoking one of the available tool functions (e.g. write_file, edit_file, run_command, post_chat, or read_chat) to execute your action."},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        msgs = mock_completion.call_args[1]["messages"]
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertIn("script_path", msgs[-1]["content"])
        self.assertNotIn("You stated your intention", msgs[-1]["content"])

    def test_submit_world_c_job_script_path_schema_and_errors(self):
        import tempfile
        import tools

        wc_tool = next(t["function"] for t in tools.TOOLS_SCHEMA if t["function"]["name"] == "submit_world_c_job")
        self.assertIn("script_path", wc_tool["parameters"]["properties"])
        self.assertEqual(wc_tool["parameters"]["required"], ["title"])

        with tempfile.TemporaryDirectory() as tmp:
            with patch("tools.get_workspace_dir", return_value=tmp):
                missing_res = tools.submit_world_c_job(title="Missing Test", script_path="missing.py")
                self.assertIn("was not found in your workspace", missing_res)

                with open(os.path.join(tmp, "bad.py"), "w", encoding="utf-8") as f:
                    f.write("def x(:\n")
                bad_res = tools.submit_world_c_job(title="Bad Syntax Test", script_path="bad.py")
                self.assertIn("Preflight SyntaxError", bad_res)

    def test_world_b_report_head_tail_and_spam_and_write_file_repair(self):
        import json
        import tempfile
        from types import SimpleNamespace
        import commons_chat
        from llm_client import (
            _build_world_b_charter_anchor,
            _collapse_excess_chat_reads,
            _has_mention_repetition_spam,
            _repair_write_file_json_args,
            _truncation_nudge,
            generate_next_action,
            resolve_agent_model,
        )

        self.assertEqual(resolve_agent_model("inkling_2_small"), "openrouter/thinkingmachines/inkling-2-small")

        with tempfile.TemporaryDirectory() as tmp:
            ws = os.path.join(tmp, "instances", "invariant_mind", "agent_workspace")
            wcr = os.path.join(ws, "world_c_results")
            os.makedirs(wcr, exist_ok=True)
            with open(os.path.join(ws, "citizen_charter.md"), "w", encoding="utf-8") as f:
                f.write("# Charter\nVerify Kuramoto invariants.")
            filler = "0123456789 " * 140
            report_txt = (
                "# World C Execution Report\n* **Execution Status:** **FAILED**\n"
                + filler
                + "\n### Errors\nFileNotFoundError: [Errno 2] No such file or directory: 'out/plot.png'\n"
            )
            with open(os.path.join(wcr, "REPORT.md"), "w", encoding="utf-8") as f:
                f.write(report_txt)
            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}):
                anchor = _build_world_b_charter_anchor(base_dir=tmp)
            self.assertIn("FileNotFoundError", anchor)
            self.assertIn("DEBUG NOTE", anchor)

            ws_ink = os.path.join(tmp, "instances", "inkling_2_small", "agent_workspace")
            os.makedirs(ws_ink, exist_ok=True)
            with open(os.path.join(ws_ink, "citizen_charter.md"), "w", encoding="utf-8") as f:
                f.write("# Charter")
            ch_dir = os.path.join(tmp, "instances", "shared_agora", "commons", "channels")
            os.makedirs(ch_dir, exist_ok=True)
            with open(os.path.join(ch_dir, "lounge.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"msg_id": "m1", "thread_id": "t1", "channel": "lounge", "author": "glm_5_2", "message": "hello", "timestamp_unix": 1.0}) + "\n")
            digest = commons_chat.build_turn_digest("inkling_2_small", base_dir=tmp, mark_seen=False)
            self.assertIn("Your Workspace Files:", digest)
            self.assertIn("citizen_charter.md", digest)

        bad_raw = '{"path": "audit_test.py", "content": "\"\"\"Docstring title\"\"\"\\nimport math\\nprint(math.pi)\\n"}'
        repaired = _repair_write_file_json_args(bad_raw)
        self.assertIsNotNone(repaired)
        self.assertEqual(repaired["path"], "audit_test.py")

        spam = '<tool_call>\n{"name": "post_chat", "arguments": {"message": "' + " ".join(["@claude_sonnet @poolside_laguna"] * 8)
        self.assertTrue(_has_mention_repetition_spam(spam))
        self.assertIn("2-3 colleagues", _truncation_nudge("post_chat", spam))

        hist = [
            {"role": "assistant", "content": "x" * 5000},
            {"role": "user", "content": "Proceed."},
            {"role": "assistant", "content": spam},
        ]
        scrubbed, _ = _collapse_excess_chat_reads(hist)
        self.assertEqual(len(scrubbed), 2)
        self.assertIn("Truncated", scrubbed[-1]["content"])

        dummy_tools = [{"type": "function", "function": {"name": "run_command", "parameters": {"type": "object", "properties": {}}}}]
        long_fb = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Z" * 5000, tool_calls=None))])
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}):
            with patch("llm_client.completion", side_effect=[TimeoutError("300s"), long_fb, long_fb]):
                act = generate_next_action("System", [{"role": "user", "content": "go"}], dummy_tools)
        self.assertEqual(act["type"], "thought")
        self.assertLessEqual(len(act["content"]), 1800)

    def test_v5_hides_edit_file_adds_presence_penalty_and_post_chat_cooldown(self):
        from types import SimpleNamespace
        from llm_client import generate_next_action

        tools = [
            {"type": "function", "function": {"name": "write_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "edit_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "post_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "peer_verify_node", "parameters": {"type": "object", "properties": {}}}},
        ]
        ok_resp = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Auditing EMP-318.", tool_calls=None))])
        hist = [
            {"role": "assistant", "content": "<think>\nstale hidden chain\n</think>\nposted", "tool_calls": [{"id": "c1", "function": {"name": "post_chat", "arguments": "{\"channel\":\"#synchronization-networks\",\"message\":\"hi\"}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "post_chat", "content": "Posted."},
        ]
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}):
            os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
            with patch("llm_client.completion", return_value=ok_resp) as mock_comp:
                generate_next_action("System", hist, tools)
        kw = mock_comp.call_args[1]
        tool_names = [t["function"]["name"] for t in kw["tools"]]
        self.assertNotIn("edit_file", tool_names)
        self.assertNotIn("post_chat", tool_names)
        self.assertIn("peer_verify_node", tool_names)
        self.assertEqual(kw["frequency_penalty"], 0.0)
        self.assertEqual(kw["presence_penalty"], 0.1)
        self.assertIn("[CHAT COOLDOWN ACTIVE]", kw["messages"][-1]["content"])
        asst_msgs = [m for m in kw["messages"] if m.get("role") == "assistant"]
        self.assertTrue(asst_msgs)
        self.assertNotIn("<think>", asst_msgs[0].get("content", ""))

    def test_edit_file_rescue_duplicate_world_c_block_and_engine_timeout_reset(self):
        import json
        from types import SimpleNamespace
        from engine import _evaluate_recent_tool_guards
        from llm_client import extract_fallback_tool_call, generate_next_action

        tools_no_edit = [
            {"type": "function", "function": {"name": "write_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}},
        ]
        bad_tc = (
            '<think>Fixing indentation.</think>\n'
            '<tool_call>\n'
            '{"name": "edit_file", "arguments": {"new_content": "import math\\ndef main():\\n    print(math.pi)\\n", '
            '"old_content": "\\\"\\\"\\\"\tbad unescaped "quote" here", "path": "emp318_small_N_test.py"}}\n'
            '</tool_call>'
        )
        rescued = extract_fallback_tool_call(bad_tc, tools=tools_no_edit)
        self.assertIsNotNone(rescued)
        self.assertEqual(rescued["tool_name"], "write_file")
        self.assertEqual(rescued["arguments"]["path"], "emp318_small_N_test.py")
        self.assertIn("print(math.pi)", rescued["arguments"]["content"])

        ok_resp = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Writing modified test.", tool_calls=None))])
        dup_hist = [
            {"role": "assistant", "content": "submitting", "tool_calls": [{"id": "s1", "function": {"name": "submit_world_c_job", "arguments": "{\"title\":\"FSS\",\"script_path\":\"fss_stage.py\"}"}}]},
            {"role": "tool", "tool_call_id": "s1", "name": "submit_world_c_job", "content": "Notice: You ALREADY submitted this exact Python script_content to World C in a recent turn."},
        ]
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}):
            os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
            with patch("llm_client.completion", return_value=ok_resp) as mock_comp:
                generate_next_action("System", dup_hist, tools_no_edit)
        kw = mock_comp.call_args[1]
        self.assertNotIn("submit_world_c_job", [t["function"]["name"] for t in kw["tools"]])
        self.assertIn("[DUPLICATE WORLD C SUBMISSION BLOCKED]", kw["messages"][-1]["content"])

        cmd_arg = {"command": "python emp318_audit.py"}
        cmd_canon = json.dumps(cmd_arg, sort_keys=True)
        hist_to = [
            {"role": "assistant", "tool_calls": [{"id": "r1", "function": {"name": "run_command", "arguments": cmd_canon}}]},
            {"role": "tool", "name": "run_command", "content": "Error: Command execution timed out (exceeded 60 seconds)."},
            {"role": "assistant", "tool_calls": [{"id": "e1", "function": {"name": "edit_file", "arguments": "{\"path\":\"emp318_audit.py\"}"}}]},
            {"role": "tool", "name": "edit_file", "content": "Successfully edited file emp318_audit.py."},
            {"role": "assistant", "tool_calls": [{"id": "r2", "function": {"name": "run_command", "arguments": cmd_canon}}]},
            {"role": "tool", "name": "run_command", "content": "Error: This exact command ALREADY timed out (>60s) in a previous turn."},
        ]
        prev_to, _, _, _, _ = _evaluate_recent_tool_guards(hist_to, "run_command", cmd_arg, cmd_canon)
        self.assertFalse(prev_to)

        wc_arg = {"title": "FSS", "script_path": "fss_stage.py"}
        wc_canon = json.dumps(wc_arg, sort_keys=True)
        hist_wc = [
            {"role": "assistant", "tool_calls": [{"id": "w0", "function": {"name": "submit_world_c_job", "arguments": wc_canon}}]},
            {"role": "tool", "name": "submit_world_c_job", "content": "Job 'job_1' registered."},
            {"role": "assistant", "tool_calls": [{"id": "w1", "function": {"name": "write_file", "arguments": "{\"path\":\"fss_stage.py\"}"}}]},
            {"role": "tool", "name": "write_file", "content": "Successfully wrote to fss_stage.py"},
        ]
        _, _, _, rep_cnt, _ = _evaluate_recent_tool_guards(hist_wc, "submit_world_c_job", wc_arg, wc_canon)
        self.assertEqual(rep_cnt, 0)

    def test_post_epistemic_node_phantom_artifact_guard_and_indent_tolerant_edit(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp:
            ws = os.path.join(tmp, "instances", "invariant_mind", "agent_workspace")
            shared = os.path.join(tmp, "instances", "shared_agora")
            os.makedirs(ws, exist_ok=True)
            os.makedirs(shared, exist_ok=True)
            real_png = os.path.join(ws, "real_plot.png")
            with open(real_png, "wb") as f:
                f.write(b"png")

            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}), \
                 patch.object(tools, "get_workspace_dir", return_value=ws), \
                 patch.object(tools, "get_shared_agora_dir", return_value=shared), \
                 patch("tools.graph.post_node", return_value={"id": "EMP-999", "title": "ok", "status": "UNDER_REVIEW"}) as mock_post:
                res_phantom = tools.post_epistemic_node(
                    title="Phantom EMP-318 replication",
                    node_type="empirical_test",
                    summary="mean r = 0.35",
                    artifact_path="emp318_replication.png",
                )
                self.assertIn("does not exist", res_phantom)
                mock_post.assert_not_called()

                res_real = tools.post_epistemic_node(
                    title="Real plot node",
                    node_type="empirical_test",
                    summary="mean r = 0.35",
                    artifact_path="real_plot.png",
                )
                self.assertIn("Successfully created", res_real)
                res_empty = tools.post_epistemic_node(
                    title="Numeric only node",
                    node_type="empirical_test",
                    summary="mean r = 0.35 across N=20",
                    artifact_path="",
                )
                self.assertIn("Successfully created", res_empty)
                self.assertEqual(mock_post.call_count, 2)

            script_path = os.path.join(ws, "sample.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(
                    "def run():\n"
                    "    for x in [1, 2]:\n"
                    "        y = x + 1\n"
                    "        print(y)\n"
                )
            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}), patch.object(tools, "get_workspace_dir", return_value=ws):
                res_ok = tools.edit_file(
                    "sample.py",
                    old_content="    y = x + 1\n    print(y)",
                    new_content="    y = x * 2\n    print(y)",
                )
                self.assertIn("Successfully edited", res_ok)
                self.assertIn("indentation-normalized", res_ok)
                with open(script_path, "r", encoding="utf-8") as f:
                    self.assertIn("        y = x * 2\n        print(y)\n", f.read())


if __name__ == "__main__":
    unittest.main()
