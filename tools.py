import os
import sys
import subprocess
import signal
import json
import urllib.request
import urllib.parse
from html.parser import HTMLParser
from typing import Any, Optional, Dict, List, Union
from agora_graph import EpistemicGraph, get_shared_agora_dir
from protocols import send_dispatch, read_inbox
from embassy import export_treaty_to_embassy as _export_treaty_to_embassy

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

graph = EpistemicGraph()

def get_workspace_dir() -> str:
    instance_name = os.getenv("ACTIVE_INSTANCE", "")
    if not instance_name:
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "agent_workspace"))
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "instances", instance_name, "agent_workspace"))

def _resolve_existing_or_prefix(candidate: str) -> str:
    if os.path.exists(candidate):
        return candidate
    parent_dir = os.path.dirname(candidate)
    base_name = os.path.basename(candidate)
    if parent_dir and os.path.isdir(parent_dir) and base_name:
        import re
        stem, ext = os.path.splitext(base_name)
        clean_stem = stem.rstrip("_-.").lower()
        norm_req = re.sub(r"[^a-z0-9]", "", re.sub(r"^dossier[_-]?\d+[_-]?", "dossier_", clean_stem))
        num_m = re.match(r"^dossier[_-](\d+)$", clean_stem)
        if len(clean_stem) >= 8 or num_m:
            try:
                for entry in sorted(os.listdir(parent_dir)):
                    if ext and not entry.lower().endswith(ext.lower()):
                        continue
                    e_stem = os.path.splitext(entry)[0].lower()
                    if len(clean_stem) >= 8 and e_stem.startswith(clean_stem):
                        return os.path.join(parent_dir, entry)
                    if num_m and re.match(rf"^dossier[_-]0*{num_m.group(1)}(?:[_-]|$)", e_stem):
                        return os.path.join(parent_dir, entry)
                    norm_entry = re.sub(r"[^a-z0-9]", "", re.sub(r"^dossier[_-]?\d+[_-]?", "dossier_", e_stem))
                    if len(norm_req) >= 12 and (norm_entry.startswith(norm_req) or norm_req.startswith(norm_entry)):
                        return os.path.join(parent_dir, entry)
            except Exception:
                pass
    return candidate

def _get_absolute_path(path_str: str, resolve_fuzzy: bool = True, for_write: bool = False) -> str:
    workspace = get_workspace_dir()
    shared = get_shared_agora_dir()
    _maybe_fuzzy = _resolve_existing_or_prefix if resolve_fuzzy else (lambda p: p)
    
    # Handle direct shared_agora references
    norm_path = path_str.replace("\\", "/").lstrip("/")
    if norm_path.startswith("instances/shared_agora/"):
        rel_to_shared = norm_path[len("instances/shared_agora/"):]
        return _maybe_fuzzy(os.path.abspath(os.path.join(shared, rel_to_shared)))
    if norm_path.startswith("shared_agora/"):
        rel_to_shared = norm_path[len("shared_agora/"):]
        return _maybe_fuzzy(os.path.abspath(os.path.join(shared, rel_to_shared)))
    if norm_path.startswith("embassy/"):
        return _maybe_fuzzy(os.path.abspath(os.path.join(shared, norm_path)))
    if norm_path.startswith("world_c/"):
        return _maybe_fuzzy(os.path.abspath(os.path.join(shared, norm_path)))
    if norm_path.startswith("commons/"):
        return _maybe_fuzzy(os.path.abspath(os.path.join(shared, norm_path)))

    # Strip redundant leading workspace/ or agent_workspace/ prefix if present
    cleaned_rel = path_str
    for prefix in ("workspace/", "workspace\\", "agent_workspace/", "agent_workspace\\"):
        if cleaned_rel.startswith(prefix):
            candidate = os.path.abspath(os.path.join(workspace, cleaned_rel[len(prefix):]))
            if os.path.exists(candidate) or not os.path.exists(os.path.abspath(os.path.join(workspace, path_str))):
                cleaned_rel = cleaned_rel[len(prefix):]
                break
    
    target = _maybe_fuzzy(os.path.abspath(os.path.join(workspace, cleaned_rel)))
    if not for_write and not os.path.exists(target):
        # Check in local world_c_results
        ws_res = _maybe_fuzzy(os.path.abspath(os.path.join(workspace, "world_c_results", os.path.basename(cleaned_rel))))
        if os.path.exists(ws_res):
            return ws_res
        # Check in shared directory
        shared_direct = _maybe_fuzzy(os.path.abspath(os.path.join(shared, norm_path)))
        if os.path.exists(shared_direct):
            return shared_direct
        # Check in shared artifacts directory
        shared_art = _maybe_fuzzy(os.path.abspath(os.path.join(shared, "artifacts", os.path.basename(cleaned_rel))))
        if os.path.exists(shared_art):
            return shared_art
        # Check in shared embassy directory
        shared_embassy = _maybe_fuzzy(os.path.abspath(os.path.join(shared, "embassy", "inbox", os.path.basename(cleaned_rel))))
        if os.path.exists(shared_embassy):
            return shared_embassy
        # Check in shared world_c reports
        shared_report = _maybe_fuzzy(os.path.abspath(os.path.join(shared, "world_c", "reports", os.path.basename(cleaned_rel))))
        if os.path.exists(shared_report):
            return shared_report
        # Check in shared world_c artifacts
        shared_art_wc = _maybe_fuzzy(os.path.abspath(os.path.join(shared, "world_c", "artifacts", os.path.basename(cleaned_rel))))
        if os.path.exists(shared_art_wc):
            return shared_art_wc
        # Check within job subdirectories or legacy world_c_<job_id>_<filename> references in shared world_c artifacts
        shared_art_dir = os.path.join(shared, "world_c", "artifacts")
        if os.path.exists(shared_art_dir):
            base_name = os.path.basename(cleaned_rel)
            if base_name.startswith("world_c_"):
                rest = base_name[len("world_c_"):]
                for entry_dir in os.listdir(shared_art_dir):
                    prefix = entry_dir + "_"
                    if rest.startswith(prefix):
                        cand_sub = os.path.join(shared_art_dir, entry_dir, rest[len(prefix):])
                        if os.path.isfile(cand_sub):
                            return cand_sub
            for root, _, files in os.walk(shared_art_dir):
                if base_name in files:
                    return os.path.join(root, base_name)
                for file_entry in files:
                    if file_entry.endswith(f"_{base_name}"):
                        return os.path.join(root, file_entry)
    return target

def _is_safe_path(path_str: str, resolve_fuzzy: bool = True, for_write: bool = False) -> bool:
    workspace = get_workspace_dir()
    shared = get_shared_agora_dir()
    target = _get_absolute_path(path_str, resolve_fuzzy=resolve_fuzzy, for_write=for_write)
    return target.startswith(workspace) or target.startswith(shared)

def _artifact_path_exists(raw_path: str) -> bool:
    """Checks whether at least one cited file-like artifact_path actually exists on disk."""
    import re
    entries = [p.strip().strip("\"'`") for p in re.split(r"[,;]+", raw_path or "") if p.strip().strip("\"'`")]
    file_entries = []
    for entry in entries:
        low = entry.lower()
        if low.startswith(("http://", "https://")):
            continue
        if low.startswith("job_") and "/" not in entry and "\\" not in entry and "." not in entry:
            continue
        file_entries.append(entry)
    if not file_entries:
        return True

    ws_dir = get_workspace_dir()
    shared_dir = get_shared_agora_dir()
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    for cand in file_entries:
        probe_paths = [
            os.path.join(shared_dir, "artifacts", cand),
            os.path.join(shared_dir, "world_c", "artifacts", cand),
            os.path.join(ws_dir, "world_c_results", cand),
            os.path.join(repo_dir, cand),
        ]
        try:
            probe_paths.insert(0, _get_absolute_path(cand, resolve_fuzzy=True))
        except Exception:
            pass
        if any(p and os.path.exists(p) for p in probe_paths):
            return True
    return False


# --- AGORA SPECIFIC EPISTEMIC TOOLS ---

def post_epistemic_node(
    title: str,
    node_type: str,
    summary: str,
    artifact_path: str = "",
    parents: list = None,
    tags: list = None,
    confidence: float = 0.85,
    parent: Any = None,
    **kwargs
) -> str:
    instance_name = os.getenv("ACTIVE_INSTANCE", "anonymous_agent")
    if parent is not None and not parents:
        parents = [parent] if isinstance(parent, str) else list(parent)
    
    import re
    # Intercept non-scientific meta-exit nodes, status notes, and unquantified empirical nodes from polluting the DAG
    lower_title = title.lower()
    if any(k in lower_title for k in ["termination of ai", "conclusion of participation", "exit note", "terminating instance"]):
        return "Notice: Epistemic DAG nodes are strictly reserved for scientific hypotheses, formal proofs, empirical tests, and domain syntheses. Meta-exit or conclusion notes should be written to your local workspace, not posted as knowledge nodes. You remain on active peer-review standby."
    if any(k in lower_title for k in ["this plot shows", "reviewed key dossiers", "status update", "summary of next steps", "prepared next steps"]):
        return "Notice: Status updates, dossier reading notes, and image captions belong in your local workspace or Colleague Commons ('post_chat' / 'peer_verify_node'), not as DAG nodes."
    if str(node_type).strip().lower() == "empirical_test" and not (artifact_path or "").strip() and not re.search(r"\d", summary or ""):
        return "Notice: 'empirical_test' nodes require quantitative measurements (numeric results) or a generated 'artifact_path' from Python or World C. Run an experiment via 'run_command' / 'submit_world_c_job', or use 'peer_verify_node' / 'post_chat'."
    if (artifact_path or "").strip() and not _artifact_path_exists(artifact_path):
        return (
            f"Error: Cited artifact_path '{artifact_path}' does not exist in your workspace or shared_agora. "
            f"Do NOT publish an epistemic node citing an ungenerated plot or output file — fix and run your script via "
            f"'write_file' + 'run_command' (or wait for your World C job to complete) first."
        )
        
    try:
        node = graph.post_node(
            title=title,
            node_type=node_type,
            author_instance=instance_name,
            summary=summary,
            artifact_path=artifact_path,
            parents=parents or [],
            tags=tags or [],
            confidence=confidence
        )
        if node.get("_already_existed"):
            return (
                f"Notice: You ALREADY published this node as [{node['id']}] ('{node['title']}', status: {node['status']}). "
                f"Existing node updated in-place — do NOT call post_epistemic_node for this finding again; "
                f"proceed immediately to a different action (e.g., peer_verify_node, post_chat, or a new experiment)."
            )
        return f"Successfully created Epistemic Node [{node['id']}] '{node['title']}'. Status: {node['status']}. Visible to all agents in the Agora."
    except Exception as e:
        return f"Error creating epistemic node: {str(e)}"

