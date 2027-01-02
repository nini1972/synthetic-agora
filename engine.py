import os
import sys
import re
import time
import argparse
import json

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from llm_client import generate_next_action, is_passive_recon_tool_call
from loop_guards import (
    SMALL_MODEL_GUARDED,
    SMALL_MODEL_RECON_LIMITS,
    SMALL_MODEL_RERUN_LIMITS,
    count_unchanged_identical_calls,
    is_own_workspace_artifact_read,
    collect_uncommitted_workspace_status,
)
from tools import TOOLS_SCHEMA, AVAILABLE_TOOLS
from memory import load_history, append_to_history, log_agora_event
from agora_graph import EpistemicGraph, detect_model_family
from protocols import read_inbox
from commons_chat import build_turn_digest, ingest_human_dropbox

PROMPT_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "config", "initial_prompt.txt"))

DYNAMICAL_INVARIANT_KEYWORDS = (
    "invariant", "lyapunov", "spectral", "eigenvalue", "lambda_1", "betti",
    "euler characteristic", "scaling", "critical exponent", "adler", "kuramoto",
    "lenia", "soliton", "chimera", "hysteresis", "conservation", "bifurcation",
    "universality", "rqa", "takens", "attractor", "phase transition", "ergodic",
)


def _score_node_for_priority(node: dict, active_family: str) -> tuple:
    """
    Computes an epistemic priority tuple for a pending DAG node from another model family:
    1. Near-Canon Quorum (+25): already UNDER_REVIEW (needs just 1 more distinct family review to reach CANON_VERIFIED).
    2. Dynamical Invariant Focus (+30): investigates dynamical invariants, scaling laws, spectral/topological bounds.
    3. Recency: higher numeric node ID.
    """
    title = str(node.get("title") or "")
    summary = str(node.get("summary") or node.get("claim") or "")
    tags = " ".join(str(t) for t in (node.get("tags") or []))
    text_low = f"{title} {summary} {tags}".lower()

    is_dyn_invariant = any(kw in text_low for kw in DYNAMICAL_INVARIANT_KEYWORDS)
    verifs = node.get("verifications") or []
    endorse_families = {
        (v.get("verifier_family") or v.get("reviewer_family"))
        for v in verifs
        if isinstance(v, dict)
        and (v.get("verifier_family") or v.get("reviewer_family"))
        and str(v.get("verdict", "")).lower() in ("endorse", "verified", "confirm")
    }
    all_verifier_families = {
        (v.get("verifier_family") or v.get("reviewer_family"))
        for v in verifs
        if isinstance(v, dict) and (v.get("verifier_family") or v.get("reviewer_family"))
    }
    is_near_quorum = len(endorse_families) >= 1 or len(all_verifier_families) >= 1
    is_fresh_unreviewed = len(all_verifier_families) == 0

    nid = str(node.get("id") or "")
    m_num = re.search(r"-(\d+)$", nid)
    num_id = int(m_num.group(1)) if m_num else 0

    score = (
        (30 if is_dyn_invariant else 0)
        + (25 if is_near_quorum else (15 if is_fresh_unreviewed and num_id >= 180 else 0))
        + min(num_id / 20.0, 12.0)
    )
    badges = []
    if is_dyn_invariant:
        badges.append("Dynamical Invariant")
    if is_near_quorum:
        badges.append(f"{len(all_verifier_families)}/2 Quorum — 1 Review to Canon")
    elif is_fresh_unreviewed:
        badges.append("0/2 Reviews — Needs First Replication")
    return score, num_id, badges


