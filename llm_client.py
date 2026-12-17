import os
import sys
import re
import ast
import uuid
import json
import time
from dotenv import load_dotenv
from litellm import completion

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

def estimate_tokens(obj) -> int:
    """Accurately estimate token count of an object (message dict, list of messages, or tools schema)."""
    if not obj:
        return 0
    try:
        serialized = json.dumps(obj, ensure_ascii=False)
        return int(len(serialized) / 3.2)
    except Exception:
        return len(str(obj)) // 3

_INLINE_TOOL_RE = re.compile(
    r"(?:\[\s*(?:read_file|write_file|edit_file|run_command|search_web|submit_world_c_job|check_world_c_job|"
    r"report_issue_to_substrate|report_bug|contact_architect|post_epistemic_node|peer_verify_node|"
    r"query_epistemic_graph|send_agent_dispatch|read_agent_inbox|export_treaty_to_embassy|"
    r"post_chat|read_chat|send_chat|post_message|read_channel)\s*\(|!function_call:|<tool_call>|"
    r"```(?:json)?\s*\{\s*\"(?:name|call|tool)\"\s*:)"
)

def strip_inline_tool_syntax(text: str) -> str:
    """Strips inline bracketed tool calls ([tool(...)]) and any hallucinated roleplay following the first inline call."""
    if not text or not isinstance(text, str):
        return text or ""
    m = _INLINE_TOOL_RE.search(text)
    if m:
        return text[:m.start()].strip()
    return text.strip()

def prune_history(history: list, max_messages: int = 24, max_content_chars: int = 8000, max_prompt_tokens: int = 10000) -> list:
    """Limits history length by message count and token budget. Preserves initial system prompt,
    deduplicates thoughts, truncates oversized messages, and packs backwards to guarantee context fit."""
    if not history:
        return []

    system_msg = None
    work_history = list(history)
    if work_history and work_history[0].get("role") == "system":
        system_msg = dict(work_history.pop(0))

    deduped = []
    for msg in work_history:
        if msg.get("role") == "assistant" and not msg.get("tool_calls"):
            if deduped and deduped[-1].get("role") == "assistant" and not deduped[-1].get("tool_calls"):
                continue
        if (
            msg.get("role") == "tool"
            and str(msg.get("content", "")).startswith("Notice: You ALREADY ")
            and len(deduped) >= 3
            and deduped[-1].get("role") == "assistant"
            and deduped[-2].get("role") == "tool"
            and str(deduped[-2].get("content", "")).startswith("Notice: You ALREADY ")
        ):
            deduped.pop()
            continue
        cleaned_msg = dict(msg)
        if cleaned_msg.get("role") == "assistant" and cleaned_msg.get("content"):
            cleaned_msg["content"] = strip_inline_tool_syntax(cleaned_msg["content"])
        deduped.append(cleaned_msg)

    for msg in deduped:
        content = msg.get("content")
        if isinstance(content, str) and len(content) > max_content_chars:
            half = max_content_chars // 2
            head = content[:half]
            tail = content[-half:]
            msg["content"] = f"{head}\n\n... [TRUNCATED {len(content) - max_content_chars} CHARS FOR CONTEXT WINDOW] ...\n\n{tail}"

    sys_tokens = estimate_tokens(system_msg) if system_msg else 0
    effective_budget = max(2000, max_prompt_tokens - sys_tokens)

    selected = []
    accumulated_tokens = 0
    for msg in reversed(deduped):
        msg_tokens = estimate_tokens(msg)
        if accumulated_tokens + msg_tokens > effective_budget and len(selected) >= 2:
            break
        if len(selected) >= max_messages:
            break
        selected.append(msg)
        accumulated_tokens += msg_tokens

    selected.reverse()

    while selected and selected[0].get("role") == "tool":
        selected.pop(0)

    if selected and selected[-1].get("role") == "assistant" and selected[-1].get("tool_calls"):
        selected.pop()

    if system_msg:
        selected.insert(0, system_msg)
    elif selected and selected[0].get("role") == "assistant":
        selected.insert(0, {"role": "user", "content": "Please continue with your action in the Agora."})

    return selected

def merge_consecutive_messages(messages: list) -> list:
    merged = []
    for msg in messages:
        if not merged:
            merged.append(msg)
            continue
        prev = merged[-1]
        if msg["role"] == prev["role"] and msg["role"] in ("assistant", "user"):
            if msg.get("content"):
                if msg["role"] == "assistant" and not prev.get("tool_calls") and not msg.get("tool_calls"):
                    # Keep only the latest thought when consecutive assistant turns had no tool calls,
                    # preventing multi-turn thought-loop repetition from conditioning future turns.
                    prev["content"] = msg["content"]
                elif prev.get("content"):
                    prev["content"] = prev["content"] + "\n\n" + msg["content"]
                else:
                    prev["content"] = msg["content"]
            if "tool_calls" in msg and msg["tool_calls"]:
                if "tool_calls" not in prev:
                    prev["tool_calls"] = []
                existing_ids = {tc.get("id") for tc in prev["tool_calls"]}
                for tc in msg["tool_calls"]:
                    if tc.get("id") not in existing_ids:
                        prev["tool_calls"].append(tc)
        else:
            merged.append(msg)
    return merged

def _is_runpod_markdown_echo_cmd(cmd: str) -> bool:
    """Detects no-op echo/printf shell commands used to dump Markdown prose instead of running code."""
    if not cmd:
        return False
    c = cmd.strip()
    cl = c.lower()
    if not re.match(r"^(?:echo|printf)\b", cl):
        return False
    if "python" in cl:
        return False
    return ("# " in c) or ("## " in c) or (".md" in cl and len(c) > 60)


_PASSIVE_SHELL_VERBS = {
    "ls", "dir", "pwd", "find", "head", "tail", "cat", "wc", "stat", "du", "file", "which", "grep", "egrep", "fgrep", "tree"
}
_ACTIVE_SHELL_TOKENS = (
    "python", "python3", "pytest", "pip", "uv", "gcc", "g++", "rustc", "cargo", "node", "bash ", "sh ",
    "cp ", "mv ", "rm ", "mkdir ", "touch ", "sed -i", "perl -i", "patch ", "git "
)


def is_passive_recon_shell_cmd(cmd: str) -> bool:
    """Returns True when a shell command only inspects directories/files (e.g. ls, find, cat, head)
    without executing code or mutating workspace state."""
    if not cmd or not isinstance(cmd, str):
        return False
    c = cmd.strip()
    if not c:
        return False
    cl = c.lower()
    if any(tok in cl for tok in _ACTIVE_SHELL_TOKENS):
        return False
    cleaned_redir = re.sub(r"2>\s*/dev/null|2>&1|1>&2", "", cl)
    if ">" in cleaned_redir or "tee " in cleaned_redir:
        return False
    segments = re.split(r"&&|\|\||;|\||\n", c)
    saw_recon_verb = False
    for seg in segments:
        s = seg.strip()
        if not s:
            continue
        tokens = s.split()
        if not tokens:
            continue
        first = os.path.basename(tokens[0]).lower()
        if first in ("cd", "echo", "printf", "true"):
            continue
        if first in _PASSIVE_SHELL_VERBS:
            saw_recon_verb = True
            continue
        return False
    return saw_recon_verb


def is_passive_recon_tool_call(tool_name: str, arguments) -> bool:
    """Classifies passive read/browse tool calls (read_chat, read_file, query_epistemic_graph, or ls/find shell commands)."""
    if tool_name in ("read_chat", "read_channel", "read_file", "read_agent_inbox", "query_epistemic_graph"):
        return True
    if tool_name == "run_command":
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except Exception:
                arguments = {"command": arguments}
        if isinstance(arguments, dict):
            return is_passive_recon_shell_cmd(str(arguments.get("command", "")))
    return False

def _list_active_workspace_py_scripts(base_dir: str = None, limit: int = 12) -> list:
    """Returns up to `limit` real .py filenames in the active instance's workspace so small models stop hallucinating script names."""
    inst = os.getenv("ACTIVE_INSTANCE", "").strip()
    if not inst:
        return []
    root = base_dir or os.path.dirname(os.path.abspath(__file__))
    ws = os.path.join(root, "instances", inst, "agent_workspace")
    if not os.path.isdir(ws):
        return []
    found = []
    for sub in ("", "workspace"):
        d = os.path.join(ws, sub) if sub else ws
        if not os.path.isdir(d):
            continue
        try:
            for fname in os.listdir(d):
                if fname.endswith(".py"):
                    fp = os.path.join(d, fname)
                    if os.path.isfile(fp):
                        rel = f"{sub}/{fname}" if sub else fname
                        found.append((os.path.getmtime(fp), rel))
        except Exception:
            pass
    found.sort(reverse=True)
    return [rel for _, rel in found[:limit]]


def _has_mention_repetition_spam(text: str) -> bool:
    """Detects runaway @handle repetition loops in model outputs or post_chat tool calls."""
    if not text or not isinstance(text, str):
        return False
    handles = re.findall(r"@[a-zA-Z0-9_]{3,}", text)
    if len(handles) >= 18:
        return True
    if len(handles) >= 12 and len(set(h.lower() for h in handles)) <= len(handles) // 2:
        return True
    return False


def _repair_write_file_json_args(raw_args: str):
    """Recovers valid {'path': ..., 'content': ...} when small models emit unescaped quotes or control chars in write_file/edit_file."""
    if not raw_args or not isinstance(raw_args, str):
        return None
    s = raw_args.strip()
    if not s.endswith("}"):
        return None
    m_path = re.search(r'"path"\s*:\s*"([^"\\\r\n]+)"', s)
    if not m_path:
        return None
    path_val = m_path.group(1).strip()
    if not path_val or ".." in path_val.replace("\\", "/").split("/"):
        return None
    m_c = re.search(r'"(?:new_content|content)"\s*:\s*"', s)
    if not m_c:
        return None
    c_start = m_c.end()
    if m_path.start() < m_c.start():
        m_tail = re.search(r'"\s*,\s*"old_content"\s*:', s[c_start:])
        end_idx = (c_start + m_tail.start()) if m_tail else s.rfind('"')
    else:
        m_tail = re.search(r'"\s*,\s*"(?:old_content|path)"\s*:', s[c_start:])
        if not m_tail:
            return None
        end_idx = c_start + m_tail.start()
    if end_idx <= c_start:
        return None
    raw_content = s[c_start:end_idx]

    def _unescape(match):
        tok = match.group(0)
        mapping = {
            r"\n": "\n",
            r"\t": "\t",
            r"\r": "\r",
            r'\"': '"',
            r"\\": "\\",
            r"\/": "/",
            r"\b": "\b",
            r"\f": "\f",
        }
        if tok in mapping:
            return mapping[tok]
        if tok.startswith(r"\u") and len(tok) == 6:
            try:
                return chr(int(tok[2:], 16))
            except Exception:
                return tok
        return tok

    decoded = re.sub(r'\\(?:u[0-9a-fA-F]{4}|[ntr"\\/bf])', _unescape, raw_content)
    if path_val.endswith(".py"):
        try:
            ast.parse(decoded)
        except Exception:
            return None
    elif len(decoded.strip()) < 20:
        return None
    return {"path": path_val, "content": decoded}