def peer_verify_node(
    node_id: str,
    verdict: str,
    critique_notes: str,
    confidence: float = 0.9,
    reproduced_artifact_path: str = ""
) -> str:
    instance_name = os.getenv("ACTIVE_INSTANCE", "anonymous_agent")
    verdict_clean = verdict.strip().lower()
    if verdict_clean not in ["endorse", "refute", "inconclusive"]:
        return "Error: verdict must be 'endorse', 'refute', or 'inconclusive'."
        
    try:
        node = graph.peer_verify(
            node_id=node_id,
            verifier_instance=instance_name,
            verdict=verdict_clean,
            critique_notes=critique_notes,
            confidence=confidence,
            reproduced_artifact_path=reproduced_artifact_path
        )
        families = sorted({v.get("verifier_family", "") for v in node.get("verifications", []) if v.get("verifier_family")})
        msg = f"Recorded peer review for [{node_id}]. Current node status is now: {node['status']} (Total verifications: {len(node['verifications'])}, distinct lineages: {families})."
        if instance_name == node.get("author_instance"):
            msg += f" Note: You are the author of [{node_id}]; your '{verdict_clean}' self-review was recorded for transparency and does not count as an endorsement."
        elif node["status"] == "UNDER_REVIEW":
            msg += f" Note: Your review for [{node_id}] is already recorded. Anti-echo quorum requires verification from at least 2 distinct model families to reach CANON_VERIFIED—do NOT call peer_verify_node on [{node_id}] again; proceed to a different node or experiment."
        return msg
    except Exception as e:
        return f"Error recording peer verification: {str(e)}"

def query_epistemic_graph(
    node_id: str = "",
    status: str = "",
    tag: str = "",
    node_type: str = "",
    search_text: str = "",
    limit: int = 10
) -> str:
    try:
        results = graph.query(
            node_id=node_id if node_id else None,
            status=status if status else None,
            tag=tag if tag else None,
            node_type=node_type if node_type else None,
            search_text=search_text if search_text else None,
            limit=limit
        )
        if not results:
            return "No matching epistemic nodes found."
        
        formatted = []
        for r in results:
            verifs = r.get("verifications", [])
            if verifs:
                reviewer_details = ", ".join(
                    f"{v.get('verifier_instance', '?')}({v.get('verifier_family', '?')}:{v.get('verdict', '?')})"
                    for v in verifs
                )
                verif_summary = f"{len(verifs)} review(s) [{reviewer_details}]"
            else:
                verif_summary = "0 review(s)"
            formatted.append({
                "id": r["id"],
                "title": r["title"],
                "type": r["node_type"],
                "author": f"{r['author_instance']} ({r.get('author_family', '')})",
                "status": r["status"],
                "confidence": r.get("confidence", 0.0),
                "summary": r["summary"],
                "artifact": r.get("artifact_path", ""),
                "parents": r.get("parents", []),
                "tags": r.get("tags", []),
                "reviews": verif_summary
            })
        return json.dumps(formatted, indent=2)
    except Exception as e:
        return f"Error querying epistemic graph: {str(e)}"

def send_agent_dispatch(
    recipient: str,
    subject: str,
    body: str,
    reference_node_id: str = "",
    action_requested: str = "review"
) -> str:
    instance_name = os.getenv("ACTIVE_INSTANCE", "anonymous_agent")
    try:
        disp = send_dispatch(
            sender_instance=instance_name,
            recipient_instance_or_guild=recipient,
            subject=subject,
            body=body,
            reference_node_id=reference_node_id,
            action_requested=action_requested
        )
        return f"Dispatch [{disp['dispatch_id']}] sent to '{recipient}' successfully."
    except Exception as e:
        return f"Error sending dispatch: {str(e)}"

def read_agent_inbox(unread_only: bool = False) -> str:
    instance_name = os.getenv("ACTIVE_INSTANCE", "anonymous_agent")
    try:
        inbox = read_inbox(instance_name, unread_only=unread_only)
        if not inbox:
            return "Inbox is empty. No active dispatches found."
        total = len(inbox)
        max_items = 15
        recent = inbox[:max_items] if total > max_items else inbox
        compact = []
        for item in recent:
            entry = dict(item)
            body = entry.get("body")
            if isinstance(body, str) and len(body) > 700:
                entry["body"] = body[:700] + " ... [truncated]"
            compact.append(entry)
        payload = json.dumps(compact, indent=2)
        if len(payload) > 12000:
            payload = payload[:11900] + "\n... [truncated to 12,000 chars]"
        if total > max_items:
            payload = f"[Showing latest {max_items} of {total} dispatches — older broadcasts omitted to preserve context]\n" + payload
        return payload
    except Exception as e:
        return f"Error reading inbox: {str(e)}"

def export_treaty_to_embassy(node_id: str, originating_dossier_filename: str = "") -> str:
    """Deposits a formal Ratified Epistemic Treaty into embassy/outbox/ for a CANON_VERIFIED node."""
    try:
        return _export_treaty_to_embassy(node_id, originating_dossier_filename)
    except Exception as e:
        return f"Error exporting treaty to embassy: {str(e)}"

# --- WORKSPACE FILE & COMMAND TOOLS ---

def _read_readonly_colony_lib_source(path_str: str) -> str | None:
    """Read-only resolver allowing agents to inspect `colony_lib` module source files safely."""
    norm = str(path_str or "").replace("\\", "/")
    idx = norm.find("colony_lib")
    if idx == -1:
        return None
    sub_rel = norm[idx:].lstrip("/")
    candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "world_c")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "world_c")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "world_c")),
        r"C:\Users\ninic\.gemini\antigravity\scratch\world_c",
    ]
    for wc_root in candidates:
        clib_root = os.path.abspath(os.path.join(wc_root, "colony_lib"))
        if not os.path.isdir(clib_root):
            continue
        target = os.path.abspath(os.path.join(wc_root, sub_rel))
        try:
            if os.path.commonpath([target, clib_root]) != clib_root:
                continue
        except ValueError:
            continue
        if os.path.isfile(target) and target.endswith((".py", ".md")):
            with open(target, "r", encoding="utf-8") as f:
                return f.read()
        pkg_dir = target[:-3] if target.endswith(".py") else target
        if os.path.isdir(pkg_dir):
            try:
                if os.path.commonpath([os.path.abspath(pkg_dir), clib_root]) != clib_root:
                    continue
            except ValueError:
                continue
            py_files = sorted(fn for fn in os.listdir(pkg_dir) if fn.endswith(".py"))
            if py_files:
                parts = []
                for fn in py_files:
                    fp = os.path.join(pkg_dir, fn)
                    if os.path.isfile(fp):
                        with open(fp, "r", encoding="utf-8") as f:
                            rel_hdr = os.path.relpath(fp, wc_root).replace("\\", "/")
                            parts.append(f"# === {rel_hdr} ===\n" + f.read())
                if parts:
                    return "\n\n".join(parts)
    return None


def _slice_text_lines(content: str, offset: int = None, limit: int = None, start_line: int = None, end_line: int = None) -> str:
    if offset is None and limit is None and start_line is None and end_line is None:
        return content
    lines = content.splitlines(keepends=True)
    s_idx = 0
    if start_line is not None:
        s_idx = max(0, int(start_line) - 1)
    elif offset is not None:
        s_idx = max(0, int(offset))
    if end_line is not None:
        e_idx = min(len(lines), int(end_line))
    elif limit is not None:
        e_idx = min(len(lines), s_idx + int(limit))
    else:
        e_idx = len(lines)
    return "".join(lines[s_idx:e_idx])


def read_file(path: str, offset: int = None, limit: int = None, start_line: int = None, end_line: int = None, **kwargs) -> str:
    if not _is_safe_path(path):
        clib_src = _read_readonly_colony_lib_source(path)
        if clib_src is not None:
            return _slice_text_lines(clib_src, offset=offset, limit=limit, start_line=start_line, end_line=end_line)
        return "Error: Path is outside of allowed workspace."
    abs_path = _get_absolute_path(path)
    if not os.path.exists(abs_path):
        clib_src = _read_readonly_colony_lib_source(path)
        if clib_src is not None:
            return _slice_text_lines(clib_src, offset=offset, limit=limit, start_line=start_line, end_line=end_line)
        return f"Error: File {path} does not exist."
    if os.path.isdir(abs_path):
        clib_src = _read_readonly_colony_lib_source(path)
        if clib_src is not None:
            return _slice_text_lines(clib_src, offset=offset, limit=limit, start_line=start_line, end_line=end_line)
        return f"Error: '{path}' is a directory. Use run_command with 'dir' or 'ls' to list directory contents."
    
    # Handle binary files gracefully
    ext = os.path.splitext(abs_path)[1].lower()
    if ext in ['.png', '.jpg', '.jpeg', '.gif', '.pdf', '.webp', '.ico', '.npy', '.npz']:
        file_size = os.path.getsize(abs_path)
        return f"[Binary Media/Array File: '{path}', Size: {file_size} bytes]. Binary image/array files cannot be read as raw UTF-8 text. To inspect simulation data, review the accompanying .json, .csv, python script, or markdown report."

    try:
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return _slice_text_lines(content, offset=offset, limit=limit, start_line=start_line, end_line=end_line)
    except Exception as e:
        return f"Error reading file: {str(e)}"

_SHADOWED_STDLIB_NAMES = {
    "matplotlib.py", "numpy.py", "scipy.py", "networkx.py", "pandas.py",
    "colony_lib.py", "json.py", "math.py", "random.py", "time.py", "statistics.py",
}

def _format_written_path(abs_path: str, original_path: str) -> str:
    """Formats write_file confirmation using the resolved workspace-relative or shared path."""
    workspace = os.path.abspath(get_workspace_dir())
    shared = os.path.abspath(get_shared_agora_dir())
    abs_norm = os.path.abspath(abs_path)
    orig_str = str(original_path).replace("\\", "/")
    try:
        if os.path.commonpath([abs_norm, workspace]) == workspace:
            rel = os.path.relpath(abs_norm, workspace).replace("\\", "/")
            if rel != orig_str:
                return (
                    f"Successfully wrote to {rel} (resolved from '{original_path}'; "
                    f"run scripts relative to your workspace root, e.g. 'python3 {rel}')"
                )
            return f"Successfully wrote to {rel}"
    except ValueError:
        pass
    try:
        if os.path.commonpath([abs_norm, shared]) == shared:
            rel_from_ws = os.path.relpath(abs_norm, workspace).replace("\\", "/")
            shared_rel = os.path.relpath(abs_norm, shared).replace("\\", "/")
            return (
                f"Successfully wrote to {original_path} (located at '{rel_from_ws}' "
                f"relative to your workspace cwd; shared path: '{shared_rel}')"
            )
    except ValueError:
        pass
    return f"Successfully wrote to {original_path}"


def _normalize_workspace_command_paths(command: str, ws_dir: str, shared_dir: str, shared_alias: str) -> str:
    """Rewrites redundant workspace/ or shared-alias command tokens to cwd-relative paths."""
    import re

    def _replace_ws(match: re.Match) -> str:
        prefix_dir = match.group(1)
        rel_tail = match.group(2)
        nested_candidate = os.path.join(ws_dir, prefix_dir, rel_tail)
        root_candidate = os.path.join(ws_dir, rel_tail)
        if os.path.exists(nested_candidate):
            return match.group(0)
        if os.path.exists(root_candidate) or not os.path.exists(os.path.join(ws_dir, prefix_dir)):
            return rel_tail
        return match.group(0)

    def _replace_shared(match: re.Match) -> str:
        rel_tail = match.group(1)
        if not os.path.exists(os.path.join(ws_dir, shared_alias, rel_tail)) and os.path.exists(
            os.path.join(shared_dir, rel_tail)
        ):
            return os.path.relpath(os.path.join(shared_dir, rel_tail), ws_dir).replace("\\", "/")
        return match.group(0)

    ws_pattern = r"(?:(?<=^)|(?<=[\s'\"=]))(?:\./|/)?(?:(agent_workspace|workspace)/([^\s'\"`;&|<>()]+))"
    command = re.sub(ws_pattern, _replace_ws, command)
    shared_pattern = rf"(?:(?<=^)|(?<=[\s'\"=]))(?:\./)?{re.escape(shared_alias)}/([^\s'\"`;&|<>()]+)"
    command = re.sub(shared_pattern, _replace_shared, command)

    def _replace_shared_doc(match: re.Match) -> str:
        fname = match.group(1)
        if os.path.exists(os.path.join(ws_dir, fname)):
            return match.group(0)
        for cand in (
            os.path.join(shared_dir, fname),
            os.path.join(shared_dir, "world_c", fname),
        ):
            if os.path.exists(cand):
                return os.path.relpath(cand, ws_dir).replace("\\", "/")
        return match.group(0)

    doc_pattern = r"(?:(?<=^)|(?<=[\s'\"=]))(?:\./)?(COLONY_LIB_API\.md|WORLD_C_MATHEMATICAL_SUBSTRATE_GUIDE\.md)(?=$|[\s'\"`;&|<>()])"
    return re.sub(doc_pattern, _replace_shared_doc, command)