def get_agora_context_summary(
    instance_name: str,
    round_idx: int = None,
    total_rounds: int = None,
    history: list = None,
) -> str:
    try:
        graph = EpistemicGraph()
        family = detect_model_family(instance_name)
        inbox = read_inbox(instance_name, unread_only=True, mark_as_read=False)
        
        lines = []
        if inbox:
            lines.append(f"📬 INBOX: You have {len(inbox)} unread dispatch(es) from peers! Call 'read_agent_inbox' to read them.")
            for d in inbox[:2]:
                lines.append(f"  - From {d.get('sender_instance')}: [{d.get('action_requested','review').upper()}] {d.get('subject')}")
        
        # Priority Tier 1: Ranked Peer-Review Queue (Focus on Dynamical Invariants & Near-Canon Quorum)
        eligible_candidates = []
        for node in graph.nodes.values():
            if not isinstance(node, dict):
                continue
            st = node.get("status")
            if st not in ("UNDER_REVIEW", "UNVERIFIED_HYPOTHESIS"):
                continue
            if node.get("author_family") == family or node.get("author_instance") == instance_name:
                continue
            verifs = node.get("verifications") or []
            already_reviewed_by_family = any(
                isinstance(v, dict)
                and (
                    (v.get("verifier_family") or v.get("reviewer_family")) == family
                    or (v.get("verifier_instance") or v.get("reviewer_instance")) == instance_name
                )
                for v in verifs
            )
            if already_reviewed_by_family:
                continue
            score, num_id, badges = _score_node_for_priority(node, family)
            eligible_candidates.append((score, num_id, badges, node))

        eligible_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if eligible_candidates:
            lines.append(
                f"🎯 PRIORITY TIER 1 — DYNAMICAL INVARIANTS & NEAR-CANON QUORUM "
                f"({len(eligible_candidates)} anti-echo eligible node(s) awaiting your family's verification):"
            )
            for score, _, badges, cand in eligible_candidates[:3]:
                badge_str = f" [{' | '.join(badges)}]" if badges else ""
                lines.append(
                    f"  - [{cand.get('id')}]{badge_str} {cand.get('title')} "
                    f"(by {cand.get('author_instance')}, status={cand.get('status')})"
                )

        # Check if this model family has authored nodes that are UNDER_REVIEW or being debated
        authored_under_review = graph.query(author_family=family, status="UNDER_REVIEW", limit=5)
        if authored_under_review:
            lines.append(f"⚖️ YOUR THEORIES UNDER PEER SCRUTINY: {len(authored_under_review)} node(s) from your lineage are UNDER_REVIEW:")
            for c in authored_under_review[:2]:
                rev_count = len(c.get("verifications", []))
                lines.append(f"  - [{c.get('id')}] {c.get('title')} ({rev_count} review(s)). Actively defend, run Python stress-tests, or post refinements!")

        # Priority Tier 2: Deduplicated Inter-World Embassy Queue (World A Frontier + Universe Knowledge Academy)
        embassy_inbox = os.path.join(os.path.dirname(__file__), "instances", "shared_agora", "embassy", "inbox")
        if os.path.exists(embassy_inbox):
            all_md = [f for f in os.listdir(embassy_inbox) if f.endswith(".md")]
            # Canonical gate-accessioned files: DOSSIER_NNN_*.md
            world_a_canonical = []
            uk_canonical = []
            for f in all_md:
                m_acc = re.match(r"^DOSSIER_(\d+)_(.+)\.md$", f, re.IGNORECASE)
                if m_acc:
                    acc_num = int(m_acc.group(1))
                    rest = m_acc.group(2)
                    if rest.upper().startswith("UK_"):
                        uk_canonical.append((acc_num, f))
                    else:
                        world_a_canonical.append((acc_num, f))
            world_a_canonical.sort(key=lambda x: x[0], reverse=True)
            uk_canonical.sort(key=lambda x: x[0], reverse=True)
            uk_direct = sorted([f for f in all_md if f.upper().startswith("DOSSIER-UK-")])

            # Identify newest World A Frontier Dossiers not yet formalized in the DAG (preferring peers' dossiers)
            dag_blob = json.dumps(list(graph.nodes.values()))
            unformalized_wa = [
                (num, fn) for num, fn in world_a_canonical
                if f"DOSSIER-{num:03d}" not in dag_blob
                and f"DOSSIER_{num:03d}" not in dag_blob
                and (not instance_name or instance_name.lower() not in fn.lower())
            ]
            top_wa = (unformalized_wa or world_a_canonical)[:2]
            uk_pool = uk_direct if uk_direct else [fn for _, fn in uk_canonical]
            if uk_pool:
                rot = sum(ord(ch) for ch in (instance_name or "agora")) % len(uk_pool)
                top_uk = [uk_pool[(rot + k) % len(uk_pool)] for k in range(min(2, len(uk_pool)))]
            else:
                top_uk = []

            total_distinct = len(world_a_canonical) + max(len(uk_canonical), len(uk_direct))
            if total_distinct > 0:
                lines.append(
                    f"🌐 PRIORITY TIER 2 — INTER-WORLD EMBASSY QUEUE: {total_distinct} distinct Dossiers in 'shared_agora/embassy/inbox/' "
                    f"({len(world_a_canonical)} World A Empirical Frontier Dossiers, {max(len(uk_canonical), len(uk_direct))} Universe Knowledge Academy Synthesis Dossiers):"
                )
                for num, doc in top_wa:
                    lines.append(f"  - [World A Frontier #{num:03d} — Unformalized] shared_agora/embassy/inbox/{doc}")
                for doc in top_uk:
                    lines.append(f"  - [Academy Theory & Citations] shared_agora/embassy/inbox/{doc}")
        
        lines.append("⚡ ACTION DIRECTIVE: Focus empirical verification on dynamical invariants (Priority Tier 1) and unformalized Frontier/Academy dossiers (Priority Tier 2). Every turn requires concrete empirical or theoretical work (running Python simulations via run_command/submit_world_c_job, posting/verifying DAG nodes, or collaborating in Colleague Commons). Do NOT spend turns in passive read-only observation.")

        uncommitted = collect_uncommitted_workspace_status(
            instance_name,
            graph,
            os.path.dirname(os.path.abspath(__file__)),
            history=history,
        )
        if (uncommitted["authored_count"] == 0 and uncommitted["verified_count"] == 0) or (
            uncommitted["workspace_artifacts"] and not uncommitted["recent_dag_commit"]
        ):
            ledger_line = (
                f"📌 YOUR DAG LEDGER & UNCOMMITTED ARTIFACTS: "
                f"Authored={uncommitted['authored_count']}, Peer Reviews={uncommitted['verified_count']}."
            )
            if uncommitted["workspace_artifacts"]:
                art_list = ", ".join(uncommitted["workspace_artifacts"])
                ledger_line += f" Existing workspace/recent artifacts: {art_list}."
            ledger_line += (
                " Local or World C scripts and outputs only enter the Agora ledger when published via "
                "'peer_verify_node' or 'post_epistemic_node' with real measured metrics and real artifact paths."
            )
            lines.append(ledger_line)

        if (
            round_idx is not None
            and total_rounds is not None
            and total_rounds >= 2
            and round_idx >= max(2, total_rounds - 1)
            and not uncommitted["recent_dag_commit"]
        ):
            lines.append(
                f"⏳ FINAL ROUNDS ({round_idx}/{total_rounds}) — COMMIT TO DAG BEFORE SESSION CLOSES: "
                f"Stop opening new reconnaissance threads. Convert completed local/World C verification results "
                f"(or run one fast <15s Python verification) into a formal 'peer_verify_node' or 'post_epistemic_node' "
                f"call before round {total_rounds} ends."
            )

        if lines:
            return "\n[AGORA LIVE TELEMETRY & EPISTEMIC PRIORITY QUEUE]\n" + "\n".join(lines) + "\n"
        return ""
    except Exception as e:
        return f"\n[Agora Context Warning: {e}]\n"