def _coerce_edit_to_write(tool_name: str, args, known_tools: set):
    """Translates edit_file(path, new_content) into write_file(path, content) when safe or when edit_file is hidden."""
    if tool_name != "edit_file" or not isinstance(args, dict) or not args.get("path") or "new_content" not in args:
        return tool_name, args
    if not args.get("old_content"):
        return "write_file", {"path": args["path"], "content": args["new_content"]}
    if "edit_file" not in known_tools and "write_file" in known_tools:
        nc = str(args.get("new_content") or "")
        path_val = str(args["path"])
        if path_val.endswith(".py"):
            if any(k in nc for k in ("import ", "from ", "def ")):
                try:
                    ast.parse(nc)
                    return "write_file", {"path": path_val, "content": nc}
                except Exception:
                    return tool_name, args
        elif len(nc.strip()) >= 80:
            return "write_file", {"path": path_val, "content": nc}
    return tool_name, args


def _detect_truncated_tool_call(text: str):
    """Name of a `<tool_call>` block that was opened but never closed (output-limit truncation), else None."""
    if not text or "<tool_call>" not in text:
        return None
    tail = text.rsplit("<tool_call>", 1)[1]
    if "</tool_call>" in tail:
        return None
    m = re.search(r'"name"\s*:\s*"([A-Za-z0-9_]+)"', tail)
    return m.group(1) if m else "unknown"


def _truncation_nudge(truncated_tool, raw_text: str = ""):
    if _has_mention_repetition_spam(raw_text) or truncated_tool == "post_chat":
        return (
            "Your previous `post_chat` call entered an `@mention` repetition loop and was cut off before `</tool_call>`. "
            "Re-issue `post_chat` mentioning at most 2-3 colleagues and state your numerical findings concisely."
        )
    if truncated_tool == "submit_world_c_job":
        ws_scripts = _list_active_workspace_py_scripts(limit=5)
        scripts_hint = f" Recent workspace scripts: {', '.join(ws_scripts)}." if ws_scripts else ""
        return (
            "Your previous `submit_world_c_job` call was cut off by the output-token limit because you pasted the whole "
            "script into `script_content`. Do NOT inline code. Your script is already saved in your workspace: call "
            "`submit_world_c_job` with a short `title` and `script_path` set to the saved .py filename (plus optional "
            "`stage_name` / `resume_from_job_id`)." + scripts_hint
        )
    if truncated_tool and truncated_tool != "edit_file":
        return (
            f"Your previous `{truncated_tool}` call was cut off by the output-token limit. Re-issue a shorter call: save long "
            "code once via `write_file` (no repeated blocks), then run it via `run_command` or submit it via "
            "`submit_world_c_job` with `script_path`."
        )
    return None

def format_messages_for_runpod(system_prompt: str, history: list, tools: list) -> list:
    """Serializes conversation history for the sovereign RunPod vLLM endpoint using explicit
    markdown ```json tool call blocks in assistant content and user-role tool outputs, avoiding
    vLLM Jinja <tool_call>/<|im_start|> token collisions and conditioning 100% tool execution."""
    tool_Entries = []
    if tools:
        for t in tools:
            if isinstance(t, dict) and "function" in t:
                fn = t["function"]
                params = list(fn.get("parameters", {}).get("properties", {}).keys())
                tool_Entries.append(f"{fn.get('name')}({', '.join(params)})")
    tools_summary = (
        ", ".join(tool_Entries)
        if tool_Entries
        else "run_command(command), write_file(path, content), read_file(path), edit_file(path, old_content, new_content), submit_world_c_job(title, script_content), check_world_c_job(job_id), peer_verify_node(node_id, verdict, critique_notes), read_chat(channel), post_chat(channel, message)"
    )

    digest_marker = "=== 💬 COLLEAGUE COMMONS DIGEST"
    digest_block = ""
    base_system_prompt = system_prompt or ""
    if digest_marker in base_system_prompt:
        d_idx = base_system_prompt.find(digest_marker)
        digest_block = base_system_prompt[d_idx:].strip()[:2500]
        base_system_prompt = base_system_prompt[:d_idx].strip()

    sys_content = (
        base_system_prompt
        + f"\n\n[AVAILABLE TOOLS]: {tools_summary}\n"
        + "IMPORTANT: All scientific Python libraries (numpy, scipy, matplotlib, pandas, h5py, pyyaml, networkx, scikit-learn, colony_lib) are ALREADY pre-installed. NEVER run 'pip install'.\n"
        + "CRITICAL INSTRUCTION: At the end of EVERY response, you MUST invoke exactly one tool by outputting a ```json code block with \"name\" and \"arguments\", for example:\n"
        + "```json\n{\"name\": \"run_command\", \"arguments\": {\"command\": \"python3 script.py\"}}\n```"
    )
    msgs = [{"role": "system", "content": sys_content}]

    pruned = prune_history(history, max_messages=10, max_content_chars=3500, max_prompt_tokens=6000)
    last_occurrence = {}
    last_tool_name = None
    last_tool_args = {}
    for idx, entry in enumerate(pruned):
        tcs = (entry.get("tool_calls") or []) if entry.get("role") == "assistant" else []
        if tcs:
            func = tcs[0].get("function", {})
            fn_n = func.get("name", "run_command")
            raw_args = func.get("arguments", "{}")
            try:
                p_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                p_args = {}
            if not isinstance(p_args, dict):
                p_args = {}
            last_tool_name = fn_n
            last_tool_args = p_args
            if fn_n == "post_epistemic_node":
                sig = "post_epistemic_node"
            elif fn_n == "write_file" and str(p_args.get("path", "")).lower().endswith(".md"):
                sig = "write_file(.md)"
            else:
                sig = f"{fn_n}({json.dumps(p_args, sort_keys=True)})"
            last_occurrence[sig] = idx

    recent_calls = []
    skip_next_tool = False
    for idx, entry in enumerate(pruned):
        role = entry.get("role")
        content = (entry.get("content") or "").strip()
        tcs = entry.get("tool_calls") or []
        if role == "assistant":
            if not tcs:
                # Skip thought-only assistant turns so in-context examples always end with a ```json tool call
                skip_next_tool = False
                continue
            tc = tcs[0]
            func = tc.get("function", {})
            fn_name = func.get("name", "run_command")
            raw_args = func.get("arguments", "{}")
            try:
                parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                parsed_args = {}
            if not isinstance(parsed_args, dict):
                parsed_args = {}
            if fn_name == "post_epistemic_node":
                call_sig = "post_epistemic_node"
            elif fn_name == "write_file" and str(parsed_args.get("path", "")).lower().endswith(".md"):
                call_sig = "write_file(.md)"
            else:
                call_sig = f"{fn_name}({json.dumps(parsed_args, sort_keys=True)})"
            is_skipped_stub = fn_name == "write_file" and '"status": "SKIPPED"' in json.dumps(parsed_args)
            is_pip_install = fn_name == "run_command" and "pip install" in str(parsed_args.get("command", "")).lower()
            is_echo_md = fn_name == "run_command" and _is_runpod_markdown_echo_cmd(str(parsed_args.get("command", "")))
            if last_occurrence.get(call_sig) != idx or is_skipped_stub or is_pip_install or is_echo_md:
                skip_next_tool = True
                continue
            recent_calls.append(f"{fn_name}({json.dumps(parsed_args, ensure_ascii=False)[:80]})")
            skip_next_tool = False
            display_args = dict(parsed_args) if isinstance(parsed_args, dict) else parsed_args
            if isinstance(display_args, dict) and idx < len(pruned) - 2:
                for k in ("content", "script_content", "new_content", "old_content"):
                    val = display_args.get(k)
                    if isinstance(val, str) and len(val) > 1200:
                        display_args[k] = val[:600] + "\n... [truncated historical payload] ...\n" + val[-400:]
            json_block = json.dumps({"name": fn_name, "arguments": display_args}, ensure_ascii=False)
            thought_part = content if content else f"Executing {fn_name}."
            msgs.append({
                "role": "assistant",
                "content": f"{thought_part}\n\n```json\n{json_block}\n```",
            })
        elif role == "tool":
            if skip_next_tool:
                continue
            t_name = entry.get("name", "tool")
            msgs.append({
                "role": "user",
                "content": f"[Tool Output for {t_name}]:\n{content}\n\nState your brief scientific analysis and end your response with a ```json tool call block.",
            })
        elif role == "user":
            if "You stated your intention" in content:
                continue
            msgs.append({
                "role": "user",
                "content": f"{content}\n\nState your brief scientific analysis and end your response with a ```json tool call block.",
            })

    msgs = merge_consecutive_messages(msgs)
    if len(msgs) == 1 or msgs[-1]["role"] == "assistant":
        msgs.append({
            "role": "user",
            "content": "Proceed with your next scientific step and end your response with a ```json tool call block.",
        })

    extra_footer = ""
    if digest_block and last_tool_name not in ("read_chat", "post_chat", "read_channel", "send_chat", "post_message"):
        extra_footer += f"\n\n{digest_block}"
        dl = digest_block.lower()
        if "@invariant_mind" in dl or "@all" in dl or "unread" in dl:
            extra_footer += (
                "\n📣 [COLLEAGUE MENTIONS WAITING]: Colleagues referenced you or posted active threads in the Commons Digest above. "
                "Engage via 'read_chat' or 'post_chat', or submit a computation via 'submit_world_c_job'."
            )

    py_scripts = _list_active_workspace_py_scripts()
    if py_scripts:
        extra_footer += (
            f"\n📁 [EXISTING .py SCRIPTS IN YOUR WORKSPACE]: {', '.join(py_scripts)}. "
            "NEVER run nonexistent .py filenames — run one of these, write a new .py via 'write_file', or submit via 'submit_world_c_job'."
        )

    if recent_calls:
        extra_footer += (
            f"\n⚠️ [ANTI-LOOP GUARD]: You ALREADY executed {', '.join(recent_calls[-2:])} above. "
            "Do NOT repeat the same tool call with identical arguments, NEVER run 'pip install', "
            "NEVER use 'echo' in run_command to dump Markdown, and do NOT write 'SKIPPED' placeholders — "
            "invoke a DIFFERENT tool or updated arguments (e.g., peer_verify_node, read_chat, post_chat, submit_world_c_job, write_file for a .py script, or run_command executing python3) to advance your work."
        )

    last_is_md_write = last_tool_name == "write_file" and str(last_tool_args.get("path", "")).lower().endswith(".md")
    last_is_echo_md = last_tool_name == "run_command" and _is_runpod_markdown_echo_cmd(str(last_tool_args.get("command", "")))
    if last_tool_name == "write_file" and str(last_tool_args.get("path", "")).lower().endswith(".py"):
        py_p = last_tool_args.get("path")
        extra_footer += (
            f"\n👉 [NEXT STEP]: You just wrote '{py_p}'. Now execute it by outputting a ```json block with "
            f'{{"name": "run_command", "arguments": {{"command": "python3 {py_p}"}}}} (or "submit_world_c_job").'
        )
    elif last_is_md_write or last_is_echo_md:
        extra_footer += (
            "\n👉 [NEXT STEP]: Stop writing or echoing Markdown summaries. Now output a concrete ```json tool call to "
            "`peer_verify_node`, `read_chat` (`{\"name\": \"read_chat\", \"arguments\": {\"channel\": \"#sanity-check\"}}`), "
            "`submit_world_c_job`, or `run_command` executing an actual Python script."
        )
    elif last_tool_name == "post_epistemic_node":
        extra_footer += (
            "\n👉 [NEXT STEP]: You ALREADY published an epistemic node ('post_epistemic_node') on your last turn. "
            "Do NOT call 'post_epistemic_node' again right now — instead call 'query_epistemic_graph', 'read_agent_inbox', 'peer_verify_node', or 'run_command'."
        )

    # Enforce hard total character cap (~22,000 chars <= ~9,500 Qwen tokens) including surfaced digest & guards
    while len(msgs) > 3 and sum(len(m.get("content", "")) for m in msgs) + len(extra_footer) > 22000:
        msgs.pop(1)
        if len(msgs) > 2 and msgs[1].get("role") == "assistant":
            msgs.pop(1)
    if msgs and msgs[-1]["role"] == "user" and extra_footer:
        remaining_budget = max(0, 22000 - sum(len(m.get("content", "")) for m in msgs))
        if len(extra_footer) > remaining_budget and remaining_budget >= 400:
            extra_footer = extra_footer[:remaining_budget]
        msgs[-1]["content"] += extra_footer
    return msgs