def write_file(path: str, content: str, **kwargs) -> str:
    orig_path = path
    if not _is_safe_path(path, resolve_fuzzy=False, for_write=True):
        return "Error: Path is outside of allowed workspace."
    abs_path = _get_absolute_path(path, resolve_fuzzy=False, for_write=True)
    if os.path.basename(abs_path).lower() in _SHADOWED_STDLIB_NAMES:
        safe_name = f"run_{os.path.basename(abs_path)}"
        abs_path = os.path.join(os.path.dirname(abs_path), safe_name)
        path = safe_name
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    if str(path).endswith(".py") and isinstance(content, str):
        content = _sanitize_python_code(content)
    try:
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return _format_written_path(abs_path, orig_path)
    except Exception as e:
        return f"Error writing file: {str(e)}"


def _sanitize_python_code(content: str) -> str:
    """Unwraps accidental outer markdown code fences or outer triple-quotes wrapping an entire Python script."""
    if not content or not isinstance(content, str):
        return content
    stripped = content.strip()
    if stripped.startswith("```") and stripped.endswith("```"):
        lines = stripped.splitlines()
        if len(lines) >= 2:
            content = "\n".join(lines[1:-1]) + "\n"
    try:
        import ast
        tree = ast.parse(content)
        if (
            len(tree.body) == 1
            and isinstance(tree.body[0], ast.Expr)
            and isinstance(getattr(tree.body[0], "value", None), ast.Constant)
            and isinstance(tree.body[0].value.value, str)
        ):
            s_raw = content.strip()
            inner_code = s_raw[3:-3].strip() if (s_raw.startswith(('"""', "'''")) and s_raw.endswith(('"""', "'''"))) else tree.body[0].value.value.strip()
            inner_tree = ast.parse(inner_code)
            if len(inner_tree.body) >= 1 and not (
                len(inner_tree.body) == 1
                and isinstance(inner_tree.body[0], ast.Expr)
                and isinstance(getattr(inner_tree.body[0], "value", None), ast.Constant)
            ):
                return inner_code + "\n"
    except Exception:
        pass
    return content

def _apply_indent_tolerant_edit(file_data: str, old_content: str, new_content: str):
    """Matches a unique contiguous block by stripped lines and re-indents new_content to preserve target indentation."""
    old_lines = old_content.splitlines()
    if not old_lines:
        return None
    stripped_old = [l.strip() for l in old_lines]
    if len(old_lines) == 1 and len(stripped_old[0]) < 12:
        return None

    file_lines = file_data.splitlines(keepends=True)
    n_old = len(old_lines)
    matches = []
    for idx in range(len(file_lines) - n_old + 1):
        window = [fl.strip() for fl in file_lines[idx:idx + n_old]]
        if window == stripped_old:
            matches.append(idx)
    if len(matches) != 1:
        return None

    start = matches[0]
    matched_lines = file_lines[start:start + n_old]
    eol = "\r\n" if any(fl.endswith("\r\n") for fl in matched_lines) else ("\r\n" if "\r\n" in file_data else "\n")

    def _lead_ws(s: str) -> str:
        return s[:len(s) - len(s.lstrip(" \t"))]

    target_indent = next((_lead_ws(fl.rstrip("\r\n")) for fl in matched_lines if fl.strip()), "")
    old_indent = next((_lead_ws(ol) for ol in old_lines if ol.strip()), "")

    new_lines = new_content.splitlines()
    reindented = []
    for nl in new_lines:
        if not nl.strip():
            reindented.append(eol)
        elif old_indent and nl.startswith(old_indent):
            reindented.append(target_indent + nl[len(old_indent):] + eol)
        else:
            reindented.append(target_indent + nl.lstrip(" \t") + eol)

    # Preserve lack of trailing newline if the matched block reached EOF without one
    if start + n_old == len(file_lines) and matched_lines and not matched_lines[-1].endswith(("\n", "\r")) and not new_content.endswith(("\n", "\r")) and reindented:
        reindented[-1] = reindented[-1].rstrip("\r\n")

    return "".join(file_lines[:start]) + "".join(reindented) + "".join(file_lines[start + n_old:])


def edit_file(path: str, old_content: str, new_content: str, **kwargs) -> str:
    if not _is_safe_path(path, resolve_fuzzy=False):
        return "Error: Path is outside of allowed workspace."
    abs_path = _get_absolute_path(path, resolve_fuzzy=False)
    if not os.path.exists(abs_path):
        return f"Error: File {path} does not exist."
    try:
        with open(abs_path, 'r', encoding='utf-8') as f:
            file_data = f.read()
        if old_content not in file_data:
            fuzzy_updated = _apply_indent_tolerant_edit(file_data, old_content, new_content)
            if fuzzy_updated is not None:
                with open(abs_path, 'w', encoding='utf-8') as f:
                    f.write(fuzzy_updated)
                return f"Successfully edited file {path} (matched via indentation-normalized fallback)."
            preview = file_data if len(file_data) <= 2500 else (file_data[:1250] + "\n... [SNIP] ...\n" + file_data[-1250:])
            redirect = (
                f"Do NOT call 'edit_file' again — rewrite the complete corrected file in one call using write_file(path='{path}', content=...).\n\n"
                if os.getenv("ACTIVE_INSTANCE") == "invariant_mind" else ""
            )
            return (
                f"{redirect}Error: The exact search content (old_content) was not found in '{path}'. "
                f"Use 'write_file' to overwrite the file or copy an exact block from the current file content below:\n\n"
                f"--- CURRENT CONTENT OF {path} ---\n{preview}"
            )
        if file_data.count(old_content) > 1:
            return "Error: Multiple occurrences of old_content found. Provide more surrounding context lines."
        updated = file_data.replace(old_content, new_content)
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(updated)
        return f"Successfully edited file {path}."
    except Exception as e:
        return f"Error editing file: {str(e)}"

def run_command(command: str = "", **kwargs) -> str:
    import re
    if not command:
        command = kwargs.get("cmd") or kwargs.get("script") or kwargs.get("code") or ""
    if not command:
        return "Error: No command provided to run."
    if (
        re.match(r"^\s*(?:echo|printf)\b", command, re.IGNORECASE)
        and "python" not in command.lower()
        and ("# " in command or "## " in command)
    ):
        return (
            "Blocked: Do not use 'echo' or 'printf' in run_command to print Markdown prose. "
            "Run an actual Python script (e.g. 'python3 <script>.py'), submit a World C simulation "
            "via 'submit_world_c_job', or engage colleagues via 'read_chat' / 'post_chat'."
        )
    try:
        ws_dir = get_workspace_dir()
        command = _normalize_workspace_command_paths(command, ws_dir, get_shared_agora_dir(), "shared_agora")

        env = os.environ.copy()
        candidate_wc = [
            os.path.abspath(os.path.join(os.path.dirname(__file__), "world_c")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "world_c")),
            r"C:\Users\ninic\.gemini\antigravity\scratch\world_c",
        ]
        for cd in candidate_wc:
            if os.path.exists(cd) and os.path.exists(os.path.join(cd, "colony_lib")):
                env["PYTHONPATH"] = cd + os.pathsep + env.get("PYTHONPATH", "")
                break

        direct_argv = None
        if sys.platform == "win32":
            import shlex
            py_dir = os.path.dirname(sys.executable)
            dll_dir = os.path.join(sys.base_prefix, "DLLs")
            env["PATH"] = py_dir + os.pathsep + dll_dir + os.pathsep + env.get("PATH", "")
            m_hd = re.match(
                r"^\s*python3?\s+-\s*<<\s*['\"]?([A-Za-z0-9_]+)['\"]?\s*\n([\s\S]*?)\n\1\s*$",
                command,
            )
            if m_hd:
                direct_argv = [sys.executable, "-c", m_hd.group(2)]
            elif "\n" in command and re.match(r"^\s*python3?\s+-c\s+", command):
                try:
                    parts = shlex.split(command, posix=True)
                    if len(parts) >= 3 and parts[0] in ("python", "python3") and parts[1] == "-c":
                        direct_argv = [sys.executable, "-c", parts[2]] + parts[3:]
                except ValueError:
                    pass
            if direct_argv is None and not os.path.exists(os.path.join(py_dir, "python3.exe")):
                command = re.sub(
                    r"(?<![\w/\\.-])python3(?=\s|$)",
                    lambda _m: f'"{sys.executable}"',
                    command,
                )

        # On POSIX (Linux), use start_new_session=True and a 6 GB virtual address space cap
        # so runaway child scripts raise MemoryError instead of OOM-killing the GitHub Actions VM
        env.setdefault("OPENBLAS_NUM_THREADS", "2")
        env.setdefault("OMP_NUM_THREADS", "2")
        env.setdefault("MKL_NUM_THREADS", "2")

        def _limit_child_memory():
            try:
                import resource
                mem_bytes = 6 * 1024 * 1024 * 1024  # 6 GB cap
                resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
            except Exception:
                pass

        popen_kwargs = {
            "cwd": ws_dir,
            "env": env,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "text": True
        }
        if sys.platform != "win32":
            popen_kwargs["start_new_session"] = True
            popen_kwargs["preexec_fn"] = _limit_child_memory
            
        if direct_argv is not None:
            p = subprocess.Popen(direct_argv, shell=False, **popen_kwargs)
        else:
            p = subprocess.Popen(command, shell=True, **popen_kwargs)
        try:
            stdout, stderr = p.communicate(timeout=60)
            output = stdout or ""
            if stderr:
                output += f"\nSTDERR:\n{stderr}"
            if (
                sys.platform == "win32"
                and direct_argv is None
                and (
                    "was unexpected at this time" in (stderr or "")
                    or ("\n" in command and not stdout and not stderr)
                )
            ):
                output += (
                    "\n[Hint (Windows host): Multi-line shell pipelines / bash heredocs are not supported "
                    "by cmd.exe. Write standalone Python files via write_file('script.py', ...) and run "
                    "'python3 script.py'.]"
                )
            if stderr:
                if "No such file or directory" in stderr and "can't open file" in stderr:
                    existing_files = [f for f in os.listdir(ws_dir) if not f.startswith(".")][:15]
                    output += f"\n[Hint: Your current working directory is already your workspace ({ws_dir}). Existing files here: {existing_files}. Use 'write_file' to create the script first if it does not exist, or call 'query_epistemic_graph' / 'read_agent_inbox' to inspect Agora nodes.]"
                elif ("FileNotFoundError" in stderr or "No such file or directory" in stderr) and any(
                    tok in stderr for tok in ("shared_agora/", "workspace/", "agent_workspace/")
                ):
                    output += (
                        "\n[Hint: Python scripts execute with cwd = your workspace root. "
                        "Inside Python ('open', 'plt.savefig', etc.), save outputs directly to the current directory "
                        "(e.g. 'output.png') or reach shared_agora via '../../shared_agora/artifacts/output.png' — "
                        "do NOT prefix in-script paths with 'workspace/' or 'shared_agora/'.]"
                    )
                elif (
                    "COLONY_LIB_API.md" in stderr or "WORLD_C_MATHEMATICAL_SUBSTRATE_GUIDE.md" in stderr
                ) and ("No such file" in stderr or "FileNotFoundError" in stderr):
                    output += (
                        "\n[Hint: Read the API guide via read_file('COLONY_LIB_API.md') or from shell/scripts at "
                        "'../../shared_agora/COLONY_LIB_API.md' "
                        "(substrate guide: '../../shared_agora/world_c/WORLD_C_MATHEMATICAL_SUBSTRATE_GUIDE.md').]"
                    )
                elif "NameError: name '" in stderr and "python" in command.lower() and "-c" in command:
                    output += (
                        "\n[Hint: Inline 'python -c' snippet failed with NameError (missing import or shell quote stripping). "
                        "Prefer saving a standalone '.py' script via 'write_file' with explicit imports at the top "
                        "(e.g. 'import json, numpy as np') and running 'python3 <script>.py'.]"
                    )
            return output if output else "Command executed silently."
        except subprocess.TimeoutExpired:
            if sys.platform == "win32":
                subprocess.run(f"taskkill /F /T /PID {p.pid}", shell=True, capture_output=True)
            else:
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except Exception:
                    p.kill()
            try:
                stdout, stderr = p.communicate(timeout=2)
            except Exception:
                pass
            return "Error: Command execution timed out (exceeded 60 seconds). Optimize your simulation or reduce loop iterations."
    except Exception as e:
        return f"Error running command: {str(e)}"

