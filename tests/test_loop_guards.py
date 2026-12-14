import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from loop_guards import canonical_args, count_unchanged_identical_calls


def _asst_call(name, args_dict, raw_args=None):
    return {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {
                "id": "call_1",
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": raw_args if raw_args is not None else json.dumps(args_dict),
                },
            }
        ],
    }


def _tool_resp(name, text="ok"):
    return {"role": "tool", "tool_call_id": "call_1", "name": name, "content": text}


class TestLoopGuards(unittest.TestCase):
    def test_detects_abab_alternating_reruns(self):
        cmd_a = "python3 -c \"print('A')\""
        cmd_b = "python3 -c \"print('B')\""
        history = [
            _asst_call("run_command", {"command": cmd_a}),
            _tool_resp("run_command", "A"),
            _asst_call("run_command", {"command": cmd_b}),
            _tool_resp("run_command", "B"),
            _asst_call("run_command", {"command": cmd_a}),
            _tool_resp("run_command", "A"),
            _asst_call("run_command", {"command": cmd_b}),
            _tool_resp("run_command", "B"),
        ]
        self.assertEqual(
            count_unchanged_identical_calls(history, "run_command", canonical_args({"command": cmd_a})),
            2,
        )

    def test_write_file_resets_unchanged_rerun_count(self):
        cmd_a = "python3 -c \"print('A')\""
        cmd_b = "python3 -c \"print('B')\""
        history = [
            _asst_call("run_command", {"command": cmd_a}),
            _tool_resp("run_command", "A"),
            _asst_call("run_command", {"command": cmd_b}),
            _tool_resp("run_command", "B"),
            _asst_call("run_command", {"command": cmd_a}),
            _tool_resp("run_command", "A"),
            _asst_call("write_file", {"path": "next.py", "content": "print(1)\n"}),
            _tool_resp("write_file", "ok"),
        ]
        self.assertEqual(
            count_unchanged_identical_calls(history, "run_command", canonical_args({"command": cmd_a})),
            0,
        )

    def test_ignores_other_tools_and_normalizes_unsorted_json_args(self):
        history = [
            _asst_call("write_file", {}, raw_args='{"b": 2, "a": 1}'),
            _tool_resp("write_file", "ok"),
            _asst_call("other_tool", {}, raw_args='{"b": 2, "a": 1}'),
            _tool_resp("other_tool", "ok"),
            _asst_call("run_command", {}, raw_args='{"extra": 2, "command": "python3 x.py"}'),
            _tool_resp("run_command", "ok"),
        ]
        target = canonical_args({"command": "python3 x.py", "extra": 2})
        self.assertEqual(count_unchanged_identical_calls(history, "run_command", target), 1)


if __name__ == "__main__":
    unittest.main()