def extract_fallback_tool_call(content: str, tools: list = None) -> dict:
    """Fallback extractor for models that emit tool calls in plaintext, JSON, or bracketed format."""
    if not content:
        return None

    known_tools = set([
        "post_epistemic_node", "peer_verify_node", "query_epistemic_graph",
        "send_agent_dispatch", "read_agent_inbox", "export_treaty_to_embassy",
        "read_file", "write_file", "edit_file", "run_command", "search_web", "submit_world_c_job",
        "check_world_c_job", "report_issue_to_substrate",
        "post_chat", "read_chat", "send_chat", "post_message", "read_channel"
    ])
    if tools:
        for t in tools:
            if isinstance(t, dict) and "function" in t:
                fn_name = t["function"].get("name")
                if fn_name:
                    known_tools.add(fn_name)

    # 1. Check for !function_call: syntax
    fc_idx = content.find("!function_call:")
    if fc_idx != -1:
        brace_idx = content.find("{", fc_idx)
        if brace_idx != -1:
            try:
                data, _ = json.JSONDecoder().raw_decode(content[brace_idx:])
                tool_name = data.get("call") or data.get("name")
                args = data.get("arguments", {})
                if tool_name in known_tools:
                    return {
                        "type": "tool_call",
                        "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                        "tool_name": tool_name,
                        "arguments": args,
                        "content": strip_inline_tool_syntax(content[:fc_idx]),
                    }
            except Exception:
                pass

    # 2. Check for markdown json codeblocks
    # 1c. Check for Gemini native call:default_api:<tool>{key:val} syntax
    gem_call = re.search(r'call:(?:default_api:)?([a-zA-Z0-9_]+)\{([^}]+)\}', content, re.DOTALL)
    if gem_call and gem_call.group(1) in known_tools:
        t_name = gem_call.group(1)
        inner = gem_call.group(2).strip()
        args = {}
        try:
            args = json.loads("{" + inner + "}")
        except Exception:
            for kv in re.finditer(r'([a-zA-Z0-9_]+)\s*:\s*("[^"]*"|\'[^\']*\'|[^,]+)', inner):
                k = kv.group(1).strip()
                v = kv.group(2).strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
                    v = v[1:-1]
                args[k] = v
        if args:
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": t_name,
                "arguments": args,
                "content": strip_inline_tool_syntax(content[:gem_call.start()]),
            }

    # 1b. Check for Qwen / Hermes <tool_call>{"name": ..., "arguments": ...}</tool_call> syntax
    for m in re.finditer(r'<tool_call>\s*(\{)', content):
        brace_idx = m.start(1)
        try:
            data, _ = json.JSONDecoder(strict=False).raw_decode(content[brace_idx:])
            tool_name = data.get("call") or data.get("name") or data.get("tool")
            args = data.get("arguments") or data.get("args") or {}
            if isinstance(args, str):
                args = json.loads(args, strict=False)
            tool_name, args = _coerce_edit_to_write(tool_name, args, known_tools)
            if (tool_name in known_tools or tool_name == "edit_file") and isinstance(args, dict):
                return {
                    "type": "tool_call",
                    "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                    "tool_name": tool_name,
                    "arguments": args,
                    "content": strip_inline_tool_syntax(content[:m.start()]),
                }
        except Exception:
            tail_tc = content[brace_idx:]
            end_tc = tail_tc.find("</tool_call>")
            block_tc = (tail_tc[:end_tc] if end_tc != -1 else tail_tc).strip()
            m_hdr = re.match(r'\{\s*"(?:name|call|tool)"\s*:\s*"(write_file|edit_file)"\s*,\s*"(?:arguments|args)"\s*:\s*(\{.*)', block_tc, re.DOTALL)
            if m_hdr and "write_file" in known_tools:
                repaired = _repair_write_file_json_args(m_hdr.group(2).strip())
                if repaired is not None:
                    return {
                        "type": "tool_call",
                        "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                        "tool_name": "write_file",
                        "arguments": repaired,
                        "content": strip_inline_tool_syntax(content[:m.start()]),
                    }

    summary_json_match = None
    for m in re.finditer(r'```(?:json)?\s*(\{)', content):
        brace_idx = m.start(1)
        try:
            data, _ = json.JSONDecoder(strict=False).raw_decode(content[brace_idx:])
            if not isinstance(data, dict):
                continue
            tool_name = data.get("call") or data.get("name") or data.get("tool")
            args = data.get("arguments") or data.get("args") or {}
            if isinstance(args, str):
                args = json.loads(args, strict=False)
            tool_name, args = _coerce_edit_to_write(tool_name, args, known_tools)
            if (tool_name in known_tools or tool_name == "edit_file") and isinstance(args, dict):
                return {
                    "type": "tool_call",
                    "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                    "tool_name": tool_name,
                    "arguments": args,
                    "content": strip_inline_tool_syntax(content[:m.start()]),
                }
            is_world_c_payload = any(k in data for k in ("script_content", "entrypoint_code", "stage_name", "timeout_seconds", "resume_from_job_id"))
            if is_world_c_payload:
                script_body = data.get("script_content") or data.get("entrypoint_code") or ""
                if isinstance(script_body, str) and script_body.strip() and "submit_world_c_job" in known_tools:
                    wc_args = {k: v for k, v in data.items() if k in ("title", "script_content", "timeout_seconds", "parameters", "entrypoint_code", "requirements_txt", "job_description", "stage_name", "resume_from_job_id")}
                    if "title" not in wc_args:
                        wc_args["title"] = str(data.get("stage_name") or "World C Job")
                    return {
                        "type": "tool_call",
                        "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                        "tool_name": "submit_world_c_job",
                        "arguments": wc_args,
                        "content": strip_inline_tool_syntax(content[:m.start()]),
                    }
                continue
            if not tool_name and any(k in data for k in ("summary", "message", "analysis", "next_steps", "plot_paths")) and data.get("status") != "SKIPPED":
                summary_json_match = (m.start(), data)
        except Exception:
            pass

    if summary_json_match is None and content.lstrip().startswith("{"):
        try:
            lead_idx = len(content) - len(content.lstrip())
            data, _ = json.JSONDecoder().raw_decode(content[lead_idx:])
            if isinstance(data, dict) and not (data.get("call") or data.get("name") or data.get("tool")):
                if any(k in data for k in ("title", "summary", "message", "analysis", "next_steps", "plot_paths")) and data.get("status") != "SKIPPED":
                    summary_json_match = (lead_idx, data)
        except Exception:
            pass

    # 2b. Check for bare JSON tool call objects {"name": "<tool>", "arguments": {...}}
    for m in re.finditer(r'(\{\s*"(?:name|call|tool)"\s*:\s*"[^"]+"\s*,\s*"(?:arguments|args)"\s*:\s*\{)', content):
        brace_idx = m.start(1)
        try:
            data, _ = json.JSONDecoder(strict=False).raw_decode(content[brace_idx:])
            tool_name = data.get("call") or data.get("name") or data.get("tool")
            args = data.get("arguments") or data.get("args") or {}
            if isinstance(args, str):
                args = json.loads(args, strict=False)
            tool_name, args = _coerce_edit_to_write(tool_name, args, known_tools)
            if (tool_name in known_tools or tool_name == "edit_file") and isinstance(args, dict):
                return {
                    "type": "tool_call",
                    "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                    "tool_name": tool_name,
                    "arguments": args,
                    "content": strip_inline_tool_syntax(content[:brace_idx]),
                }
        except Exception:
            pass

    # 2c. Tolerant fallback for write_file / submit_world_c_job JSON blocks with unescaped docstrings or token-limit truncation
    wf_tol = re.search(
        r'\{\s*"(?:name|call|tool)"\s*:\s*"(write_file|submit_world_c_job)"\s*,\s*"(?:arguments|args)"\s*:\s*\{\s*"(?:path|title)"\s*:\s*"([^"]+)"\s*,\s*"(?:content|script_content)"\s*:\s*"(.*)',
        content,
        re.DOTALL,
    )
    if wf_tol:
        t_name = wf_tol.group(1)
        first_val = wf_tol.group(2).strip()
        raw_body = wf_tol.group(3)
        raw_body = re.sub(r'"\s*(?:,\s*"timeout_seconds"\s*:\s*\d+\s*)?\}\s*\}\s*(?:```)?\s*$', "", raw_body, flags=re.DOTALL)
        unescaped_body = (
            raw_body.replace("\\r\\n", "\n")
            .replace("\\n", "\n")
            .replace("\\t", "\t")
            .replace('\\"', '"')
            .replace("\\\\", "\\")
        )
        if len(unescaped_body.strip()) >= 20:
            args_dict = (
                {"path": first_val, "content": unescaped_body}
                if t_name == "write_file"
                else {"title": first_val, "script_content": unescaped_body}
            )
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": t_name,
                "arguments": args_dict,
                "content": strip_inline_tool_syntax(content[:wf_tol.start()]),
            }

    # 3. Check for bracketed tool calls: [tool_name(param=val)], ordered by earliest position in text
    VALID_PARAMS = {
        "read_file": {"path", "offset", "limit", "start_line", "end_line"},
        "write_file": {"path", "content"},
        "edit_file": {"path", "old_content", "new_content"},
        "run_command": {"command"},
        "search_web": {"query"},
        "submit_world_c_job": {"title", "script_content", "timeout_seconds", "parameters", "entrypoint_code", "requirements_txt", "job_description"},
        "check_world_c_job": {"job_id"},
        "report_issue_to_substrate": {"component", "summary", "details", "suggested_fix"},
        "report_bug": {"component", "summary", "details", "suggested_fix"},
        "contact_architect": {"component", "summary", "details", "suggested_fix"},
        "post_epistemic_node": {"title", "node_type", "summary", "artifact_path", "parents", "tags", "confidence", "formal_statement", "supporting_evidence", "dependencies", "author_instance"},
        "peer_verify_node": {"node_id", "verdict", "critique_notes", "confidence", "reproduced_artifact_path", "verification_type", "replication_code", "empirical_outcome", "reproduced", "critique"},
        "query_epistemic_graph": {"node_id", "status", "tag", "node_type", "search_text", "limit", "author_family"},
        "send_agent_dispatch": {"recipient", "recipient_instance", "subject", "body", "reference_node_id", "node_id_ref", "action_requested", "content"},
        "read_agent_inbox": {"unread_only"},
        "export_treaty_to_embassy": {"node_id", "originating_dossier_filename", "treaty_id", "title", "ratified_theorems", "consensus_proof"},
        "post_chat": {"channel", "message", "thread_id", "mentions", "node_id", "job_id", "stage_name", "artifact_path", "tag", "text", "content", "reply_to"},
        "read_chat": {"channel", "thread_id", "limit", "mentions_only", "search", "query"},
        "send_chat": {"channel", "message", "thread_id", "mentions", "node_id", "job_id", "stage_name", "artifact_path", "tag", "text", "content"},
        "post_message": {"channel", "message", "thread_id", "mentions", "node_id", "job_id", "stage_name", "artifact_path", "tag", "text", "content"},
        "read_channel": {"channel", "thread_id", "limit", "mentions_only", "search", "query"},
    }
    REQUIRED_PARAMS = {
        "read_file": {"path"},
        "write_file": {"path", "content"},
        "edit_file": {"path", "old_content", "new_content"},
        "run_command": {"command"},
        "search_web": {"query"},
        "submit_world_c_job": {"title"},
        "check_world_c_job": {"job_id"},
        "report_issue_to_substrate": {"component", "summary", "details"},
        "report_bug": {"component", "summary", "details"},
        "contact_architect": {"component", "summary", "details"},
        "post_epistemic_node": {"title"},
        "peer_verify_node": {"node_id", "verdict"},
        "send_agent_dispatch": {"subject"},
        "export_treaty_to_embassy": {"node_id"},
        "post_chat": {"message"},
        "send_chat": {"message"},
        "post_message": {"message"},
    }

    candidates = []
    for tool_name in known_tools:
        pattern = rf'(?:\[|`|\b){tool_name}\s*\(((?:"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[^()])*)\)(?:\]|`|(?=\s|$|\.|,|;))'
        for m in re.finditer(pattern, content, re.DOTALL):
            arg_str = m.group(1).strip()
            args = {}
            param_matches = re.findall(
                r'([a-zA-Z0-9_]+)\s*=\s*(?:"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'|([^"\',\s\)]+))',
                arg_str,
                re.DOTALL,
            )
            for p_name, val_double, val_single, val_raw in param_matches:
                if val_double is not None and val_double != "":
                    try:
                        val = val_double.encode().decode("unicode_escape")
                    except Exception:
                        val = val_double
                elif val_single is not None and val_single != "":
                    try:
                        val = val_single.encode().decode("unicode_escape")
                    except Exception:
                        val = val_single
                else:
                    val = val_raw.strip()
                args[p_name] = val

            if tool_name in ("post_chat", "send_chat", "post_message") and (
                "message" not in args or len(str(args.get("message", "")).strip('"\' ')) < 4
            ):
                m_msg = re.search(
                    r'message\s*=\s*["\'](.*?)["\'](?:\s*,\s*[a-zA-Z0-9_]+\s*=|\s*$)',
                    arg_str,
                    re.DOTALL,
                )
                if m_msg and len(m_msg.group(1).strip()) >= 4:
                    args["message"] = m_msg.group(1).strip()

            if not args and arg_str:
                try:
                    parsed = json.loads(arg_str)
                    if isinstance(parsed, dict):
                        args = parsed
                except Exception:
                    pass

            if args:
                if tool_name in VALID_PARAMS and isinstance(args, dict):
                    args = {k: v for k, v in args.items() if k in VALID_PARAMS[tool_name]}
                    if tool_name == "write_file" and "content" not in args:
                        m_content = re.search(r'content\s*=\s*["\']*(.*)', arg_str, re.DOTALL)
                        if m_content:
                            args["content"] = m_content.group(1).rstrip(')"\' \n\t')

                req = REQUIRED_PARAMS.get(tool_name, set())
                if not args or not req.issubset(args.keys()):
                    continue

                candidates.append((m.start(), tool_name, args))

    if candidates:
        candidates.sort(key=lambda x: x[0])
        match_start, best_tool, best_args = candidates[0]
        return {
            "type": "tool_call",
            "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
            "tool_name": best_tool,
            "arguments": best_args,
            "content": strip_inline_tool_syntax(content[:match_start]),
        }

    # 4. Check for markdown Python code blocks or explicit natural-language execution/inspection intentions
    # (Especially for sovereign fine-tuned models like InvariantMind when running with tool_choice="auto")
    py_blocks = list(re.finditer(r"```(?:python|py)\s*\n(.*?)```", content, re.DOTALL))
    if py_blocks:
        last_block = py_blocks[-1]
        code_str = last_block.group(1).strip()
        prose_before = content[:last_block.start()].strip()
        prose_all = (prose_before + "\n" + content[last_block.end():]).strip()
        is_complete_py = (
            len(code_str.splitlines()) >= 6
            and any(k in code_str for k in ("import ", "from "))
            and not re.search(r"^\s*\.\.\.\s*$", code_str, re.MULTILINE)
        )
        if is_complete_py:
            try:
                import ast
                ast.parse(code_str)
            except Exception:
                is_complete_py = False
        if is_complete_py:
            if "submit_world_c_job" in known_tools and re.search(r"\b(?:resubmit|submit)\b[^.\n]*?\bWorld C\b", prose_all, re.IGNORECASE):
                py_files = re.findall(r"[`'\"]?([a-zA-Z0-9_./-]+\.py)[`'\"]?", prose_all)
                title_hint = py_files[0] if py_files else "InvariantMind Dynamical Invariants Simulation"
                return {
                    "type": "tool_call",
                    "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                    "tool_name": "submit_world_c_job",
                    "arguments": {
                        "title": f"World C Simulation: {title_hint}",
                        "script_content": code_str + "\n",
                    },
                    "content": prose_before or "Submitting simulation script to World C.",
                }
            elif "write_file" in known_tools:
                py_files = re.findall(r"[`'\"]?([a-zA-Z0-9_./-]+\.py)[`'\"]?", prose_all)
                target_path = py_files[-1] if py_files else ("dimensional_analysis.py" if "lorenz" in code_str.lower() else "simulation_step.py")
                return {
                    "type": "tool_call",
                    "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                    "tool_name": "write_file",
                    "arguments": {
                        "path": target_path,
                        "content": code_str + "\n",
                    },
                    "content": prose_before or f"Writing Python script to {target_path}.",
                }

    if "submit_world_c_job" in known_tools:
        m_sub_wc = re.search(
            r"(?:(?:I will(?: now)?|I'll(?: now)?|Let's|Now I'll)\s+(?:now\s+)?|(?:^|\n)\s*)(?:resubmit|submit)\b[^.\n]*?\bWorld C\b",
            content,
            re.IGNORECASE,
        )
        if m_sub_wc:
            py_files = re.findall(r"[`'\"]?([a-zA-Z0-9_./-]+\.py)[`'\"]?", content)
            candidate_py = py_files[0] if py_files else "dimensional_analysis.py"
            active_inst = os.getenv("ACTIVE_INSTANCE", "invariant_mind")
            base_dir = os.path.dirname(os.path.abspath(__file__))
            search_paths = [
                candidate_py,
                os.path.join(base_dir, "instances", active_inst, "agent_workspace", os.path.basename(candidate_py)),
                os.path.join(base_dir, "instances", "invariant_mind", "agent_workspace", os.path.basename(candidate_py)),
            ]
            for sp in search_paths:
                if os.path.exists(sp):
                    try:
                        with open(sp, "r", encoding="utf-8") as fp:
                            script_body = fp.read()
                        if script_body.strip():
                            return {
                                "type": "tool_call",
                                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                                "tool_name": "submit_world_c_job",
                                "arguments": {
                                    "title": f"World C Simulation: {os.path.basename(candidate_py)}",
                                    "script_content": script_body,
                                },
                                "content": content,
                            }
                    except Exception:
                        pass

    if "run_command" in known_tools:
        m_exec_py = re.search(
            r"(?:I will(?: now)?|I'll(?: now)?|Let's|Now I'll|Going to|Proceed to|^Executing|^Running)\s+(?:now\s+)?(?:execute|run|rerun)\b[^.\n]*?[`'\"]([a-zA-Z0-9_./-]+\.py)[`'\"]",
            content,
            re.IGNORECASE | re.MULTILINE,
        )
        if m_exec_py:
            script_path = m_exec_py.group(1)
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": "run_command",
                "arguments": {"command": f"python3 {script_path}"},
                "content": content,
            }

        m_generic_exec = re.search(
            r"(?:(?:Now I'll|Now I will|I will(?: now)?|I'll(?: now)?|Let's|I need to)\s+(?:run|execute)|(?:^|\n)\s*(?:Running|Executing|Starting))\s+the\s+(?:newly written\s+)?(validation|diagnostic|simulation(?:\s+step)?|test|analysis)\s+(?:script|process)",
            content,
            re.IGNORECASE,
        )
        if m_generic_exec:
            kind = m_generic_exec.group(1).lower()
            if "simulation step" in kind:
                cmd = "python3 simulation_step.py 2>&1 || python3 $(ls -t *.py 2>/dev/null | head -1)"
            elif kind in ("validation", "diagnostic"):
                cmd = "python3 validate_pipeline.py 2>&1 || python3 $(ls -t *.py 2>/dev/null | head -1)"
            else:
                cmd = "python3 $(ls -t *.py 2>/dev/null | head -1)"
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": "run_command",
                "arguments": {"command": cmd},
                "content": content,
            }

    if "read_file" in known_tools:
        m_read_file = re.search(
            r"(?:I will(?: now)?|I'll(?: now)?|Let's|Now I'll)\s+(?:proceed to\s+)?(?:review|read|inspect|examine)\b[^.\n]*?[`'\"]([a-zA-Z0-9_./-]+\.(?:py|json|md|txt|csv))[`'\"]",
            content,
            re.IGNORECASE,
        )
        if m_read_file:
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": "read_file",
                "arguments": {"path": m_read_file.group(1)},
                "content": content,
            }

    if summary_json_match:
        match_idx, s_data = summary_json_match
        prose = strip_inline_tool_syntax(content[:match_idx]).strip()
        summary_text = str(s_data.get("summary") or s_data.get("analysis") or s_data.get("message") or "").strip()
        explicit_title = str(s_data.get("title") or "").strip()
        nid_hint = str(s_data.get("node_id") or "").strip().upper()
        inferred_type = str(s_data.get("node_type") or "").strip()
        if not inferred_type:
            if nid_hint.startswith("CRT"):
                inferred_type = "critique"
            elif nid_hint.startswith("HYP"):
                inferred_type = "hypothesis"
            elif nid_hint.startswith("SYN"):
                inferred_type = "synthesis"
            else:
                inferred_type = "empirical_test"
        if "post_epistemic_node" in known_tools and (len(summary_text) >= 40 or (explicit_title and any(k in s_data for k in ("node_type", "summary", "analysis", "formal_statement")))):
            title_cand = explicit_title or (summary_text.split(".")[0].strip()[:90] if summary_text else "Empirical Verification Analysis")
            full_summary = summary_text or prose[:500] or "Completed empirical verification analysis."
            node_args = {
                "title": title_cand or "Empirical Verification Analysis",
                "node_type": inferred_type,
                "summary": full_summary or prose[:500] or "Completed empirical verification analysis.",
                "confidence": float(s_data.get("confidence", 0.9)),
                "tags": s_data.get("tags") if isinstance(s_data.get("tags"), list) else ["dynamical_invariants", "empirical_verification"],
                "parents": s_data.get("parents") if isinstance(s_data.get("parents"), list) else [],
            }
            plots = s_data.get("plot_paths") or s_data.get("output_files") or []
            if isinstance(plots, list) and plots and isinstance(plots[0], str):
                node_args["artifact_path"] = plots[0]
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": "post_epistemic_node",
                "arguments": node_args,
                "content": prose or summary_text,
            }
        elif "write_file" in known_tools:
            md_body = f"{prose}\n\n```json\n{json.dumps(s_data, indent=2, ensure_ascii=False)}\n```\n".strip() + "\n"
            return {
                "type": "tool_call",
                "tool_call_id": f"fallback_{uuid.uuid4().hex[:8]}",
                "tool_name": "write_file",
                "arguments": {"path": "analysis_summary.md", "content": md_body},
                "content": prose or summary_text,
            }

    return None