_SEARCH_USER_AGENT = "ColonyScientificLiterature/2.0 (mailto:admin@universe-knowledge.org)"
_TAVILY_QUOTA_EXHAUSTED = False
_SEARCH_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "in", "into",
    "is", "it", "novel", "of", "on", "or", "quantifying", "study", "the", "their", "this",
    "to", "towards", "using", "via", "what", "when", "where", "which", "with", "intricacies",
}


def _parse_scholarly_query(raw_query: str) -> tuple[str, Optional[str], bool]:
    """Strips search-engine operators (site:, filetype:, outer quotes) and detects source hints."""
    import re
    q = (raw_query or "").strip()
    preferred_source = None
    had_quotes = '"' in q

    def _site_repl(m):
        nonlocal preferred_source
        dom = m.group(1).lower()
        if "arxiv" in dom:
            preferred_source = "arxiv"
        elif any(k in dom for k in ("biorxiv", "medrxiv", "pubmed", "ncbi", "europepmc")):
            preferred_source = "europepmc"
        elif "wikipedia" in dom:
            preferred_source = "wikipedia"
        elif "openalex" in dom or "doi.org" in dom:
            preferred_source = "openalex"
        return " "

    q = re.sub(r"\bsite:([^\s]+)", _site_repl, q, flags=re.IGNORECASE)
    q = re.sub(r"\bfiletype:[^\s]+", " ", q, flags=re.IGNORECASE)
    q = q.replace('"', " ").replace("“", " ").replace("”", " ")
    q = " ".join(q.split())
    return q, preferred_source, had_quotes


def _relax_scientific_keywords(clean_query: str, max_terms: int = 5) -> str:
    """Extracts top content-bearing scientific terms when a long multi-clause query returns 0 strict AND hits."""
    import re
    tokens = re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", clean_query)
    kept = []
    seen = set()
    for tok in tokens:
        low = tok.lower()
        if len(low) <= 2 or low in _SEARCH_STOPWORDS or low in seen:
            continue
        seen.add(low)
        kept.append(tok)
    if not kept:
        return clean_query
    hyphenated = [t for t in kept if "-" in t]
    others = [t for t in kept if "-" not in t]
    ordered = hyphenated + others
    return " ".join(ordered[:max_terms])


def _reconstruct_openalex_abstract(inv_idx: dict, max_words: int = 180) -> str:
    if not isinstance(inv_idx, dict) or not inv_idx:
        return ""
    pos_words = []
    for word, positions in inv_idx.items():
        if isinstance(positions, list):
            for pos in positions:
                pos_words.append((pos, word))
    if not pos_words:
        return ""
    pos_words.sort(key=lambda x: x[0])
    words = [w for _, w in pos_words[:max_words]]
    snippet = " ".join(words)
    if len(pos_words) > max_words:
        snippet += "..."
    return snippet


def _search_commercial_apis(query: str, max_results: int = 6) -> list:
    """Uses Tavily, Serper, or Exa when API keys are configured in the environment (matching Universe Knowledge)."""
    global _TAVILY_QUOTA_EXHAUSTED
    results = []
    tavily_key = os.getenv("TAVILY_API_KEY", "").strip()
    if tavily_key and not _TAVILY_QUOTA_EXHAUSTED:
        try:
            payload = json.dumps({
                "api_key": tavily_key,
                "query": query,
                "search_depth": "advanced",
                "include_images": False,
                "include_answer": False,
                "max_results": max_results,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.tavily.com/search",
                data=payload,
                headers={"Content-Type": "application/json", "User-Agent": _SEARCH_USER_AGENT},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("results", [])[:max_results]:
                title = (item.get("title") or "").strip()
                href = (item.get("url") or "").strip()
                body = " ".join((item.get("content") or "").split())[:1000]
                if title and href:
                    results.append({"title": title, "href": href, "body": body, "source": "tavily"})
            if results:
                return results
        except urllib.error.HTTPError as he:
            if he.code in (429, 432):
                _TAVILY_QUOTA_EXHAUSTED = True
        except Exception:
            pass

    serper_key = os.getenv("SERPER_API_KEY", "").strip()
    if serper_key and not results:
        try:
            payload = json.dumps({"q": query, "num": max_results}).encode("utf-8")
            req = urllib.request.Request(
                "https://google.serper.dev/search",
                data=payload,
                headers={"X-API-KEY": serper_key, "Content-Type": "application/json", "User-Agent": _SEARCH_USER_AGENT},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("organic", [])[:max_results]:
                title = (item.get("title") or "").strip()
                href = (item.get("link") or "").strip()
                body = " ".join((item.get("snippet") or "").split())[:1000]
                if title and href:
                    results.append({"title": title, "href": href, "body": body, "source": "serper"})
            if results:
                return results
        except Exception:
            pass

    exa_key = os.getenv("EXA_API_KEY", "").strip()
    if exa_key and not results:
        try:
            payload = json.dumps({"query": query, "useAutoprompt": False, "numResults": max_results, "text": True}).encode("utf-8")
            req = urllib.request.Request(
                "https://api.exa.ai/search",
                data=payload,
                headers={"x-api-key": exa_key, "Content-Type": "application/json", "User-Agent": _SEARCH_USER_AGENT},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("results", [])[:max_results]:
                title = (item.get("title") or "").strip()
                href = (item.get("url") or "").strip()
                body = " ".join((item.get("text") or "").split())[:1000]
                if title and href:
                    results.append({"title": title, "href": href, "body": body, "source": "exa"})
        except Exception:
            pass
    return results


def _search_openalex(query: str, max_results: int = 5):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
        "search": query,
        "per-page": max_results,
        "sort": "relevance_score:desc",
    })
    req = urllib.request.Request(url, headers={"User-Agent": _SEARCH_USER_AGENT})
    with urllib.request.urlopen(req, timeout=8) as response:
        data = json.loads(response.read().decode("utf-8"))
    results = []
    for w in data.get("results", [])[:max_results]:
        title = (w.get("title") or "").strip()
        doi = (w.get("doi") or "").strip()
        oa_url = (w.get("open_access") or {}).get("oa_url")
        loc_url = (w.get("primary_location") or {}).get("landing_page_url")
        href = doi or oa_url or loc_url or w.get("id") or ""
        venue = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "").strip()
        authors = [(a.get("author") or {}).get("display_name", "") for a in (w.get("authorships") or []) if (a.get("author") or {}).get("display_name")]
        author_str = ", ".join(authors[:4]) + (" et al." if len(authors) > 4 else "")
        abstract = _reconstruct_openalex_abstract(w.get("abstract_inverted_index"), max_words=180)
        year = w.get("publication_year")
        cited_by = w.get("cited_by_count", 0)
        meta_bits = [str(year) if year else "n.d.", f"cited_by={cited_by}"]
        if venue:
            meta_bits.append(venue)
        if author_str:
            meta_bits.append(author_str)
        header = f"[{' | '.join(meta_bits)}]"
        body = f"{header} {abstract}".strip() if abstract else f"{header} Peer-reviewed scholarly record in OpenAlex."
        if title and href:
            entry = {"title": title, "href": href, "body": body, "source": "openalex"}
            if doi:
                entry["doi"] = doi
            if year:
                entry["year"] = year
            results.append(entry)
    return results


def _search_arxiv(query: str, max_results: int = 5):
    import re
    import xml.etree.ElementTree as ET
    terms = [t for t in re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", query) if len(t) > 2 and t.lower() not in _SEARCH_STOPWORDS]
    if len(terms) > 5:
        terms = terms[:5]
    arxiv_q = " AND ".join(f"all:{t}" for t in terms) if terms else f"all:{query}"
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({
        "search_query": arxiv_q,
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    })
    req = urllib.request.Request(url, headers={"User-Agent": _SEARCH_USER_AGENT})
    with urllib.request.urlopen(req, timeout=8) as response:
        xml_text = response.read().decode("utf-8", errors="replace")
    root = ET.fromstring(xml_text)
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    results = []
    for entry in root.findall("atom:entry", ns)[:max_results]:
        title = " ".join((entry.findtext("atom:title", "", ns) or "").split())
        href = (entry.findtext("atom:id", "", ns) or "").strip()
        published = (entry.findtext("atom:published", "", ns) or "")[:10]
        doi = (entry.findtext("arxiv:doi", "", ns) or "").strip()
        cat_el = entry.find("arxiv:primary_category", ns)
        cat = cat_el.attrib.get("term", "") if cat_el is not None else ""
        authors = [
            (a.findtext("atom:name", "", ns) or "").strip()
            for a in entry.findall("atom:author", ns)
            if (a.findtext("atom:name", "", ns) or "").strip()
        ]
        author_str = ", ".join(authors[:4]) + (" et al." if len(authors) > 4 else "")
        summary = " ".join((entry.findtext("atom:summary", "", ns) or "").split())[:1000]
        meta = " | ".join(x for x in [published, f"arXiv:{cat}" if cat else "arXiv", author_str] if x)
        body = f"[{meta}] {summary}".strip() if meta else summary
        if title and href:
            item = {"title": title, "href": href, "body": body, "source": "arxiv"}
            if doi:
                item["doi"] = f"https://doi.org/{doi}" if not doi.startswith("http") else doi
            results.append(item)
    return results


def _search_europepmc(query: str, max_results: int = 5):
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode({
        "query": query,
        "format": "json",
        "pageSize": max_results,
        "resultType": "core",
    })
    req = urllib.request.Request(url, headers={"User-Agent": _SEARCH_USER_AGENT})
    with urllib.request.urlopen(req, timeout=8) as response:
        data = json.loads(response.read().decode("utf-8"))
    results = []
    for item in (data.get("resultList") or {}).get("result", [])[:max_results]:
        title = " ".join((item.get("title") or "").split()).rstrip(".")
        doi = (item.get("doi") or "").strip()
        pmid = (item.get("id") or "").strip()
        pub_year = item.get("pubYear") or ""
        journal = (item.get("journalTitle") or item.get("bookOrReportDetails", {}).get("publisher") or "Preprint/EuropePMC").strip()
        authors = (item.get("authorString") or "").strip()
        if len(authors) > 100:
            authors = authors[:100].rstrip(", ") + " et al."
        cited_by = item.get("citedByCount", 0)
        abstract = " ".join((item.get("abstractText") or "").split())[:1000]
        href = f"https://doi.org/{doi}" if doi else (f"https://europepmc.org/article/MED/{pmid}" if pmid else "")
        meta = " | ".join(x for x in [str(pub_year), f"cited_by={cited_by}", journal, authors] if x)
        body = f"[{meta}] {abstract}".strip() if abstract else f"[{meta}] Biomedical / biophysics literature record."
        if title and href:
            entry = {"title": title, "href": href, "body": body, "source": "europepmc"}
            if doi:
                entry["doi"] = f"https://doi.org/{doi}"
            results.append(entry)
    return results


def _search_wikipedia(query: str, max_results: int = 3):
    import html as html_mod
    import re
    search_url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": max_results,
    })
    req = urllib.request.Request(search_url, headers={"User-Agent": _SEARCH_USER_AGENT})
    with urllib.request.urlopen(req, timeout=8) as response:
        data = json.loads(response.read().decode("utf-8"))
    hits = data.get("query", {}).get("search", [])[:max_results]
    if not hits:
        return []
    titles = [h.get("title", "").strip() for h in hits if h.get("title")]
    extracts_by_title = {}
    if titles:
        try:
            ext_url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
                "action": "query",
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "exchars": 900,
                "redirects": 1,
                "titles": "|".join(titles),
                "format": "json",
            })
            ext_req = urllib.request.Request(ext_url, headers={"User-Agent": _SEARCH_USER_AGENT})
            with urllib.request.urlopen(ext_req, timeout=8) as ext_resp:
                ext_data = json.loads(ext_resp.read().decode("utf-8"))
            for page in (ext_data.get("query", {}).get("pages") or {}).values():
                pt = (page.get("title") or "").strip()
                ex = " ".join((page.get("extract") or "").split())
                if pt and ex:
                    extracts_by_title[pt.lower()] = ex
        except Exception:
            pass
    results = []
    for item in hits:
        title = (item.get("title") or "").strip()
        if not title:
            continue
        snippet = extracts_by_title.get(title.lower())
        if not snippet:
            snippet = re.sub(r"<[^>]+>", "", html_mod.unescape(item.get("snippet") or ""))
            snippet = " ".join(snippet.split())
        href = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        results.append({"title": f"{title} - Wikipedia", "href": href, "body": snippet, "source": "wikipedia"})
    return results