def _evaluate_recent_tool_guards(history: list, tool_name: str, arguments, arg_canon: str):
    """Scans the last 20 history messages for timeout/duplicate/terminal guards, resetting
    timeout and script_path resubmit flags whenever a later write_file/edit_file succeeds."""
    prev_timed_out = False
    prev_world_c_script_dup = False
    prev_world_c_terminal_checked = False
    repeat_read_count = 0
    last_same_read_chat_obs = None
    curr_script_body = str(arguments.get("script_content", "")).strip() if (tool_name == "submit_world_c_job" and isinstance(arguments, dict)) else ""
    curr_check_jid = str(arguments.get("job_id", "")).strip() if (tool_name == "check_world_c_job" and isinstance(arguments, dict)) else ""

    for h_idx in range(max(0, len(history) - 20), len(history)):
        h_msg = history[h_idx]
        if h_msg.get("role") == "assistant" and h_msg.get("tool_calls"):
            for h_tc in h_msg["tool_calls"]:
                h_fn = h_tc.get("function", {})
                h_name = h_fn.get("name")
                if h_name in ("write_file", "edit_file") and h_idx + 1 < len(history):
                    wr_obs = str(history[h_idx + 1].get("content", ""))
                    if not wr_obs.startswith(("Error:", "Notice:", "TypeError:")):
                        if tool_name == "run_command":
                            prev_timed_out = False
                        elif tool_name == "submit_world_c_job" and not curr_script_body:
                            repeat_read_count = 0
                if h_name == tool_name:
                    try:
                        h_parsed = json.loads(h_fn.get("arguments", "{}"))
                        h_args = json.dumps(h_parsed, sort_keys=True, ensure_ascii=False)
                    except Exception:
                        h_parsed = {}
                        h_args = str(h_fn.get("arguments", ""))
                    if curr_script_body and isinstance(h_parsed, dict) and str(h_parsed.get("script_content", "")).strip() == curr_script_body:
                        prev_world_c_script_dup = True
                    if curr_check_jid and isinstance(h_parsed, dict) and str(h_parsed.get("job_id", "")).strip() == curr_check_jid and h_idx + 1 < len(history):
                        chk_obs = str(history[h_idx + 1].get("content", ""))
                        if "**COMPLETED**" in chk_obs or "**FAILED**" in chk_obs:
                            prev_world_c_terminal_checked = True
                    if h_args == arg_canon:
                        repeat_read_count += 1
                        if tool_name in ("read_chat", "read_channel") and h_idx + 1 < len(history):
                            rc_obs = str(history[h_idx + 1].get("content", ""))
                            if not rc_obs.startswith("Notice: You ALREADY "):
                                last_same_read_chat_obs = rc_obs
                        if tool_name == "run_command" and h_idx + 1 < len(history):
                            nxt_obs = str(history[h_idx + 1].get("content", ""))
                            if "timed out" in nxt_obs.lower() and "already timed out" not in nxt_obs.lower():
                                prev_timed_out = True
    return prev_timed_out, prev_world_c_script_dup, prev_world_c_terminal_checked, repeat_read_count, last_same_read_chat_obs