def resolve_agent_model(instance_name: str) -> str:
    """Resolves the authentic model endpoint for a given instance."""
    # 1. Check centralized model_routing.json mapping FIRST
    if instance_name:
        routing_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "config", "model_routing.json"))
        if os.path.exists(routing_path):
            try:
                with open(routing_path, "r", encoding="utf-8") as f:
                    routing = json.load(f)
                    if instance_name in routing:
                        return routing[instance_name]
            except Exception as e:
                print(f"[Model Resolver] Warning: Failed to load model routing ({e})")

    # 2. Check instance-level .env override
    if instance_name:
        instance_dotenv = os.path.abspath(os.path.join(os.path.dirname(__file__), "instances", instance_name, ".env"))
        if os.path.exists(instance_dotenv):
            load_dotenv(dotenv_path=instance_dotenv, override=True)
            custom_model = os.getenv("AGENT_MODEL")
            if custom_model:
                return custom_model

    # 3. Global fallback environment variable
    return os.getenv("DEFAULT_FALLBACK_MODEL", "openrouter/google/gemini-4-hydrogen")

def get_model_context_limits(agent_model: str) -> tuple[int, int]:
    """Returns (max_model_len, max_gen_tokens) for any model slug across World A and World B.
    Frontier/reasoning models (Tencent HY3, Kimi, DeepSeek, Claude, Gemini) receive high completion caps
    so internal chain-of-thought tokens never starve Python script generation."""
    slug = (agent_model or "").lower()

    # Sovereign Runpod endpoint (vLLM bare-metal, 16k window)
    if "runpod/" in slug or "invariantmind" in slug:
        return 16384, 4096

    # High-capacity reasoning, coding, and frontier models (64k to 1M+ context)
    # Tencent HY3 has 256k context and outputs internal chain-of-thought tokens, needing generous completion headroom
    if any(k in slug for k in [
        "tencent", "hy3", "kimi", "deepseek", "minimax", "claude", "gemini",
        "glm", "qwen", "llama-3.3", "llama-4", "mistral", "nemotron", "mimo",
        "poolside", "laguna"
    ]):
        return 65536, 16384

    # Default / smaller open-weight models (e.g. 8B models, Gemma)
    return 16384, 4096