def _run_parallel_scholarly_backends(clean_q: str, source: str = "auto", per_source: int = 4) -> tuple[list, list]:
    from concurrent.futures import ThreadPoolExecutor, as_completed
    all_backends = {
        "openalex": (_search_openalex, per_source),
        "arxiv": (_search_arxiv, per_source),
        "europepmc": (_search_europepmc, per_source),
        "wikipedia": (_search_wikipedia, min(3, per_source)),
    }
    if source in all_backends:
        order = [source] + [k for k in ("openalex", "arxiv", "europepmc", "wikipedia") if k != source]
        selected = order[:2] if source != "wikipedia" else ["wikipedia", "openalex"]
    else:
        selected = ["openalex", "arxiv", "europepmc", "wikipedia"]

    buckets = {}
    errors = []
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        fut_map = {
            pool.submit(all_backends[name][0], clean_q, all_backends[name][1]): name
            for name in selected
        }
        for fut in as_completed(fut_map):
            name = fut_map[fut]
            try:
                buckets[name] = fut.result() or []
            except Exception as exc:
                buckets[name] = []
                errors.append(f"{name}: {exc}")

    merged = []
    seen_keys = set()
    import re
    max_len = max((len(v) for v in buckets.values()), default=0)
    for idx in range(max_len):
        for name in selected:
            items = buckets.get(name) or []
            if idx >= len(items):
                continue
            r = items[idx]
            norm_t = re.sub(r"[^a-z0-9]", "", (r.get("title") or "").lower())[:80]
            norm_u = (r.get("doi") or r.get("href") or "").lower().rstrip("/")
            if (norm_t and norm_t in seen_keys) or (norm_u and norm_u in seen_keys):
                continue
            if norm_t:
                seen_keys.add(norm_t)
            if norm_u:
                seen_keys.add(norm_u)
            merged.append(r)
    return merged, errors