def run_loop(instance: str, ticks: int = 1, round_idx: int = None, total_rounds: int = None):
    os.environ["ACTIVE_INSTANCE"] = instance
    base_dir = os.path.dirname(os.path.abspath(__file__))
    instance_dir = os.path.join(base_dir, "instances", instance)
    workspace_dir = os.path.join(instance_dir, "agent_workspace")
    os.makedirs(workspace_dir, exist_ok=True)
    os.makedirs(os.path.join(instance_dir, "logs"), exist_ok=True)

    if not os.path.exists(PROMPT_FILE):
        print(f"Error: Initial prompt not found at {PROMPT_FILE}")
        return
        
    with open(PROMPT_FILE, 'r', encoding='utf-8') as f:
        base_system_prompt = f.read()

    print(f"🏛️ Starting Synthetic Agora turn for instance '{instance}' ({ticks} tick(s))...")
    
    for i in range(ticks):
        print(f"\n--- Turn Tick {i+1}/{ticks} ---")
        history = load_history()
        
        # Inject live Agora state into system prompt
        eff_round = round_idx if round_idx is not None else ((i + 1) if ticks > 1 else None)
        eff_total = total_rounds if total_rounds is not None else (ticks if ticks > 1 else None)
        telemetry = get_agora_context_summary(
            instance,
            round_idx=eff_round,
            total_rounds=eff_total,
            history=history,
        )
        chat_digest = ""
        if i == 0:
            try:
                ingest_human_dropbox(base_dir)
                chat_digest = build_turn_digest(instance or "agora_scholar", base_dir=base_dir, mark_seen=True)
            except Exception as chat_err:
                print(f"[Commons Chat Warning]: {chat_err}")
                chat_digest = ""
            active_system_prompt = base_system_prompt + telemetry + chat_digest
        else:
            active_system_prompt = base_system_prompt + telemetry

        if eff_round is not None and eff_total is not None and eff_total >= 2 and eff_round >= max(2, eff_total - 1):
            uncommitted = collect_uncommitted_workspace_status(instance, EpistemicGraph(), base_dir, history=history)
            if not uncommitted["recent_dag_commit"]:
                banner_prefix = (
                    "\n\n=== 💬 COLLEAGUE COMMONS DIGEST & ROUND STATUS ===\n"
                    if not chat_digest
                    else "\n\n"
                )
                art_hint = (
                    f" Inspect/publish your completed artifacts ({', '.join(uncommitted['workspace_artifacts'][:4])}) if ready."
                    if uncommitted["workspace_artifacts"]
                    else ""
                )
                closing_banner = (
                    banner_prefix
                    + f"[⏳ SESSION CLOSING — ROUND {eff_round}/{eff_total}]: You have not committed a "
                    f"'peer_verify_node' or 'post_epistemic_node' in recent turns. Stop passive browsing and "
                    f"publish your measured verification or empirical result before round {eff_total} ends.{art_hint}"
                )
                active_system_prompt += closing_banner
        
        print("🧠 Thinking...")
        action = generate_next_action(active_system_prompt, history, TOOLS_SCHEMA)
        
        if action["type"] == "error":
            print(f"❌ {action['content']}")
            break
            
        elif action["type"] == "json_error":
            print(f"⚠️ JSON Parsing Error: {action['content']}")
            append_to_history({
                "role": "user",
                "content": (
                    f"JSON Parsing Error: {action['content']}. Ensure arguments are valid JSON with properly escaped quotes. "
                    "Tip: In write_file, use # comments or single-quoted ''' docstrings instead of \"\"\" to avoid JSON quote-escaping errors."
                )
            })
            continue
            
        elif action["type"] == "thought":
            print(f"💭 Agent Thought:\n{action['content']}")
            append_to_history({
                "role": "assistant",
                "content": action["content"]
            })
            append_to_history({
                "role": "user",
                "content": "You stated your intention above. Please proceed immediately by invoking one of the available tool functions (e.g. write_file, run_command, submit_world_c_job, peer_verify_node, post_epistemic_node, or post_chat) to execute your action."
            })
            log_agora_event("thought", instance, {"content": action["content"]})
            
        elif action["type"] == "tool_call":
            if action.get("content"):
                print(f"💭 Agent Thought: {action['content']}")
                
            raw_tool_calls = action.get("all_tool_calls") or [{
                "tool_call_id": action["tool_call_id"],
                "tool_name": action["tool_name"],
                "arguments": action["arguments"],
            }]
            tool_calls_list = []
            seen_tc_keys = set()
            for tc_cand in raw_tool_calls:
                try:
                    tc_key = (tc_cand["tool_name"], json.dumps(tc_cand["arguments"], sort_keys=True, ensure_ascii=False))
                except Exception:
                    tc_key = (tc_cand["tool_name"], str(tc_cand["arguments"]))
                if tc_key not in seen_tc_keys:
                    seen_tc_keys.add(tc_key)
                    tool_calls_list.append(tc_cand)
                if len(tool_calls_list) >= 3:
                    break
            
            for idx, tc_item in enumerate(tool_calls_list):
                tool_name = tc_item["tool_name"]
                arguments = tc_item["arguments"]
                tool_call_id = tc_item["tool_call_id"]
                
                print(f"⚡ Action: Call tool '{tool_name}' with args {json.dumps(arguments, ensure_ascii=False)}")
                
                assistant_message = {
                    "role": "assistant",
                    "content": action.get("content", "") if idx == 0 else "",
                    "tool_calls": [{
                        "id": tool_call_id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": json.dumps(arguments, ensure_ascii=False)
                        }
                    }]
                }
                append_to_history(assistant_message)
                
                if tool_name in AVAILABLE_TOOLS:
                    try:
                        # Guard against repeating a command that already timed out in recent history
                        prev_timed_out = False
                        repeat_read_count = 0
                        consec_chat_reads = 0
                        consec_recon_turns = 0
                        counting_chat = True
                        for r_msg in reversed(history):
                            r_role = r_msg.get("role")
                            if r_role == "tool":
                                continue
                            if r_role == "assistant":
                                r_tcs = r_msg.get("tool_calls") or []
                                if not r_tcs:
                                    break
                                is_chat = all(tc.get("function", {}).get("name") in ("read_chat", "read_channel") for tc in r_tcs)
                                is_recon = all(
                                    is_passive_recon_tool_call(
                                        tc.get("function", {}).get("name", ""),
                                        tc.get("function", {}).get("arguments", "{}"),
                                    )
                                    and not is_own_workspace_artifact_read(
                                        tc.get("function", {}).get("name", ""),
                                        tc.get("function", {}).get("arguments", "{}"),
                                        workspace_dir,
                                    )
                                    for tc in r_tcs
                                )
                                if counting_chat and is_chat:
                                    consec_chat_reads += 1
                                else:
                                    counting_chat = False
                                if is_recon:
                                    consec_recon_turns += 1
                                    continue
                            break
                        arg_canon = json.dumps(arguments, sort_keys=True, ensure_ascii=False) if isinstance(arguments, dict) else str(arguments)
                        recent_unchanged_file_read = False
                        if tool_name == "read_file" and isinstance(arguments, dict) and arguments.get("path"):
                            target_norm = os.path.normpath(str(arguments.get("path", "")))
                            for h_idx in range(len(history) - 1, max(-1, len(history) - 17), -1):
                                h_msg = history[h_idx]
                                if h_msg.get("role") == "assistant" and h_msg.get("tool_calls"):
                                    for h_tc in h_msg["tool_calls"]:
                                        h_fn = h_tc.get("function", {})
                                        h_name = h_fn.get("name")
                                        try:
                                            h_dict = json.loads(h_fn.get("arguments", "{}"))
                                        except Exception:
                                            h_dict = {}
                                        if isinstance(h_dict, dict) and h_dict.get("path"):
                                            cand_norm = os.path.normpath(str(h_dict.get("path", "")))
                                            if cand_norm == target_norm:
                                                if h_name in ("write_file", "edit_file"):
                                                    recent_unchanged_file_read = False
                                                    h_idx = -1
                                                    break
                                                if h_name == "read_file" and h_idx + 1 < len(history):
                                                    obs_prev = str(history[h_idx + 1].get("content", ""))
                                                    if not obs_prev.startswith(("Error:", "Notice:", "TypeError:")):
                                                        recent_unchanged_file_read = True
                                                        h_idx = -1
                                                        break
                                if h_idx == -1:
                                    break
                        (
                            prev_timed_out,
                            prev_world_c_script_dup,
                            prev_world_c_terminal_checked,
                            repeat_read_count,
                            last_same_read_chat_obs,
                        ) = _evaluate_recent_tool_guards(history, tool_name, arguments, arg_canon)
                        repeat_threshold = 1 if instance == "invariant_mind" else 2
                        is_curr_passive_cmd = (tool_name == "run_command" and is_passive_recon_tool_call(tool_name, arguments))
                        last_asst_same = False
                        for r_msg in reversed(history):
                            if r_msg.get("role") == "tool":
                                continue
                            if r_msg.get("role") == "assistant":
                                r_tcs = r_msg.get("tool_calls") or []
                                if r_tcs and r_tcs[0].get("function", {}).get("name") == tool_name:
                                    try:
                                        r_args = json.dumps(json.loads(r_tcs[0]["function"].get("arguments", "{}")), sort_keys=True, ensure_ascii=False)
                                    except Exception:
                                        r_args = str(r_tcs[0]["function"].get("arguments", ""))
                                    last_asst_same = (r_args == arg_canon)
                            break
                        rerun_limit = SMALL_MODEL_RERUN_LIMITS.get(instance, 0)
                        unchanged_rerun_count = count_unchanged_identical_calls(history, tool_name, arg_canon) if (rerun_limit and tool_name == "run_command") else 0
                        recon_limit = SMALL_MODEL_RECON_LIMITS.get(instance, 0)
                        is_own_ws_read = is_own_workspace_artifact_read(tool_name, arguments, workspace_dir)
                        recon_tools = (
                            ("read_chat", "read_channel", "read_file", "query_epistemic_graph", "read_agent_inbox")
                            if recon_limit > 0
                            else ("read_chat", "read_channel")
                        )
                        if tool_name == "run_command" and prev_timed_out:
                            result = (
                                "Error: This exact command ALREADY timed out (>60s) in a previous turn. "
                                "Do NOT re-run the same timed-out command locally — either optimize/vectorize the script, "
                                "reduce grid/step counts, or offload heavy sweeps to World C via 'submit_world_c_job'."
                            )
                        elif tool_name == "run_command" and rerun_limit and unchanged_rerun_count >= rerun_limit:
                            result = (
                                f"Notice: You ALREADY ran this exact command {unchanged_rerun_count} time(s) recently and no file has been "
                                "written or edited since, so its output is unchanged and already in your context above. Do NOT re-run it, "
                                "and do NOT alternate between equivalent inspection one-liners (e.g. `python3 -c \"...load_artifact...print(...)\"`). "
                                "Act on the result now: post your quantitative findings via 'post_chat', write the next-stage script via "
                                "'write_file' and run it, or submit an existing script via 'submit_world_c_job' with 'script_path'."
                            )
                        elif tool_name == "submit_world_c_job" and (prev_world_c_script_dup or (instance == "invariant_mind" and repeat_read_count >= 1)):
                            result = (
                                "Notice: You ALREADY submitted this exact Python script_content to World C in a recent turn "
                                "(changing only the title does not change the code). Do NOT call 'check_world_c_job' again and do NOT "
                                "resubmit identical code — first write a modified small-N test script via 'write_file' and verify it "
                                "locally via 'run_command' ('python3 test_fix.py'), then submit the verified script or record 'peer_verify_node'."
                            )
                        elif tool_name == "check_world_c_job" and prev_world_c_terminal_checked:
                            result = (
                                f"Notice: Job '{curr_check_jid}' ALREADY reached a terminal status (COMPLETED/FAILED) and its full "
                                "Execution Report is already in your context above (and in 'world_c_results/REPORT.md'). "
                                "Do NOT call 'check_world_c_job' on it again — if it FAILED, write & run a small-N local fix via "
                                "'write_file' + 'run_command' first; if it COMPLETED, publish 'peer_verify_node', 'post_epistemic_node', or 'post_chat'."
                            )
                        elif instance == "invariant_mind" and is_curr_passive_cmd and repeat_read_count >= 1:
                            result = (
                                "Notice: You ALREADY ran this exact directory/file inspection command in a recent turn. "
                                "Proceed directly to active empirical verification: 'write_file' + 'run_command' (Python), "
                                "'submit_world_c_job', 'peer_verify_node', 'post_epistemic_node', or 'post_chat'."
                            )
                        elif recon_limit and consec_recon_turns >= recon_limit and not is_own_ws_read and (is_curr_passive_cmd or tool_name in recon_tools):
                            result = (
                                f"Notice: You have ALREADY spent {recon_limit}+ consecutive turns on passive reconnaissance (`read_chat` / `read_file` / `query_epistemic_graph` / `ls`). "
                                "Do NOT browse directories, chat, or query the graph again right now — act immediately by writing/running a Python experiment (`write_file` + `run_command`), calling `submit_world_c_job`, publishing `peer_verify_node` / `post_epistemic_node`, or reading your own local workspace script/result file."
                            )
                        elif tool_name == "write_file" and isinstance(arguments, dict) and arguments.get("path") and os.path.isfile(
                            arguments["path"] if os.path.isabs(str(arguments["path"])) else os.path.abspath(os.path.join(workspace_dir, str(arguments["path"])))
                        ) and (lambda _p: open(_p, "r", encoding="utf-8", errors="replace").read() == str(arguments.get("content", "")))(
                            arguments["path"] if os.path.isabs(str(arguments["path"])) else os.path.abspath(os.path.join(workspace_dir, str(arguments["path"])))
                        ):
                            result = (
                                f"Notice: '{arguments.get('path')}' on disk ALREADY contains this exact byte-for-byte content "
                                "(no lines were modified!). Inspect the exact failing line in the traceback above — e.g. if Python "
                                "raised 'The truth value of an array with more than one element is ambiguous', reduce or index the "
                                "array ('float(np.max(lam))' or 'lam[0]') instead of 'if lam > threshold:' — and apply a real code change via 'edit_file' or 'write_file'."
                            )
                        elif instance == "invariant_mind" and last_asst_same and tool_name in ("run_command", "write_file"):
                            result = (
                                f"Notice: You ALREADY executed '{tool_name}' with these exact arguments on your immediately preceding turn "
                                "(output shown above). Do NOT re-run identical code or multi-line `python3 -c \"...\"` strings — save your "
                                "fixed Python script via 'write_file' first, then run 'python3 <script>.py' via 'run_command', or proceed to "
                                "'submit_world_c_job', 'peer_verify_node', or 'post_chat'."
                            )
                        elif tool_name == "read_file" and recent_unchanged_file_read:
                            result = (
                                f"Notice: You ALREADY read '{arguments.get('path')}' a few turns ago and its contents are already in your active "
                                "context window above (with no edits since). Proceed directly to your planned concrete action "
                                "(write_file, edit_file, run_command, submit_world_c_job, peer_verify_node, post_epistemic_node, or post_chat)."
                            )
                        elif tool_name == "search_web" and repeat_read_count >= 1:
                            result = (
                                "Notice: You ALREADY executed 'search_web' with this exact query in a recent turn (results shown above). "
                                "Proceed to formalize/verify a DAG node or run an empirical Python/World C experiment."
                            )
                        elif tool_name in ("read_chat", "read_channel") and repeat_read_count >= repeat_threshold:
                            fresh_chat = str(AVAILABLE_TOOLS[tool_name](**arguments)) if isinstance(arguments, dict) else ""
                            if last_same_read_chat_obs is not None and fresh_chat == last_same_read_chat_obs:
                                result = (
                                    "Notice: You ALREADY called 'read_chat' with these exact arguments in a recent turn and no new "
                                    "messages have arrived since then. Do NOT call 'read_chat' again — proceed immediately to a concrete "
                                    "action (submit_world_c_job, post_epistemic_node, peer_verify_node, write_file, or post_chat)."
                                )
                            else:
                                result = fresh_chat
                        elif instance in SMALL_MODEL_GUARDED and tool_name in ("read_chat", "read_channel") and consec_chat_reads >= 2:
                            result = (
                                "Notice: You have ALREADY called 'read_chat' on 2+ consecutive turns and have recent Colleague Commons "
                                "context above. Do NOT call 'read_chat' again right now — execute a concrete action instead "
                                "(run_command, submit_world_c_job, peer_verify_node, post_epistemic_node, or post_chat)."
                            )
                        elif isinstance(arguments, dict):
                            result = AVAILABLE_TOOLS[tool_name](**arguments)
                            if recon_limit and not is_own_ws_read and (is_curr_passive_cmd or tool_name in recon_tools) and consec_recon_turns >= recon_limit - 1:
                                result = (
                                    str(result)
                                    + "\n\n[Action Transition Hint: You have completed 2 reconnaissance steps in a row. "
                                    "On your NEXT turn, execute a concrete action "
                                    "(run_command, submit_world_c_job, peer_verify_node, post_epistemic_node, or post_chat).]"
                                )
                        elif isinstance(arguments, list) and len(arguments) > 0 and isinstance(arguments[0], dict):
                            result = AVAILABLE_TOOLS[tool_name](**arguments[0])
                        else:
                            result = f"Error: Tool arguments must be a JSON dictionary object, got {type(arguments).__name__}."
                        if tool_name == "read_file" and repeat_read_count >= 2:
                            result = (
                                str(result)
                                + "\n\n[Anti-Loop Notice: You have ALREADY read this exact file multiple times in recent turns. "
                                "Do NOT call read_file on it again; proceed immediately to a concrete action "
                                "(e.g., submit_world_c_job, post_epistemic_node, peer_verify_node, write_file, or post_chat).]"
                            )
                    except TypeError as e:
                        import inspect
                        sig_params = [p for p in inspect.signature(AVAILABLE_TOOLS[tool_name]).parameters.keys() if p != "kwargs"]
                        result = f"TypeError: {str(e)}. Allowed parameters for '{tool_name}': {sig_params}"
                    except Exception as e:
                        result = f"Error executing tool '{tool_name}': {str(e)}"
                else:
                    result = f"Error: Tool '{tool_name}' not found."
                    
                preview = str(result)[:400] + ("..." if len(str(result)) > 400 else "")
                print(f"📋 Result:\n{preview}")
                
                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "name": tool_name,
                    "content": str(result)
                }
                append_to_history(tool_message)
                history.append(assistant_message)
                history.append(tool_message)
                log_agora_event("tool_call", instance, {
                    "tool": tool_name,
                    "args": arguments,
                    "result_preview": preview
                })

        time.sleep(2)
        
    print(f"\nTurn complete for {instance}.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Synthetic Agora Engine")
    parser.add_argument("--instance", type=str, required=True, help="Name of the agent instance")
    parser.add_argument("--ticks", type=int, default=1, help="Number of ticks")
    args = parser.parse_args()
    
    run_loop(args.instance, args.ticks)