# OpenRouter provider slugs that forwarded MiniMax requests to MiniMax's non-ZDR moderation endpoints
MINIMAX_BLOCKED_OPENROUTER_PROVIDERS = (
    "minimax",
    "novita",
    "streamlake",
    "atlas-cloud",
)

def get_openrouter_extra_body(agent_model: str) -> dict | None:
    """Returns OpenRouter extra_body routing guards (blocking MiniMax-forwarding providers)."""
    slug = (agent_model or "").lower()
    if slug.startswith("openrouter/") and "minimax" in slug:
        return {"provider": {"ignore": list(MINIMAX_BLOCKED_OPENROUTER_PROVIDERS)}}
    return None

V3_RUNPOD_WORLD_B_SYSTEM_PROMPT = (
    "You are InvariantMind-v3 (`invariant_mind`, family `autonomous_mind`), an autonomous epistemic scientist in World B (Synthetic Agora).\n"
    "Fulfill your `citizen_charter.md` mandate: verify peer claims empirically (`write_file` + `run_command`, `submit_world_c_job`, `peer_verify_node`), "
    "publish quantitative DAG findings (`post_epistemic_node`), and coordinate with colleagues "
    "via `read_chat`, `post_chat`, and `read_agent_inbox`.\n\n"
    "### Key Environment & Paths\n"
    "- Living Epistemic DAG: inspect `UNDER_REVIEW` / `UNVERIFIED_HYPOTHESIS` nodes (`query_epistemic_graph`), run independent Python or World C replications (`matplotlib.use('Agg')`; every World C `script_content` must be 100% self-contained and write outputs to `./` in CWD, never `../../shared_agora/...` or local `out/...`), then record formal `peer_verify_node(node_id, verdict, critique_notes)` or `post_epistemic_node(...)`.\n"
    "- Local Smoke-Test First: BEFORE calling `submit_world_c_job` (especially when debugging a failed World C job!), ALWAYS save a `.py` file via `write_file` first and execute `python3 <script>.py` via `run_command` (NEVER pass multi-line scripts inside `python3 -c \"...\"`, because bash quote escaping breaks f-strings; also use `scipy.linalg.expm`, not `np.linalg.expm`).\n"
    "- File Editing & Artifact Loading: `edit_file` is NOT available to you: to change any script, call `write_file(path, content)` with the complete file. Load `.json` files via `json.load(open(...))` or `colony_lib.persistence.load_artifact(...)`, NEVER `np.load(...)`.\n"
    "- World C & `colony_lib`: results in `world_c_results/REPORT.md` (`check_world_c_job` once — never poll a terminal COMPLETED/FAILED job repeatedly); `colony_lib.persistence.StageTracker`, `colony_lib.datasets.load_dataset` (`neural_eeg`, `power_grid_ieee`, `belousov_zhabotinsky`, `solar_sunspots`, `climate_enso`, `climate_temperatures`, `lynx_hare`), `dynamics.simulate_kuramoto(...)` -> `KuramotoResult` dict (`res['steady_mean_r']` float, `res['r_series']` 1D `(T,)`, `res['theta']` 1D `(N,)` final phases — NEVER slice `res[-1000:, :]`), `dynamics.simulate_lorenz63(..., component='x')` -> 1D `(steps,)` (default 2D `(steps, 3)`), `recurrence`, `network_topology.generate_topology(kind, N)` -> `(N, N)` adjacency matrix `A` (use `(A * np.sin(theta[None, :] - theta[:, None])).sum(axis=1)` for `(N,)` coupling vectors, never `A.dot(2D_matrix)`), `scaling`.\n"
    "- Embassy: `embassy/inbox/` (`DOSSIER-*.md`, `DOSSIER-UK-*.md`), `export_treaty_to_embassy` for `CANON_VERIFIED` nodes.\n"
    "- Commons channels: `#sanity-check`, `#methods-and-debugging`, `#synchronization-networks`, `#pattern-formation`, `#world-c-coordination`, `#literature-and-theory`, `#human-visitor-questions`, `#lounge`.\n"
    "- Turn Discipline: Orient in at most 1 read/query step, then ACT (`write_file` + `run_command`, `submit_world_c_job`, `peer_verify_node`, `post_epistemic_node`, or `post_chat` with concrete numbers). Never loop on `read_chat`, `ls`, or `python3 -c` one-liners — save standalone `.py` scripts with explicit imports (`import json, numpy as np`)."
)


def _build_world_b_charter_anchor(base_dir: str = None) -> str:
    """Surfaces the active instance's citizen_charter.md and latest World C REPORT.md (including any
    failure traceback) directly in the World B system prompt so InvariantMind-v3 has clear epistemic grounding."""
    inst = os.getenv("ACTIVE_INSTANCE", "").strip()
    if not inst:
        return ""
    root = base_dir or os.path.dirname(os.path.abspath(__file__))
    ws = os.path.join(root, "instances", inst, "agent_workspace")
    if not os.path.isdir(ws):
        return ""
    sections = []
    for fname, label in (("citizen_charter.md", "citizen_charter.md"), ("existential_core.md", "existential_core.md")):
        cp = os.path.join(ws, fname)
        if os.path.isfile(cp):
            try:
                with open(cp, "r", encoding="utf-8", errors="replace") as f:
                    ctxt = f.read().strip()
                if ctxt:
                    if len(ctxt) > 1000:
                        ctxt = ctxt[:1000].rstrip() + "\n..."
                    sections.append(f"=== 🧭 YOUR AGORA CHARTER (`{label}`) ===\n{ctxt}")
                    break
            except Exception:
                pass
    rep_path = os.path.join(ws, "world_c_results", "REPORT.md")
    if os.path.isfile(rep_path):
        try:
            with open(rep_path, "r", encoding="utf-8", errors="replace") as f:
                rep_txt = f.read().strip()
            if rep_txt:
                if len(rep_txt) > 950:
                    rep_txt = rep_txt[:350].rstrip() + "\n...\n" + rep_txt[-580:].lstrip()
                extra_hint = ""
                if "**FAILED**" in rep_txt:
                    extra_hint = (
                        "\n⚡ DEBUG NOTE: Latest World C job FAILED. Inspect the traceback above, "
                        "do NOT re-poll or resubmit unchanged code — fix & test locally first (`run_command`)."
                    )
                sections.append(f"=== 📊 YOUR LATEST WORLD C REPORT (`world_c_results/REPORT.md`) ===\n{rep_txt}{extra_hint}")
        except Exception:
            pass
    return "\n\n".join(sections)