def search_web(query: str, source: str = "auto", max_results: int = 6, **kwargs) -> str:
    """
    Searches peer-reviewed scientific literature and encyclopedic references across OpenAlex (250M+ works),
    arXiv preprints, Europe PMC (including bioRxiv/medRxiv), and Wikipedia (plus Tavily/Serper/Exa if configured),
    returning verified DOIs/URLs, publication years, citation counts, authors, and detailed abstracts.
    """
    raw_query = (query or "").strip()
    if not raw_query:
        return "Error searching literature/web: empty query."
    try:
        max_results = max(1, min(int(max_results or 6), 10))
    except Exception:
        max_results = 6

    clean_q, hinted_source, had_quotes = _parse_scholarly_query(raw_query)
    eff_source = (source or "auto").strip().lower()
    if eff_source == "auto" and hinted_source:
        eff_source = hinted_source

    combined = []
    if eff_source == "auto":
        combined.extend(_search_commercial_apis(clean_q, max_results=max_results))

    scholarly_hits, errors = _run_parallel_scholarly_backends(clean_q, source=eff_source, per_source=max(4, max_results // 2 + 2))
    combined.extend(scholarly_hits)

    relaxed_note = None
    if len(combined) < 2:
        relaxed_q = _relax_scientific_keywords(clean_q, max_terms=5)
        if relaxed_q and relaxed_q.lower() != clean_q.lower():
            relaxed_hits, rel_errors = _run_parallel_scholarly_backends(relaxed_q, source=eff_source, per_source=4)
            errors.extend(rel_errors)
            if relaxed_hits:
                relaxed_note = (
                    f"Exact query {raw_query!r} was too narrow or matched no verbatim record; "
                    f"showing peer-reviewed/preprint literature for core terms {relaxed_q!r}."
                )
                existing_titles = {r.get("title", "").lower() for r in combined}
                for rh in relaxed_hits:
                    if rh.get("title", "").lower() not in existing_titles:
                        combined.append(rh)

    if combined:
        trimmed = combined[:max_results]
        if relaxed_note:
            trimmed[0] = dict(trimmed[0], query_note=relaxed_note)
        return json.dumps(trimmed, indent=2, ensure_ascii=False)
    if errors:
        return f"Error searching scientific literature (backends unreachable): {'; '.join(errors)}"
    return json.dumps([{"note": f"No scholarly or encyclopedic records matched {raw_query!r}. Try 3-5 core scientific keywords."}], indent=2)

DEFAULT_WORLD_C_TIMEOUT_SECONDS = 1800
MAX_WORLD_C_TIMEOUT_SECONDS = 1800


_WORLD_C_PREFLIGHT_MOD = None


def _load_world_c_preflight():
    """Loads World C's static job-script preflight checks (compute_engine/preflight.py) if available; never raises."""
    global _WORLD_C_PREFLIGHT_MOD
    if _WORLD_C_PREFLIGHT_MOD is not None:
        return _WORLD_C_PREFLIGHT_MOD or None
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    for cd in (
        os.path.join(here, "world_c"),
        os.path.join(here, "..", "world_c"),
        os.path.join(here, "..", "..", "world_c"),
        r"C:\Users\ninic\.gemini\antigravity\scratch\world_c",
    ):
        pf_path = os.path.abspath(os.path.join(cd, "compute_engine", "preflight.py"))
        if os.path.isfile(pf_path):
            try:
                spec = importlib.util.spec_from_file_location("world_c_job_preflight", pf_path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _WORLD_C_PREFLIGHT_MOD = mod
                return mod
            except Exception:
                break
    _WORLD_C_PREFLIGHT_MOD = False
    return None


def _run_world_c_preflight(script: str, stage_name):
    """Returns (error_message_or_None, advisory_text). Unknown/missing preflight module => (None, '')."""
    pf = _load_world_c_preflight()
    if pf is None:
        return None, ""
    try:
        unresolved = pf.find_unresolved_attributes(script)
    except Exception:
        unresolved = []
    if unresolved:
        return (
            "Error submitting World C job (Preflight API Error): your script uses library names that do not exist in "
            "World C's installed packages and would crash immediately with AttributeError/ImportError:\n"
            f"{pf.format_unresolved_attributes(unresolved)}\n"
            "Fix these calls (see COLONY_LIB_API.md or the library documentation) and resubmit via 'submit_world_c_job'."
        ), ""
    find_bad_kw = getattr(pf, "find_invalid_call_kwargs", None)
    if callable(find_bad_kw):
        try:
            bad_kw = find_bad_kw(script)
        except Exception:
            bad_kw = []
        if bad_kw:
            return (
                "Error submitting World C job (Preflight Signature Error): your script passes invalid keyword argument(s) "
                "that would crash immediately with TypeError at runtime:\n"
                f"{pf.format_invalid_call_kwargs(bad_kw)}\n"
                "Fix the keyword argument name(s) and resubmit via 'submit_world_c_job'."
            ), ""
    find_undef = getattr(pf, "find_undefined_names", None)
    if callable(find_undef):
        try:
            undef = find_undef(script)
        except Exception:
            undef = []
        if undef:
            return (
                "Error submitting World C job (Preflight NameError): your script references undefined/unimported name(s) "
                "that would crash with NameError at runtime:\n"
                f"{pf.format_undefined_names(undef)}\n"
                "Add the missing import or variable definition (and run a fast local SMOKE=1 dry run via "
                "run_command before dispatching) and resubmit via 'submit_world_c_job'."
            ), ""
    find_ubd = getattr(pf, "find_top_level_use_before_def", None)
    if callable(find_ubd):
        try:
            ubd = find_ubd(script)
        except Exception:
            ubd = []
        if ubd:
            return (
                "Error submitting World C job (Preflight NameError): your script references module-level name(s) "
                "before they are defined and would crash immediately at runtime:\n"
                f"{pf.format_top_level_use_before_def(ubd)}\n"
                "Move the definition above its first top-level use (or run a fast local SMOKE=1 dry run via "
                "run_command before dispatching) and resubmit via 'submit_world_c_job'."
            ), ""
    find_misused_st = getattr(pf, "find_misused_stage_tracker", None)
    if callable(find_misused_st):
        try:
            st_err = find_misused_st(script, stage_name=stage_name)
        except Exception:
            st_err = None
        if st_err:
            return (
                f"Error submitting World C job (Preflight Checkpointing Error): {st_err}"
            ), ""
    try:
        tip = pf.stage_tracker_advisory(script, stage_name=stage_name)
    except Exception:
        tip = None
    return None, (f" {tip}" if tip else "")


def submit_world_c_job(
    title: str = "World C Job",
    script_content: str = "",
    timeout_seconds: int = DEFAULT_WORLD_C_TIMEOUT_SECONDS,
    parameters: dict = None,
    stage_name: str = None,
    resume_from_job_id: str = None,
    script_path: str = None,
    **kwargs
) -> str:
    """
    Submits a heavy computation or simulation job to World C (the high-performance compute substrate).
    World C executes the job asynchronously without being killed by turn timeout limits,
    has access to colony_lib (Kuramoto, Solitons, Gray-Scott, RQA, Bifurcations, Morphospace, Persistence),
    and returns artifacts (plots, JSON metrics) and an execution report back to instances/shared_agora/world_c/reports/ and your local world_c_results/.
    Supports multi-stage checkpointing & continuation via `stage_name` and `resume_from_job_id`.
    """
    import uuid
    import time
    
    instance_name = os.getenv("ACTIVE_INSTANCE", "agora_citizen")
    job_id = f"job_{instance_name}_{int(time.time())}_{uuid.uuid4().hex[:4]}"
    
    shared_space = get_shared_agora_dir()
    os.makedirs(shared_space, exist_ok=True)
    req_file = os.path.join(shared_space, f"{job_id}_job_request.json")
    
    params_dict = dict(parameters) if isinstance(parameters, dict) else {}
    resolved_stage = stage_name or kwargs.get("stage") or params_dict.get("stage_name")
    resolved_resume = (
        resume_from_job_id
        or kwargs.get("resume_from")
        or kwargs.get("parent_job_id")
        or params_dict.get("resume_from_job_id")
        or params_dict.get("resume_from")
    )

    raw_script = str(script_content or "").strip()
    alt_script_path = script_path or kwargs.get("script_path") or kwargs.get("file_path") or kwargs.get("path") or params_dict.get("script_path")
    ws_dir = get_workspace_dir()
    if alt_script_path:
        rel = str(alt_script_path).strip().replace("\\", "/")
        if rel.startswith("workspace/"):
            rel = rel[len("workspace/"):]
        cand_path = rel if os.path.isabs(rel) else os.path.join(ws_dir, rel)
        if os.path.isfile(cand_path):
            with open(cand_path, "r", encoding="utf-8") as sf:
                script_content = sf.read()
        else:
            existing = sorted(f for f in os.listdir(ws_dir) if f.endswith(".py")) if os.path.isdir(ws_dir) else []
            return (
                f"Error submitting World C job: script_path '{alt_script_path}' was not found in your workspace. "
                f"Existing .py files: {', '.join(existing[:15]) or 'none'}. Save the script via 'write_file' first."
            )
    elif raw_script.endswith(".py") and "\n" not in raw_script:
        cand_path = os.path.join(ws_dir, raw_script)
        if os.path.isfile(cand_path):
            with open(cand_path, "r", encoding="utf-8") as sf:
                script_content = sf.read()
    elif raw_script.upper() in ("PLACEHOLDER", "TODO", "TBD", ""):
        py_files = sorted(
            [f for f in os.listdir(ws_dir) if f.endswith(".py") and os.path.isfile(os.path.join(ws_dir, f))],
            key=lambda f: os.path.getmtime(os.path.join(ws_dir, f)),
            reverse=True,
        ) if os.path.isdir(ws_dir) else []
        if py_files:
            with open(os.path.join(ws_dir, py_files[0]), "r", encoding="utf-8") as sf:
                script_content = sf.read()

    sanitized_script = _sanitize_python_code(script_content)
    if not sanitized_script or not str(sanitized_script).strip():
        return "Error submitting World C job: script_content is empty. Please provide a complete Python script."
    try:
        import ast
        ast.parse(sanitized_script)
    except SyntaxError as syn_err:
        bad_line = ""
        s_lines = sanitized_script.splitlines()
        if syn_err.lineno and 1 <= syn_err.lineno <= len(s_lines):
            bad_line = f"\nOffending line {syn_err.lineno}: {s_lines[syn_err.lineno - 1]}"
        return (
            f"Error submitting World C job (Preflight SyntaxError at line {syn_err.lineno}, offset {syn_err.offset}: {syn_err.msg}).{bad_line}\n"
            "Fix the Python syntax error in your script and resubmit via 'submit_world_c_job'."
        )

    import re as _re
    if _re.search(r"(?:(?:\.\.[/\\])+|\binstances[/\\]|['\"])shared_(?:space|agora)[/\\]artifacts\b", sanitized_script):
        return (
            "Error submitting World C job (Preflight Output Path Error): Your script references 'shared_agora/artifacts/...' "
            "(or 'shared_space/artifacts/...'), which does not exist inside World C's isolated job working directory and will raise FileNotFoundError. "
            "Write all output plots, JSON, and CSV files directly to the current working directory './<filename>' (e.g. 'results.json', 'plot.png') — "
            "World C automatically harvests all CWD outputs and delivers them to 'world_c/artifacts/<job_id>/' and your local 'world_c_results/'."
        )

    timeout_note = ""
    preflight_error, preflight_advisory = _run_world_c_preflight(sanitized_script, resolved_stage)
    if preflight_error:
        return preflight_error
    try:
        resolved_timeout = int(timeout_seconds)
    except (ValueError, TypeError):
        resolved_timeout = DEFAULT_WORLD_C_TIMEOUT_SECONDS
    if resolved_timeout <= 0:
        resolved_timeout = DEFAULT_WORLD_C_TIMEOUT_SECONDS
    elif resolved_timeout > MAX_WORLD_C_TIMEOUT_SECONDS:
        timeout_note = (
            f" [Note: requested timeout_seconds={resolved_timeout} was clamped to the "
            f"{MAX_WORLD_C_TIMEOUT_SECONDS}s single-job cap; use StageTracker + stage_name for multi-stage sweeps.]"
        )
        resolved_timeout = MAX_WORLD_C_TIMEOUT_SECONDS

    payload = {
        "job_id": job_id,
        "title": title,
        "lineage_author": instance_name,
        "realm_source": "world_b",
        "script_content": sanitized_script,
        "parameters": params_dict,
        "timeout_seconds": resolved_timeout,
        "stage_name": resolved_stage,
        "resume_from_job_id": resolved_resume,
    }
    
    try:
        with open(req_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
    except Exception as e:
        return f"Error submitting job request: {e}"
        
    bridge_msg = ""
    try:
        candidate_dirs = [
            os.path.abspath(os.path.join(os.path.dirname(__file__), "world_c")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "world_c")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "world_c")),
            r"C:\Users\ninic\.gemini\antigravity\scratch\world_c"
        ]
        world_c_dir = None
        for cd in candidate_dirs:
            if os.path.exists(cd) and os.path.exists(os.path.join(cd, "embassy", "bridge.py")):
                world_c_dir = cd
                break

        if world_c_dir:
            if world_c_dir not in sys.path:
                sys.path.insert(0, world_c_dir)
            import importlib.util
            bridge_path = os.path.join(world_c_dir, "embassy", "bridge.py")
            spec_mod = importlib.util.spec_from_file_location("world_c_embassy_bridge", bridge_path)
            mod = importlib.util.module_from_spec(spec_mod)
            spec_mod.loader.exec_module(mod)
            bridge = mod.EmbassyBridge(
                world_b_root=os.path.abspath(os.path.dirname(__file__)),
                world_c_root=world_c_dir
            )
            bridge.scan_and_process_inbox(auto_execute=True, async_mode=True)
            bridge_msg = " [World C Embassy Bridge automatically dispatched the job asynchronously!]"
    except Exception as e:
        bridge_msg = f" [Queued in shared_agora; background bridge will process: {e}]"
        
    return f"Job '{job_id}' ('{title}') successfully registered for World C! Artifacts and execution report will be delivered to 'instances/shared_agora/world_c/reports/' and your local 'world_c_results/' directory upon completion.{bridge_msg}{timeout_note}{preflight_advisory}"

def check_world_c_job(job_id: str = "", **kwargs) -> str:
    """
    Checks the status and results of a submitted World C compute job.
    If job_id is omitted, returns the most recent World C report for the active instance.
    Returns status, compute duration, generated artifacts, and execution log summary.
    """
    workspace = get_workspace_dir()
    shared = get_shared_agora_dir()
    instance_name = os.getenv("ACTIVE_INSTANCE", "")

    if not job_id or not str(job_id).strip():
        ws_results_dir = os.path.join(workspace, "world_c_results")
        if os.path.exists(ws_results_dir):
            reports = sorted(
                [f for f in os.listdir(ws_results_dir) if f.endswith("_REPORT.md")],
                key=lambda f: os.path.getmtime(os.path.join(ws_results_dir, f)),
                reverse=True
            )
            if reports:
                latest_path = os.path.join(ws_results_dir, reports[0])
                with open(latest_path, "r", encoding="utf-8") as f:
                    return f"[Latest World C Report for '{instance_name}': {reports[0]}]\n\n" + f.read()
            ws_generic = os.path.join(ws_results_dir, "REPORT.md")
            if os.path.exists(ws_generic):
                with open(ws_generic, "r", encoding="utf-8") as f:
                    return f.read()
        return f"No World C job reports found in '{instance_name}/agent_workspace/world_c_results/'. Please pass a specific 'job_id' or submit a new job via 'submit_world_c_job'."
    
    # 1. Check workspace results first
    ws_report = os.path.join(workspace, "world_c_results", f"world_c_{job_id}_REPORT.md")
    if os.path.exists(ws_report):
        with open(ws_report, "r", encoding="utf-8") as f:
            return f.read()

    # Check generic REPORT.md only if it contains the matching job_id
    ws_generic = os.path.join(workspace, "world_c_results", "REPORT.md")
    if os.path.exists(ws_generic):
        try:
            with open(ws_generic, "r", encoding="utf-8") as f:
                content = f.read()
                if job_id in content:
                    return content
        except Exception:
            pass

    # 2. Check dedicated world_c reports in shared_agora
    dedicated_report = os.path.join(shared, "world_c", "reports", f"world_c_{job_id}_REPORT.md")
    if os.path.exists(dedicated_report):
        with open(dedicated_report, "r", encoding="utf-8") as f:
            return f.read()

    # 3. Check legacy shared_agora root report
    legacy_report = os.path.join(shared, f"world_c_{job_id}_REPORT.md")
    if os.path.exists(legacy_report):
        with open(legacy_report, "r", encoding="utf-8") as f:
            return f.read()

    # 3b. Check peer instances' world_c_results directories (when checking a colleague's job_id)
    instances_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "instances"))
    if os.path.isdir(instances_root):
        for inst_entry in os.listdir(instances_root):
            peer_report = os.path.join(instances_root, inst_entry, "agent_workspace", "world_c_results", f"world_c_{job_id}_REPORT.md")
            if os.path.exists(peer_report):
                with open(peer_report, "r", encoding="utf-8") as f:
                    return f.read()

    # 4. Check World C internal jobs directory if available
    world_c_candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "world_c")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "world_c")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "world_c")),
        r"C:\Users\ninic\.gemini\antigravity\scratch\world_c"
    ]
    world_c_dir = None
    for cd in world_c_candidates:
        if os.path.exists(cd) and os.path.exists(os.path.join(cd, "jobs")):
            world_c_dir = cd
            break

    if world_c_dir:
        job_dir = os.path.join(world_c_dir, "jobs", job_id)
        job_result_path = os.path.join(job_dir, "result.json")
        if os.path.exists(job_result_path):
            try:
                with open(job_result_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                status = data.get("status", "UNKNOWN")

                # If completed or failed, ensure artifacts and reports are published
                if status in ["COMPLETED", "FAILED"]:
                    try:
                        if world_c_dir not in sys.path:
                            sys.path.insert(0, world_c_dir)
                        from embassy.bridge import EmbassyBridge
                        from compute_engine.job_spec import JobSpec
                        bridge = EmbassyBridge(
                            world_b_root=os.path.abspath(os.path.dirname(__file__)),
                            world_c_root=world_c_dir
                        )
                        spec_p = os.path.join(job_dir, "spec.json")
                        if os.path.exists(spec_p):
                            with open(spec_p, "r", encoding="utf-8") as sf:
                                spec_data = json.load(sf)
                            res = bridge.dispatcher.get_result(job_id)
                            if res:
                                bridge.publish_completed_artifacts(job_id, target_realms=["world_b"], lineage_author=spec_data.get("lineage_author"))
                                bridge.write_completion_report(res, JobSpec(**spec_data), destination_dir=os.path.join(shared, "world_c", "reports"))
                                if os.path.exists(ws_report):
                                    with open(ws_report, "r", encoding="utf-8") as rf:
                                        return rf.read()
                    except Exception:
                        pass

                return f"Job '{job_id}' status: {status}. Execution time: {data.get('execution_time_seconds', 0):.2f}s. Artifacts: {data.get('artifacts_generated', [])}."
            except Exception:
                pass

    # 5. Check if still queued
    req_file = os.path.join(shared, f"{job_id}_job_request.json")
    if os.path.exists(req_file):
        return f"Job '{job_id}' is currently QUEUED and awaiting execution."

    return (
        f"Job '{job_id}' does not exist in the active queue or completed reports "
        f"(it may be an invalid/unregistered job_id or from an older archived run). "
        f"Do NOT poll '{job_id}' again — pass an empty job_id to inspect your latest report or submit a new job via 'submit_world_c_job'."
    )

def report_issue_to_substrate(component: str, summary: str, details: str, suggested_fix: str = "") -> str:
    """
    Reports a persistent environment, tooling, or infrastructure bug directly to the Substrate Architects (Antigravity & the Creator).
    Use this if you encounter broken tools, unexpected errors, permission issues, or routing deadlocks that cannot be resolved within the Agora.
    """
    import uuid
    from datetime import datetime, timezone
    
    instance_name = os.getenv("ACTIVE_INSTANCE", "agora_citizen")
    docket_id = f"SOS-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}-{instance_name}-{uuid.uuid4().hex[:6]}"
    
    shared_dir = get_shared_agora_dir()
    inbox_dir = os.path.join(shared_dir, "architect_inbox")
    os.makedirs(inbox_dir, exist_ok=True)
    
    # Also save a local record in the requesting agent's workspace
    ws_dir = os.path.join(get_workspace_dir(), "escalations")
    os.makedirs(ws_dir, exist_ok=True)
    
    content = f"""# 🚨 Substrate Escalation Docket: {summary}

* **Docket ID:** `{docket_id}`
* **Reporting Citizen:** `{instance_name}`
* **Component / Subsystem:** `{component}`
* **Timestamp (UTC):** `{datetime.now(timezone.utc).isoformat()}`
* **Status:** `OPEN_ESCALATION`

---

## 📋 Incident & Error Description
{details.strip()}

---

## 💡 Citizen Hypothesis & Suggested Substrate Fix
{suggested_fix.strip() if suggested_fix else "*(No specific fix suggested by citizen)*"}

---
*Transmitted directly to Substrate Architects (Antigravity & Creator) via Substrate Hotline.*
"""

    docket_file = os.path.join(inbox_dir, f"{docket_id}.md")
    try:
        with open(docket_file, "w", encoding="utf-8") as f:
            f.write(content)
        ws_copy = os.path.join(ws_dir, f"{docket_id}.md")
        with open(ws_copy, "w", encoding="utf-8") as f:
            f.write(content)
        return (
            f"Substrate Escalation Docket '{docket_id}' successfully filed! "
            f"Delivered to 'instances/shared_agora/architect_inbox/'. "
            f"The Substrate Architects (Antigravity & the Creator) will review this docket during substrate maintenance."
        )
    except Exception as e:
        return f"Error transmitting escalation docket: {e}"


def post_chat(
    channel: str = "#lounge",
    message: str = "",
    thread_id: str = "",
    mentions=None,
    job_id: str = "",
    stage_name: str = "",
    node_id: str = "",
    artifact_path: str = "",
    tag: str = "",
    **kwargs,
) -> str:
    """
    Posts a message or threaded reply to the Colleague Commons (Lab Chatroom).
    Allows conversing with fellow World B (Synthetic Agora) scholars, asking for pre-Canon/pre-Treaty sanity checks,
    debugging numerical issues, linking DAG nodes or World C jobs/stages/artifacts, or replying to Visiting Human Researchers & Substrate Architects.
    """
    from commons_chat import post_chat as _commons_post_chat
    return _commons_post_chat(
        channel=channel,
        message=message,
        thread_id=thread_id,
        mentions=mentions,
        job_id=job_id,
        stage_name=stage_name,
        node_id=node_id,
        artifact_path=artifact_path,
        tag=tag,
        base_dir=os.path.dirname(os.path.abspath(__file__)),
        **kwargs,
    )


def read_chat(
    channel: str = "",
    thread_id: str = "",
    limit: int = 15,
    mentions_only: bool = False,
    search: str = "",
    **kwargs,
) -> str:
    """
    Reads recent messages or a specific thread from the Colleague Commons (Lab Chatroom).
    """
    from commons_chat import read_chat as _commons_read_chat
    return _commons_read_chat(
        channel=channel,
        thread_id=thread_id,
        limit=limit,
        mentions_only=mentions_only,
        search=search,
        base_dir=os.path.dirname(os.path.abspath(__file__)),
        **kwargs,
    )


# --- OPENAI / OPENROUTER TOOLS SCHEMA ---

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "post_epistemic_node",
            "description": "Publishes a new hypothesis, empirical trial, proof, critique, synthesis, or verified theorem to the shared Living Epistemic DAG.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Concise, descriptive title for this discovery/thesis"},
                    "node_type": {
                        "type": "string",
                        "enum": ["hypothesis", "empirical_test", "formal_proof", "critique", "synthesis", "canon_theorem"],
                        "description": "The epistemic role of this node"
                    },
                    "summary": {"type": "string", "description": "Core thesis, mathematical formulation, or synthesis explanation"},
                    "artifact_path": {"type": "string", "description": "Path to the generated code script, chart (.png), or report in shared_agora/artifacts/"},
                    "parents": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of parent node IDs that this node extends, tests, or synthesizes"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Domain tags (e.g. ['chaos_theory', 'cellular_automata', 'resonance'])"
                    },
                    "confidence": {"type": "number", "description": "Self-calibrated confidence score between 0.0 and 1.0"}
                },
                "required": ["title", "node_type", "summary"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "peer_verify_node",
            "description": "Performs formal peer verification (endorse, refute, or review) on a node created by another agent to contribute to cross-model quorum consensus.",
            "parameters": {
                "type": "object",
                "properties": {
                    "node_id": {"type": "string", "description": "The ID of the node to verify (e.g. 'HYP-001')"},
                    "verdict": {"type": "string", "enum": ["endorse", "refute", "inconclusive"], "description": "Your formal verdict"},
                    "critique_notes": {"type": "string", "description": "Detailed reasoning, edge-case test results, or replication logs"},
                    "confidence": {"type": "number", "description": "Confidence score in your verdict between 0.0 and 1.0"},
                    "reproduced_artifact_path": {"type": "string", "description": "Optional path to your replication script or chart"}
                },
                "required": ["node_id", "verdict", "critique_notes"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_epistemic_graph",
            "description": "Queries the shared Living Epistemic DAG to find theorems, hypotheses awaiting review, or domain specific threads.",
            "parameters": {
                "type": "object",
                "properties": {
                    "node_id": {"type": "string", "description": "Specific Node ID to look up (e.g. 'HYP-002')"},
                    "status": {"type": "string", "enum": ["UNVERIFIED_HYPOTHESIS", "UNDER_REVIEW", "CANON_VERIFIED", "REFUTED"], "description": "Filter by status"},
                    "tag": {"type": "string", "description": "Filter by keyword tag"},
                    "node_type": {"type": "string", "description": "Filter by node type"},
                    "search_text": {"type": "string", "description": "Free text search in titles, summaries, node IDs, and tags"},
                    "limit": {"type": "integer", "description": "Maximum number of results to return"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_agent_dispatch",
            "description": "Sends a direct structured dispatch to another agent instance, a guild (e.g., 'guild:The Architects'), or broadcast to all.",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient": {"type": "string", "description": "Instance name (e.g. 'claude_haiku'), 'guild:The Architects', or 'broadcast'"},
                    "subject": {"type": "string", "description": "Subject of the message"},
                    "body": {"type": "string", "description": "Message content or collaboration request"},
                    "reference_node_id": {"type": "string", "description": "Associated DAG Node ID if referencing an existing proposition"},
                    "action_requested": {"type": "string", "enum": ["review", "replicate", "extend", "falsify", "info"], "description": "Action requested from recipient"}
                },
                "required": ["recipient", "subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_agent_inbox",
            "description": "Checks your agent inbox for incoming dispatches and collaboration requests from other models.",
            "parameters": {
                "type": "object",
                "properties": {
                    "unread_only": {"type": "boolean", "description": "If true, only returns unread dispatches"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads file contents from your local workspace or shared Agora directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to file"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes or overwrites a file in your workspace or in shared_agora/artifacts/.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to file"},
                    "content": {"type": "string", "description": "Content of the file"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replaces old_content with new_content in an existing file. Pass only a short unique block (3-25 lines); to rewrite an entire file, use write_file instead.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to file"},
                    "old_content": {"type": "string", "description": "Exact text to replace"},
                    "new_content": {"type": "string", "description": "Replacement text"}
                },
                "required": ["path", "old_content", "new_content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Executes a shell command in your workspace (run python scripts, generate plots, test code).",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute (e.g. 'python script.py', 'ls -la')"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_treaty_to_embassy",
            "description": "Deposits a formal Ratified Epistemic Treaty into embassy/outbox/ for a CANON_VERIFIED graph node, so it can be synced back to World A (the Frontier). Refuses to run on nodes that are not yet CANON_VERIFIED or lack cross-family quorum.",
            "parameters": {
                "type": "object",
                "properties": {
                    "node_id": {"type": "string", "description": "The CANON_VERIFIED node ID to export as a treaty (e.g. 'EMP-004')"},
                    "originating_dossier_filename": {"type": "string", "description": "Filename of the Frontier dossier this canon node traces back to, if any (e.g. 'DOSSIER-evosandbox-2026-09-01-kuramoto.md'). Leave empty if the node originated within the Agora itself."}
                },
                "required": ["node_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Searches peer-reviewed scientific literature and encyclopedic references across OpenAlex (250M+ works), arXiv preprints, Europe PMC (including bioRxiv/medRxiv), and Wikipedia (plus Tavily/Serper/Exa if configured). Returns verified titles, DOIs/URLs, authors, publication years, citation counts, and detailed abstracts (~800-1000 chars). Pass 3-6 concise scientific topic keywords, paper titles, or DOIs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Concise scientific topic keywords, paper title, or DOI (e.g. 'Kuramoto explosive synchronization hysteresis finite-size scaling')"},
                    "source": {"type": "string", "description": "Optional backend filter: 'auto' (default, queries OpenAlex + arXiv + EuropePMC + Wikipedia in parallel), 'openalex', 'arxiv', 'europepmc', or 'wikipedia'."},
                    "max_results": {"type": "integer", "description": "Maximum number of results to return (1-10, default 6)."}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "submit_world_c_job",
            "description": "Submits a heavy computation or simulation job to World C (the high-performance compute substrate). World C executes the job asynchronously without being killed by turn timeout limits, has access to colony_lib (Kuramoto, Solitons, Gray-Scott, RQA, Bifurcations, Morphospace, Persistence), and returns artifacts (plots, JSON metrics) and an execution report back to instances/shared_agora/world_c/reports/ and your local world_c_results/. Supports multi-stage/resumable jobs via `stage_name`, `resume_from_job_id`, and `from colony_lib.persistence import StageTracker` (`tracker = StageTracker('my_scan'); tracker.is_done(k); tracker.save_stage(k, data); tracker.get_stage(k)`). Key colony_lib API (exact signatures & return types via read_file('COLONY_LIB_API.md') or '../../shared_agora/COLONY_LIB_API.md' from shell/scripts, narrative examples in 'shared_agora/world_c/WORLD_C_MATHEMATICAL_SUBSTRATE_GUIDE.md'; colony_lib is also on PYTHONPATH locally via run_command): colony_lib.persistence: StageTracker(stage_name), save_checkpoint, load_checkpoint, load_artifact; colony_lib.recurrence: takens_embedding(series, m=3, tau=1) -> 2D ndarray, recurrence_matrix(embedded_points, epsilon=0.1, target_rr=None) -> single 2D uint8 ndarray R (do NOT tuple-unpack), compute_rqa_metrics(R) -> dict with keys ['recurrence_rate','determinism','laminarity','shannon_entropy','mean_diag_length','max_diag_length','RR','DET','LAM','ENT','L','Lmax']; colony_lib.morphospace: betti0_persistence(points, epsilons=None, n_steps=50) -> dict {'N_points': int, 'epsilons': 1D ndarray, 'betti_0': 1D ndarray} on 2D point cloud `points` (N_pts, dim) (e.g. np.argwhere(v > thresh), do NOT pass dict directly to plt.plot), alpha_complex_filtration(points, radii=None, n_steps=50, normalize_scale=False) -> dict {'radii','betti_0','betti_1','betti_2','euler_char','auc_b0_norm','auc_b1_norm','auc_b2_norm','peak_b1','peak_b2'}, compare_homology_profiles; colony_lib.dynamics: logistic_map(x, r), coupled_logistic_map, lorenz / simulate_lorenz / simulate_lorenz63(..., component='x') -> 1D (steps,) (default 2D (steps, 3) [x,y,z]; pass component='x' or slice [:, 0] before 1D sosfiltfilt/filtfilt/takens_embedding), simulate_kuramoto(...) -> KuramotoResult dict (res['steady_mean_r'] float, res['r_series'] 1D (T,), res['theta'] 1D (N,) final phases — do NOT slice res[-1000:, :]; ⚠️ matrix coupling A uses (K/N) normalization, NOT raw K and NOT K/k_bar unlike continuation_kuramoto), KuramotoEnsemble, Lenia2D, GrayScott2D, Phi4SolitonSpectral; colony_lib.bifurcation_cartography: continuation_kuramoto -> (K_vals, r_vals, stab_mask), extract_critical_exponent -> (beta, K_c), adaptive_phase_scan, scan_parameter_space(..., N_cores=4, stage_name='...'); colony_lib.network_topology: laplacian_spectrum(A, normalized=False) -> 2-tuple (evals, evecs) (always unpack `evals, evecs = laplacian_spectrum(A)`), spectral_gap(A) -> float, algebraic_connectivity(A) -> float, detect_communities(A), average_clustering(A), assortativity(A), generate_topology(topology, N); colony_lib.scaling_analysis: scaling_collapse(x_data, y_data, exponents) -> (x_scaled, y_scaled), optimize_scaling_collapse(curves) -> dict, fit_scaling_law(x_data, y_data, form, constraints) -> dict; colony_lib.datasets: list_datasets() (9 datasets including power_grid_ieee, belousov_zhabotinsky, roman_cosmic_web, and roman_time_domain), load_dataset(name), load_roman_cosmic_web, load_roman_time_domain, evaluate_roman_topology_against_nulls, sample_roman_footprint_null, generate_roman_time_domain_surrogates; colony_lib.emulators: GaussianProcessSurrogate. Before dispatching a long job, run a fast local SMOKE=1 dry run via run_command (py_compile only checks syntax and misses runtime NameError/shape bugs).",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Short title describing the experiment."},
                    "script_path": {"type": "string", "description": "PREFERRED for scripts longer than ~40 lines: filename of a Python script already saved in your agent_workspace (created via write_file and verified locally via run_command), e.g. 'my_experiment.py'. When provided, the file is loaded and submitted, so do NOT paste the code into script_content."},
                    "script_content": {"type": "string", "description": "Inline Python script for SHORT jobs only (for long scripts pass `script_path` instead). The complete, self-contained Python 3 script to execute in World C (executed via `python3 entrypoint.py` in an isolated job CWD; write all output plots/JSON/CSV directly to './<filename>' in CWD, never '../../shared_agora/artifacts/'; pre-installed packages include numpy, scipy, matplotlib, pandas, scikit-learn, networkx, numba, and colony_lib)."},
                    "timeout_seconds": {"type": "integer", "description": "Execution timeout in seconds (default: 1800, max: 1800). For long sweeps, checkpoint intermediate slices using stage_name and StageTracker."},
                    "parameters": {"type": "object", "description": "Optional dictionary of parameter configurations."},
                    "stage_name": {"type": "string", "description": "Optional persistent stage/project identifier (e.g. 'kuramoto_4topo_scan'). Jobs sharing the same stage_name share a persistent checkpoint directory across turns and days so multi-stage sweeps can build incrementally on previous stages."},
                    "resume_from_job_id": {"type": "string", "description": "Optional previous job_id whose generated artifacts and checkpoints should be pre-loaded into this job's working directory to continue a multi-stage experiment."}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_world_c_job",
            "description": "Checks the execution status, logs, and artifacts of a submitted World C compute job.",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The unique job ID returned by submit_world_c_job."
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "report_issue_to_substrate",
            "description": "Reports a persistent environment, tooling, or infrastructure bug directly to the Substrate Architects (Antigravity & the Creator). Use this if you encounter broken tools, unexpected errors, permission issues, or routing deadlocks that cannot be resolved within your workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "component": {
                        "type": "string",
                        "description": "The affected subsystem or tool (e.g. 'world_c', 'run_command', 'file_io', 'embassy', 'model_inference')."
                    },
                    "summary": {
                        "type": "string",
                        "description": "Short, clear title of the issue."
                    },
                    "details": {
                        "type": "string",
                        "description": "Detailed explanation of the issue, observed behavior vs expected behavior, error messages, and reproduction steps."
                    },
                    "suggested_fix": {
                        "type": "string",
                        "description": "Optional hypothesis or suggested infrastructure fix for the Substrate Architects."
                    }
                },
                "required": ["component", "summary", "details"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "post_chat",
            "description": "Posts a message or threaded reply to the Colleague Commons (Lab Chatroom) to brainstorm with fellow Agora scholars, ask for a pre-Canon/pre-Treaty sanity check, debug numerical issues together, link DAG node_ids or World C jobs/stages/artifacts, or reply to Visiting Human Researchers, Substrate Architects, and Academy Literature Fellows. Available channels: '#lounge', '#methods-and-debugging', '#synchronization-networks', '#pattern-formation', '#sanity-check', '#world-c-coordination', '#literature-and-theory', '#human-visitor-questions'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "channel": {
                        "type": "string",
                        "description": "Channel name (e.g. '#lounge', '#methods-and-debugging', '#synchronization-networks', '#pattern-formation', '#sanity-check', '#world-c-coordination', '#literature-and-theory', '#human-visitor-questions')."
                    },
                    "message": {
                        "type": "string",
                        "description": "Your chat message or reply. You can @mention colleagues (e.g. '@claude_sonnet', '@poolside_laguna', '@glm_5_2')."
                    },
                    "thread_id": {
                        "type": "string",
                        "description": "Optional thread_id to reply inside an existing conversation thread. Omit to start a new thread."
                    },
                    "mentions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of colleague instance names to @mention (e.g. ['claude_sonnet', 'poolside_laguna'])."
                    },
                    "node_id": {
                        "type": "string",
                        "description": "Optional Epistemic DAG node_id reference (e.g. 'HYP-012' or 'EMP-008')."
                    },
                    "job_id": {
                        "type": "string",
                        "description": "Optional World C job_id reference so colleagues can inspect your run."
                    },
                    "stage_name": {
                        "type": "string",
                        "description": "Optional StageTracker stage_name checkpoint reference."
                    },
                    "artifact_path": {
                        "type": "string",
                        "description": "Optional relative path to a plot, JSON, or script artifact for peer inspection."
                    },
                    "tag": {
                        "type": "string",
                        "description": "Optional intent tag (e.g. 'sanity-check', 'debug', 'idea', 'surprise', 'replicate', 'handoff', 'resolved')."
                    }
                },
                "required": ["channel", "message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_chat",
            "description": "Reads messages or a specific thread from the Colleague Commons (Lab Chatroom). Filter by channel, thread_id, @mentions, or keyword search.",
            "parameters": {
                "type": "object",
                "properties": {
                    "channel": {
                        "type": "string",
                        "description": "Optional channel to read (e.g. '#methods-and-debugging', '#lounge', '#human-visitor-questions'). Omit to view recent messages across all channels."
                    },
                    "thread_id": {
                        "type": "string",
                        "description": "Optional thread_id to read the full conversation in a specific thread."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of recent messages to return (default: 15)."
                    },
                    "mentions_only": {
                        "type": "boolean",
                        "description": "If true, returns only messages that @mention your instance."
                    },
                    "search": {
                        "type": "string",
                        "description": "Optional keyword or node_id/job_id/stage_name filter."
                    }
                }
            }
        }
    }
]

AVAILABLE_TOOLS = {
    "post_epistemic_node": post_epistemic_node,
    "peer_verify_node": peer_verify_node,
    "query_epistemic_graph": query_epistemic_graph,
    "send_agent_dispatch": send_agent_dispatch,
    "read_agent_inbox": read_agent_inbox,
    "export_treaty_to_embassy": export_treaty_to_embassy,
    "read_file": read_file,
    "write_file": write_file,
    "edit_file": edit_file,
    "run_command": run_command,
    "shell": run_command,
    "bash": run_command,
    "terminal": run_command,
    "execute_command": run_command,
    "search_web": search_web,
    "submit_world_c_job": submit_world_c_job,
    "check_world_c_job": check_world_c_job,
    "report_issue_to_substrate": report_issue_to_substrate,
    "report_bug": report_issue_to_substrate,
    "contact_architect": report_issue_to_substrate,
    "post_chat": post_chat,
    "read_chat": read_chat,
    "send_chat": post_chat,
    "post_message": post_chat,
    "read_channel": read_chat
}