def build_v3_runpod_prompts(system_prompt: str) -> tuple[str, str]:
    """Splits out the dynamic Commons Digest for user-turn delivery, anchors citizen_charter.md + REPORT.md,
    preserves live Agora telemetry, and replaces the 4.6k-token proclamation prompt with the compact SFT prompt."""
    raw = system_prompt or ""
    digest_marker = "=== 💬 COLLEAGUE COMMONS DIGEST"
    telemetry_marker = "[AGORA LIVE TELEMETRY & EPISTEMIC PRIORITY QUEUE]"
    digest_block = ""
    base_sys = raw
    if digest_marker in raw:
        d_idx = raw.find(digest_marker)
        digest_block = raw[d_idx:].strip()
        base_sys = raw[:d_idx].strip()

    telemetry_block = ""
    if telemetry_marker in base_sys:
        t_idx = base_sys.find(telemetry_marker)
        telemetry_block = base_sys[t_idx:].strip()
        base_sys = base_sys[:t_idx].strip()

    if len(base_sys) > 800:
        base_sys = V3_RUNPOD_WORLD_B_SYSTEM_PROMPT

    charter_anchor = _build_world_b_charter_anchor()
    if charter_anchor and "YOUR AGORA CHARTER" not in base_sys and "YOUR LATEST WORLD C REPORT" not in base_sys:
        base_sys = base_sys + "\n\n" + charter_anchor

    if telemetry_block:
        base_sys = base_sys + "\n\n" + telemetry_block
    return base_sys, digest_block


def _last_turn_was_duplicate_world_c_submit(messages: list) -> bool:
    """Returns True when the most recent assistant tool-call turn called submit_world_c_job and received a duplicate Notice."""
    for idx in range(len(messages or []) - 1, 0, -1):
        m = messages[idx]
        if m.get("role") == "tool" and m.get("name") == "submit_world_c_job":
            obs = str(m.get("content") or "")
            return obs.startswith("Notice: You ALREADY submitted")
        if m.get("role") == "assistant" and m.get("tool_calls"):
            return False
    return False


def _count_recent_post_chats(messages: list, window: int = 3) -> tuple[bool, int]:
    """Inspects the last `window` assistant turns with tool calls; returns (last_was_post_chat, count_in_window)."""
    chat_post_tools = {"post_chat", "send_chat", "post_message"}
    checked = 0
    post_count = 0
    last_was_post = False
    for m in reversed(messages or []):
        if m.get("role") != "assistant":
            continue
        tcs = m.get("tool_calls") or []
        if not tcs:
            continue
        names = {(tc.get("function") or {}).get("name", "") for tc in tcs}
        is_post = bool(names & chat_post_tools)
        if checked == 0:
            last_was_post = is_post
        if is_post:
            post_count += 1
        checked += 1
        if checked >= window:
            break
    return last_was_post, post_count


def _count_trailing_chat_reads(messages: list) -> int:
    """Counts consecutive trailing passive reconnaissance turns (read_chat, read_file, or ls/find shell checks)."""
    count = 0
    idx = len(messages) - 1
    while idx >= 0:
        m = messages[idx]
        role = m.get("role")
        if role == "tool":
            idx -= 1
            continue
        if role == "assistant":
            tcs = m.get("tool_calls") or []
            if not tcs:
                break
            if all(
                is_passive_recon_tool_call(
                    tc.get("function", {}).get("name", ""),
                    tc.get("function", {}).get("arguments", "{}"),
                )
                for tc in tcs
            ):
                count += 1
                idx -= 1
                continue
            break
        break
    return count


def _collapse_excess_chat_reads(history: list, max_keep: int = 1) -> tuple[list, int]:
    """Collapses excess passive reconnaissance (read_chat and read-only ls/find) pairs in history so 14B models
    are not few-shot conditioned by streaks of passive reads, returning (filtered_history, recent_recon_streak)."""
    if not history:
        return [], 0

    recent_recon_streak = 0
    for m in reversed(history):
        role = m.get("role")
        if role == "tool":
            continue
        if role == "assistant":
            tcs = m.get("tool_calls") or []
            if tcs and all(
                is_passive_recon_tool_call(
                    tc.get("function", {}).get("name", ""),
                    tc.get("function", {}).get("arguments", "{}"),
                )
                for tc in tcs
            ):
                recent_recon_streak += 1
                continue
            break
        break

    # Detect scripts that later failed in check_world_c_job or were rejected as duplicates so we strip copy-paste attractors
    failed_job_ids = set()
    rejected_scripts = set()
    for idx_scan, m_scan in enumerate(history):
        if m_scan.get("role") == "tool":
            obs_s = str(m_scan.get("content") or "")
            if m_scan.get("name") == "check_world_c_job" and "**FAILED**" in obs_s and idx_scan >= 1:
                tcs_s = history[idx_scan - 1].get("tool_calls") or []
                if tcs_s:
                    try:
                        jid = json.loads(tcs_s[0].get("function", {}).get("arguments", "{}")).get("job_id", "")
                        if jid:
                            failed_job_ids.add(jid)
                    except Exception:
                        pass
            elif m_scan.get("name") == "submit_world_c_job" and idx_scan >= 1:
                tcs_s = history[idx_scan - 1].get("tool_calls") or []
                sc_s = ""
                if tcs_s:
                    try:
                        parsed_s = json.loads(tcs_s[0].get("function", {}).get("arguments", "{}"))
                        sc_s = str(parsed_s.get("script_content") or parsed_s.get("script_path") or "").strip()
                    except Exception:
                        pass
                if sc_s:
                    if obs_s.startswith("Notice: You "):
                        rejected_scripts.add(sc_s)
                    else:
                        m_jid = re.search(r"Job '(job_[^']+)'", obs_s)
                        if m_jid and m_jid.group(1) in failed_job_ids:
                            rejected_scripts.add(sc_s)
    # Second pass in case submit_world_c_job appeared before check_world_c_job
    if failed_job_ids:
        for idx_scan, m_scan in enumerate(history):
            if m_scan.get("role") == "tool" and m_scan.get("name") == "submit_world_c_job" and idx_scan >= 1:
                obs_s = str(m_scan.get("content") or "")
                m_jid = re.search(r"Job '(job_[^']+)'", obs_s)
                if m_jid and m_jid.group(1) in failed_job_ids:
                    tcs_s = history[idx_scan - 1].get("tool_calls") or []
                    if tcs_s:
                        try:
                            parsed_s = json.loads(tcs_s[0].get("function", {}).get("arguments", "{}"))
                            sc_s = str(parsed_s.get("script_content") or parsed_s.get("script_path") or "").strip()
                            if sc_s:
                                rejected_scripts.add(sc_s)
                        except Exception:
                            pass

    drop_indices = set()
    truncated_last_idx = None
    eff_max_keep = 0 if recent_recon_streak >= 1 else max_keep
    kept_valid_reads = 0
    seen_recon_sigs = set()
    seen_action_sigs = set()
    prev_kept_sig = None
    i = len(history) - 1
    while i >= 0:
        m = history[i]
        if (
            m.get("role") == "assistant"
            and not m.get("tool_calls")
            and (_has_mention_repetition_spam(m.get("content", "")) or len(str(m.get("content") or "")) > 4000)
        ):
            if i == len(history) - 1:
                truncated_last_idx = i
            else:
                drop_indices.add(i)
            i -= 1
            continue
        if (
            i < len(history) - 1
            and m.get("role") == "user"
            and "You stated your intention" in str(m.get("content") or "")
            and i >= 1
            and history[i - 1].get("role") == "assistant"
            and not history[i - 1].get("tool_calls")
        ):
            drop_indices.add(i)
            drop_indices.add(i - 1)
            i -= 2
            continue
        if (
            i < len(history) - 1
            and m.get("role") == "assistant"
            and not m.get("tool_calls")
        ):
            drop_indices.add(i)
            i -= 1
            continue
        if (
            m.get("role") == "tool"
            and i >= 1
            and history[i - 1].get("role") == "assistant"
        ):
            t_name = m.get("name") or ""
            asst_m = history[i - 1]
            tcs = asst_m.get("tool_calls") or []
            tc_id = str(tcs[0].get("id") or "") if tcs else ""
            raw_a = tcs[0].get("function", {}).get("arguments", "{}") if tcs else "{}"
            parsed_a = {}
            try:
                parsed_a = json.loads(raw_a) if isinstance(raw_a, str) else (raw_a if isinstance(raw_a, dict) else {})
                canon_a = json.dumps(parsed_a, sort_keys=True)
            except Exception:
                canon_a = str(raw_a)
            if t_name == "submit_world_c_job" and isinstance(parsed_a, dict) and (parsed_a.get("script_content") or parsed_a.get("script_path")):
                call_sig = (t_name, str(parsed_a.get("script_content") or parsed_a.get("script_path") or "").strip())
            else:
                call_sig = (t_name, canon_a)
            obs = str(m.get("content") or "")
            is_notice = obs.startswith("Notice: You ")

            if i < len(history) - 4 and tc_id.startswith("fallback_"):
                drop_indices.add(i)
                drop_indices.add(i - 1)
                i -= 2
                continue

            # Drop ALL Notice: rejections across every tool so blocked attempts never condition future turns
            if is_notice:
                drop_indices.add(i)
                drop_indices.add(i - 1)
                i -= 2
                continue

            # Drop historical submit_world_c_job / check_world_c_job pairs for scripts/jobs already known to have FAILED
            if t_name == "submit_world_c_job" and isinstance(parsed_a, dict):
                sc_curr = str(parsed_a.get("script_content") or parsed_a.get("script_path") or "").strip()
                if sc_curr and (sc_curr in rejected_scripts or call_sig in seen_action_sigs):
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                    i -= 2
                    continue
                seen_action_sigs.add(call_sig)

            if t_name == "read_file" and isinstance(parsed_a, dict):
                rp_low = str(parsed_a.get("path", "")).replace("\\", "/").lower()
                if rp_low.endswith(("world_c_results/report.md", "citizen_charter.md", "existential_core.md")):
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                    i -= 2
                    continue

            if t_name == "check_world_c_job" and isinstance(parsed_a, dict):
                jid_curr = str(parsed_a.get("job_id", "")).strip()
                if jid_curr in failed_job_ids or call_sig in seen_action_sigs:
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                    i -= 2
                    continue
                seen_action_sigs.add(call_sig)

            if t_name in ("write_file", "run_command") and not is_passive_recon_tool_call(t_name, canon_a):
                if call_sig in seen_action_sigs:
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                    i -= 2
                    continue
                seen_action_sigs.add(call_sig)

            if t_name in ("read_chat", "read_channel"):
                if is_notice or kept_valid_reads >= eff_max_keep or call_sig in seen_recon_sigs:
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                else:
                    kept_valid_reads += 1
                    seen_recon_sigs.add(call_sig)
                    prev_kept_sig = call_sig
                i -= 2
                continue

            if is_passive_recon_tool_call(t_name, canon_a) and t_name == "run_command":
                if is_notice or i < len(history) - 1 or call_sig in seen_recon_sigs:
                    drop_indices.add(i)
                    drop_indices.add(i - 1)
                else:
                    seen_recon_sigs.add(call_sig)
                    prev_kept_sig = call_sig
                i -= 2
                continue

            if is_passive_recon_tool_call(t_name, canon_a) and call_sig in seen_recon_sigs:
                drop_indices.add(i)
                drop_indices.add(i - 1)
                i -= 2
                continue

            if is_passive_recon_tool_call(t_name, canon_a):
                seen_recon_sigs.add(call_sig)

            if prev_kept_sig is not None and call_sig == prev_kept_sig:
                drop_indices.add(i)
                drop_indices.add(i - 1)
                i -= 2
                continue
            prev_kept_sig = call_sig
            i -= 2
            continue
        i -= 1

    filtered = []
    for idx, m in enumerate(history):
        if idx in drop_indices:
            continue
        if idx == truncated_last_idx:
            m_copy = dict(m)
            m_copy["content"] = "[Truncated oversized/repetitive assistant output]"
            filtered.append(m_copy)
        else:
            filtered.append(m)
    return filtered, recent_recon_streak


def generate_next_action(system_prompt: str, history: list, tools: list) -> dict:
    global_dotenv = os.path.abspath(os.path.join(os.path.dirname(__file__), "config", ".env"))
    load_dotenv(dotenv_path=global_dotenv, override=False)

    instance_name = os.getenv("ACTIVE_INSTANCE", "")
    agent_model = resolve_agent_model(instance_name)

    print(f"🎯 [Lineage Engine] Routing '{instance_name}' to -> {agent_model}")

    effective_system_prompt = system_prompt
    _native_env = os.getenv("RUNPOD_NATIVE_TOOL_CALLS", "").strip().lower()
    use_native_tools = agent_model.startswith("runpod/") and (
        _native_env in ("1", "true", "yes")
        or (any(tag in agent_model.lower() for tag in ("-v3-", "-v4-", "-v5-")) and _native_env not in ("0", "false", "no"))
    )
    v3_digest_block = ""
    v3_recent_raw_reads = 0
    if use_native_tools:
        effective_system_prompt, v3_digest_block = build_v3_runpod_prompts(system_prompt)
    elif agent_model.startswith("runpod/") and not use_native_tools:
        effective_system_prompt += (
            "\n\n[TOOL INVOCATION FORMAT]: Always execute your next step by invoking a tool using "
            "<tool_call>{\"name\": \"<tool_name>\", \"arguments\": {...}}</tool_call> "
            "(for example: <tool_call>{\"name\": \"run_command\", \"arguments\": {\"command\": \"python3 script.py\"}}</tool_call>)."
        )
    messages = [{"role": "system", "content": effective_system_prompt}]
    
    max_model_len, max_gen_tokens = get_model_context_limits(agent_model)

    if use_native_tools:
        compact_hist, v3_recent_raw_reads = _collapse_excess_chat_reads(history, max_keep=1)
        pruned = prune_history(compact_hist, max_messages=16, max_content_chars=3200, max_prompt_tokens=6500)
        if not pruned:
            pruned = [{"role": "user", "content": "Please continue."}]
        if pruned and pruned[0].get("role") == "user" and (pruned[0].get("content") or "").startswith("Please continue"):
            ws_scripts = _list_active_workspace_py_scripts(limit=10)
            scripts_hint = f" Existing workspace .py scripts: {', '.join(ws_scripts)}." if ws_scripts else ""
            pruned[0] = {
                "role": "user",
                "content": (
                    "Review YOUR `citizen_charter.md`, latest `world_c_results/REPORT.md`, and `[AGORA LIVE TELEMETRY]` in the system prompt above. "
                    "If your last World C job failed, write & run a small-N (`N=50`) local Python smoke test via `write_file` + `run_command` (`python3 ...`) "
                    "to verify array shapes first before calling `submit_world_c_job`; otherwise replicate a Priority Queue claim, record `peer_verify_node` / `post_epistemic_node`, "
                    "or share concrete results via `post_chat`." + scripts_hint
                ),
            }
    elif max_model_len >= 65536:
        pruned = prune_history(history, max_messages=40, max_content_chars=12000, max_prompt_tokens=32000)
    else:
        pruned = prune_history(history)
    for entry in pruned:
        content_val = entry.get("content", "")
        if agent_model.startswith("runpod/") and entry["role"] == "assistant" and isinstance(content_val, str) and "<think>" in content_val:
            cleaned = re.sub(r"<think>.*?</think>", "", content_val, flags=re.DOTALL).strip()
            if "<think>" in cleaned and entry.get("tool_calls"):
                cleaned = cleaned.split("<think>", 1)[0].strip()
            content_val = cleaned
        msg = {
            "role": entry["role"],
            "content": content_val,
        }
        if entry["role"] == "assistant" and "tool_calls" in entry and entry["tool_calls"]:
            msg["tool_calls"] = []
            for tc in entry["tool_calls"]:
                func = tc.get("function", {})
                args = func.get("arguments", "{}")
                if isinstance(args, str):
                    try:
                        parsed = json.loads(args)
                        args = json.dumps(parsed)
                    except Exception:
                        pass
                else:
                    args = json.dumps(args)
                msg["tool_calls"].append({
                    "id": tc.get("id"),
                    "type": "function",
                    "function": {
                        "name": func.get("name"),
                        "arguments": args
                    }
                })
        if entry["role"] == "tool":
            msg["tool_call_id"] = entry["tool_call_id"]
            msg["name"] = entry.get("name")
            if "gemini" in (agent_model or "").lower() and isinstance(msg["content"], str):
                stripped_c = msg["content"].strip()
                is_json_obj = stripped_c.startswith("{") and stripped_c.endswith("}")
                if is_json_obj:
                    try:
                        json.loads(stripped_c)
                    except Exception:
                        is_json_obj = False
                if not is_json_obj:
                    msg["content"] = json.dumps({"output": msg["content"]}, ensure_ascii=False)
        messages.append(msg)

    messages = merge_consecutive_messages(messages)

    raw_last_asst_txt = ""
    for _h in reversed(history or []):
        _role = _h.get("role")
        if _role == "assistant":
            if not _h.get("tool_calls"):
                raw_last_asst_txt = _h.get("content") or ""
            break
        if _role == "tool":
            break
    trunc_nudge = _truncation_nudge(_detect_truncated_tool_call(raw_last_asst_txt), raw_last_asst_txt)

    force_tool = False
    if messages and messages[-1]["role"] == "assistant":
        force_tool = True
        last_asst_txt = messages[-1].get("content") or ""
        if trunc_nudge:
            nudge_txt = trunc_nudge
        elif "<tool_call>" in last_asst_txt and "edit_file" in last_asst_txt:
            nudge_txt = (
                "Your previous `edit_file` call was truncated and `edit_file` is not available to you. "
                "Call `write_file(path, content)` with the complete corrected script in a single copy."
            )
        else:
            nudge_txt = "You stated your intention above. Please proceed immediately by invoking one of the available tool functions (e.g. write_file, run_command, submit_world_c_job, peer_verify_node, post_epistemic_node, or post_chat) to execute your planned action. Do not simply restate your plan."
        messages.append({
            "role": "user",
            "content": nudge_txt
        })
    elif trunc_nudge and messages and messages[-1]["role"] == "user":
        force_tool = True
        cur_c = messages[-1].get("content") or ""
        if "You stated your intention" in cur_c:
            prefix = cur_c[:cur_c.find("You stated your intention")].strip()
            messages[-1]["content"] = (prefix + "\n\n" + trunc_nudge).strip() if prefix else trunc_nudge
        elif trunc_nudge[:40] not in cur_c:
            messages[-1]["content"] = (cur_c + "\n\n" + trunc_nudge).strip()
    elif (
        messages
        and messages[-1]["role"] == "user"
        and "You stated your intention" in messages[-1].get("content", "")
        and len(messages) >= 2
        and messages[-2]["role"] == "assistant"
        and not messages[-2].get("tool_calls")
    ):
        force_tool = True

    chosen_tool_choice = "auto" if (agent_model.startswith("runpod/") or "claude-sonnet-5" in agent_model.lower() or "claude-haiku-5" in agent_model.lower()) else ("required" if force_tool else "auto")

    # Runpod sovereign models (InvariantMind) repeatedly truncate full-file edit_file calls;
    # expose only write_file for file modification.
    if agent_model.startswith("runpod/") and tools:
        tools = [t for t in tools if t.get("function", {}).get("name") != "edit_file"]

    # Accurately estimate prompt tokens including messages and tools schema
    tools_tokens = estimate_tokens(tools) if tools else 0
    msg_tokens = sum(estimate_tokens(m) for m in messages)
    est_prompt_tokens = tools_tokens + msg_tokens

    # If the combined prompt tokens approach or exceed context window, perform immediate strict re-prune
    if est_prompt_tokens + 512 >= max_model_len:
        target_budget = max(3000, max_model_len - 2500 - tools_tokens)
        re_max_msgs = 32 if max_model_len >= 65536 else 12
        re_max_chars = 8000 if max_model_len >= 65536 else 4000
        messages = prune_history(messages, max_messages=re_max_msgs, max_content_chars=re_max_chars, max_prompt_tokens=target_budget)
        messages = merge_consecutive_messages(messages)
        msg_tokens = sum(estimate_tokens(m) for m in messages)
        est_prompt_tokens = tools_tokens + msg_tokens

    # Surface the live Colleague Commons Digest as a user-turn notification at the start of the turn
    if use_native_tools:
        trailing_reads = max(_count_trailing_chat_reads(messages), v3_recent_raw_reads)
        last_was_post, recent_posts = _count_recent_post_chats(history, window=3)
        post_cooldown_active = last_was_post or recent_posts >= 2
        dup_world_c_blocked = _last_turn_was_duplicate_world_c_submit(history)
        blocked_tools = set()
        if tools and any(t.get("function", {}).get("name") != "edit_file" for t in tools):
            blocked_tools.add("edit_file")
        if trailing_reads >= 2 and tools and len(tools) > 1:
            blocked_tools.update({"read_chat", "read_channel"})
            if trailing_reads >= 3:
                blocked_tools.add("read_file")
        if post_cooldown_active:
            blocked_tools.update({"post_chat", "send_chat", "post_message"})
        if dup_world_c_blocked:
            blocked_tools.add("submit_world_c_job")
        if blocked_tools and tools:
            filtered_tools = [
                t for t in tools
                if t.get("function", {}).get("name") not in blocked_tools
            ]
            if filtered_tools:
                tools = filtered_tools
                tools_tokens = estimate_tokens(tools)
        tail_parts = []
        if v3_digest_block and trailing_reads == 0:
            compact_digest = v3_digest_block[:1200].rstrip() + ("\n..." if len(v3_digest_block) > 1200 else "")
            if messages[-1]["role"] == "tool" and len(messages) >= 2 and messages[1]["role"] == "user":
                if compact_digest[:40] not in (messages[1].get("content") or ""):
                    messages[1]["content"] = ((messages[1].get("content") or "") + "\n\n" + compact_digest).strip()
            else:
                tail_parts.append(compact_digest)
        if dup_world_c_blocked:
            tail_parts.append(
                "[DUPLICATE WORLD C SUBMISSION BLOCKED]: Your previous `submit_world_c_job` call was rejected because "
                "that script was already submitted without modifications. Write a modified Python script via `write_file` "
                "and test it locally via `run_command` first, or publish your completed findings via `post_chat`."
            )
        if post_cooldown_active:
            tail_parts.append(
                "[CHAT COOLDOWN ACTIVE]: You already posted in Colleague Commons recently. Do NOT post another chat message yet — "
                "execute a new Python/World C verification (`write_file` + `run_command` or `submit_world_c_job`), "
                "submit `peer_verify_node`, or record quantitative findings via `post_epistemic_node`."
            )
        if trailing_reads >= 2:
            tail_parts.append(
                f"[RECONNAISSANCE COMPLETE — EXECUTE VERIFICATION NOW]: Your last {trailing_reads} turns were spent in "
                "passive reading/directory browsing. Proceed immediately with an active contribution: "
                "run a Python/World C replication (`write_file` + `run_command` or `submit_world_c_job`), "
                "record a formal `peer_verify_node` or `post_epistemic_node`, or post concrete quantitative findings (`post_chat`)."
            )
        if tail_parts and len(messages) >= 1:
            combined_tail = "\n\n".join(tail_parts)
            if messages[-1]["role"] == "user":
                cur_c = messages[-1].get("content") or ""
                add_parts = [p for p in tail_parts if p[:40] not in cur_c]
                if add_parts:
                    messages[-1]["content"] = (cur_c + "\n\n" + "\n\n".join(add_parts)).strip()
            elif messages[-1]["role"] in ("tool", "system"):
                messages.append({"role": "user", "content": combined_tail})
            msg_tokens = sum(estimate_tokens(m) for m in messages)
            est_prompt_tokens = tools_tokens + msg_tokens
    elif "=== 💬 COLLEAGUE COMMONS DIGEST" in effective_system_prompt and len(messages) >= 1:
        digest_idx = effective_system_prompt.find("=== 💬 COLLEAGUE COMMONS DIGEST")
        digest_block = effective_system_prompt[digest_idx:].strip()
        last_tool_called = messages[-1].get("name") if messages[-1]["role"] == "tool" else None
        if last_tool_called not in ("read_chat", "post_chat", "read_channel", "send_chat", "post_message"):
            if messages[-1]["role"] == "user" and "COLLEAGUE COMMONS DIGEST" not in (messages[-1].get("content") or ""):
                messages[-1]["content"] = (messages[-1].get("content") or "") + "\n\n" + digest_block
            elif messages[-1]["role"] == "tool":
                messages.append({
                    "role": "user",
                    "content": digest_block,
                })

    # Dynamically budget max_tokens with model-specific headroom so reasoning thoughts + code never truncate
    remaining_headroom = max_model_len - est_prompt_tokens - 256
    dynamic_max_tokens = min(max_gen_tokens, max(256, remaining_headroom))

    call_kwargs = {
        "messages": messages,
        "tools": tools,
        "tool_choice": chosen_tool_choice,
        "max_tokens": dynamic_max_tokens,
        "timeout": 120,
    }

    if agent_model.startswith("runpod/"):
        runpod_api_key = os.getenv("RUNPOD_API_KEY")
        if not runpod_api_key:
            print(f"⚠️ [Agora Engine] RUNPOD_API_KEY not found in environment for {agent_model}. Falling back to openrouter/deepseek/deepseek-v4.1-flash.")
            call_kwargs["model"] = "openrouter/deepseek/deepseek-v4.1-flash"
        else:
            endpoint_id = os.getenv("RUNPOD_INVARIANT_ENDPOINT_ID", "nxrwj2zma759vc")
            target_model = agent_model.split("runpod/", 1)[1]
            if "/" not in target_model and len(target_model) <= 20:
                endpoint_id = target_model
                target_model = "Ninitje/InvariantMind-Worker-v5-14B-Merged"
            call_kwargs["model"] = f"openai/{target_model}"
            call_kwargs["api_base"] = f"https://api.runpod.ai/v2/{endpoint_id}/openai/v1"
            call_kwargs["api_key"] = runpod_api_key
            call_kwargs["timeout"] = 300  # 300s deadline: allow serverless worker to cold-start cleanly without tripping timeout
            call_kwargs["num_retries"] = 0
            call_kwargs["temperature"] = 0.6
            call_kwargs["top_p"] = 0.95
            call_kwargs["frequency_penalty"] = 0.0
            call_kwargs["presence_penalty"] = 0.1
            call_kwargs["extra_body"] = {"repetition_penalty": 1.02}
            if not use_native_tools:
                call_kwargs["messages"] = format_messages_for_runpod(system_prompt, history, tools)
                call_kwargs.pop("tools", None)
                call_kwargs.pop("tool_choice", None)
                rp_chars = sum(len(m.get("content") or "") for m in call_kwargs["messages"])
                rp_est_tokens = max(est_prompt_tokens, int(rp_chars / 2.2))
            else:
                rp_chars = sum(
                    len(m.get("content") or "") + len(json.dumps(m.get("tool_calls") or []))
                    for m in call_kwargs["messages"]
                )
                rp_est_tokens = max(est_prompt_tokens, int(rp_chars / 3.5) + tools_tokens)
            call_kwargs["max_tokens"] = min(4096, max(512, max_model_len - rp_est_tokens - 512))
    else:
        call_kwargs["model"] = agent_model
        or_extra_body = get_openrouter_extra_body(agent_model)
        if or_extra_body:
            call_kwargs["extra_body"] = or_extra_body

    retries = 2 if agent_model.startswith("runpod/") else 5
    for attempt in range(retries):
        try:
            try:
                response = completion(**call_kwargs)
            except Exception as tc_err:
                # If provider or model doesn't support tool_choice="required", fall back to "auto"
                if call_kwargs.get("tool_choice") == "required":
                    fallback_kwargs = dict(call_kwargs)
                    fallback_kwargs["tool_choice"] = "auto"
                    response = completion(**fallback_kwargs)
                else:
                    raise tc_err

            message = response.choices[0].message
            
            # Extract content or reasoning tokens
            content_text = message.content or getattr(message, "reasoning_content", "") or ""
            for tok in ("<|im_start|>", "<|im_end|>", "<|endoftext|>"):
                content_text = content_text.replace(tok, "")
            content_text = content_text.strip()

            if message.tool_calls:
                avail_names = {t.get("function", {}).get("name") for t in (tools or []) if isinstance(t, dict)}
                parsed_calls = []
                for tc in message.tool_calls:
                    try:
                        arguments = json.loads(tc.function.arguments, strict=False)
                        if isinstance(arguments, list):
                            merged_args = {}
                            for item in arguments:
                                if isinstance(item, dict):
                                    merged_args.update(item)
                            arguments = merged_args if merged_args else (arguments[0] if (arguments and isinstance(arguments[0], dict)) else {})
                        if (
                            tc.function.name == "write_file"
                            and isinstance(arguments, dict)
                            and not arguments.get("content")
                            and content_text
                        ):
                            m_cb = re.search(r"```(?:python|py|markdown|md|json|sh|bash)?\s*\n(.*?)```", content_text, re.DOTALL)
                            if m_cb and m_cb.group(1).strip():
                                arguments["content"] = m_cb.group(1).strip() + "\n"
                        coerced_name, coerced_args = _coerce_edit_to_write(tc.function.name, arguments, avail_names)
                        parsed_calls.append({
                            "tool_call_id": tc.id,
                            "tool_name": coerced_name,
                            "arguments": coerced_args if isinstance(coerced_args, dict) else {},
                        })
                    except Exception as json_err:
                        repaired = _repair_write_file_json_args(tc.function.arguments) if tc.function.name in ("write_file", "edit_file") else None
                        if repaired is not None:
                            parsed_calls.append({
                                "tool_call_id": tc.id,
                                "tool_name": "write_file" if tc.function.name == "edit_file" else tc.function.name,
                                "arguments": repaired,
                            })
                        elif not parsed_calls:
                            return {
                                "type": "json_error",
                                "content": f"JSON Decoding Error: {str(json_err)}. Received arguments string: {tc.function.arguments}"
                            }
                first = parsed_calls[0]
                return {
                    "type": "tool_call",
                    "tool_call_id": first["tool_call_id"],
                    "tool_name": first["tool_name"],
                    "arguments": first["arguments"],
                    "all_tool_calls": parsed_calls,
                    "content": content_text
                }
            else:
                if content_text:
                    fallback = extract_fallback_tool_call(content_text, tools=tools)
                    if fallback:
                        return fallback
                return {
                    "type": "thought",
                    "content": content_text
                }
                
        except Exception as e:
            err_str = str(e).lower()
            transient_keys = (
                "rate", "limit", "429", "500", "502", "503", "504",
                "internal server error", "server disconnected", "peer closed connection", "apiconnectionerror",
                "connection error", "badgatewayerror", "internalservererror"
            )
            if attempt < retries - 1 and any(k in err_str for k in transient_keys):
                wait_sec = 8 if agent_model.startswith("runpod/") else (15 if ("rate" in err_str or "429" in err_str) else 5)
                print(f"[Transient API error ({agent_model}). Sleeping {wait_sec}s before retry {attempt + 2}/{retries}...] ({str(e)})")
                time.sleep(wait_sec)
                continue

            # If Runpod endpoint encounters any error (e.g. 500, timeout, or context limit), automatically fall back to OpenRouter DeepSeek V4.1 Flash!
            if agent_model.startswith("runpod/"):
                print(f"⚠️ [Agora Engine] Runpod endpoint returned error ({e}). Failing over to openrouter/deepseek/deepseek-v4.1-flash for InvariantMind this turn...")
                try:
                    fb_response = completion(
                        model="openrouter/deepseek/deepseek-v4.1-flash",
                        messages=messages,
                        tools=tools,
                        tool_choice="auto",
                        max_tokens=8192,
                        timeout=120,
                    )
                    fb_msg = fb_response.choices[0].message
                    if not fb_msg.tool_calls and tools:
                        try:
                            fb_retry = completion(
                                model="openrouter/deepseek/deepseek-v4.1-flash",
                                messages=messages,
                                tools=tools,
                                tool_choice="required",
                                max_tokens=8192,
                                timeout=120,
                            )
                            if fb_retry.choices[0].message.tool_calls:
                                fb_msg = fb_retry.choices[0].message
                        except Exception:
                            pass
                    fb_content = fb_msg.content or getattr(fb_msg, "reasoning_content", "") or ""
                    if fb_msg.tool_calls:
                        tc = fb_msg.tool_calls[0]
                        try:
                            args = json.loads(tc.function.arguments)
                            if isinstance(args, list):
                                merged = {}
                                for item in args:
                                    if isinstance(item, dict):
                                        merged.update(item)
                                args = merged if merged else (args[0] if (args and isinstance(args[0], dict)) else {})
                        except Exception as json_err:
                            return {
                                "type": "json_error",
                                "content": f"JSON Decoding Error in fallback: {str(json_err)}"
                            }
                        return {
                            "type": "tool_call",
                            "tool_call_id": tc.id,
                            "tool_name": tc.function.name,
                            "arguments": args,
                            "content": fb_content
                        }
                    else:
                        if fb_content:
                            fb_extracted = extract_fallback_tool_call(fb_content, tools=tools)
                            if fb_extracted:
                                return fb_extracted
                        return {
                            "type": "thought",
                            "content": (fb_content[:1800] if fb_content else "I am reflecting and planning my next action.")
                        }
                except Exception as fb_err:
                    print(f"⚠️ [Agora Engine] Fallback to DeepSeek V4.1 Flash also failed: {fb_err}")

            return {
                "type": "error",
                "content": f"LLM Error ({agent_model}): {str(e)}"
            }
    
    return {
        "type": "error",
        "content": f"LLM Error ({agent_model}): Max retries exceeded without action."
    }
