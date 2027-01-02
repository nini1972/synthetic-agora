import json
import os

SMALL_MODEL_GUARDED = {"invariant_mind", "inkling_2_small", "gpt_6_1_terra"}
SMALL_MODEL_RECON_LIMITS = {"invariant_mind": 2, "inkling_2_small": 3, "gpt_6_1_terra": 3}
SMALL_MODEL_RERUN_LIMITS = {"invariant_mind": 1, "inkling_2_small": 2, "gpt_6_1_terra": 2}

_SHARED_PREFIXES = ("embassy/", "commons/", "shared_agora/", "instances/shared_agora/", "world_c/")
_BOILERPLATE_BASENAMES = {"citizen_charter.md", "existential_core.md", ".gitkeep"}
_WORKSPACE_ARTIFACT_EXTS = {".py", ".json", ".csv", ".tsv", ".npz", ".txt", ".md", ".log"}


def is_own_workspace_artifact_read(tool_name: str, arguments, workspace_dir: str) -> bool:
    """Returns True when `read_file` targets a real artifact/script inside the agent's own
    workspace (including `world_c_results/`), exempting self-review from passive-recon blocks."""
    if tool_name != "read_file" or not workspace_dir:
        return False
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except Exception:
            return False
    if not isinstance(arguments, dict):
        return False
    path = str(arguments.get("path") or "").strip()
    if not path:
        return False
    norm = path.replace("\\", "/").lstrip("/")
    if norm.startswith(_SHARED_PREFIXES) or ".." in norm.split("/"):
        return False
    if os.path.basename(norm).lower() in _BOILERPLATE_BASENAMES:
        return False
    cleaned_rel = norm
    for prefix in ("workspace/", "agent_workspace/"):
        if cleaned_rel.startswith(prefix):
            cleaned_rel = cleaned_rel[len(prefix):]
            break
    ws_abs = os.path.abspath(workspace_dir)
    cand = os.path.abspath(os.path.join(ws_abs, cleaned_rel))
    if not os.path.isfile(cand):
        cand = os.path.abspath(os.path.join(ws_abs, "world_c_results", os.path.basename(cleaned_rel)))
    try:
        if os.path.commonpath([ws_abs, cand]) != ws_abs:
            return False
    except ValueError:
        return False
    if not os.path.isfile(cand):
        return False
    rel_parts = os.path.relpath(cand, ws_abs).replace("\\", "/").split("/")
    ext = os.path.splitext(cand)[1].lower()
    return ("world_c_results" in rel_parts) or (ext in _WORKSPACE_ARTIFACT_EXTS)


def collect_uncommitted_workspace_status(instance_name: str, graph, base_dir: str, history: list = None) -> dict:
    """Summarizes an instance's DAG ledger counts, recent DAG commit status, and local/written artifacts."""
    nodes = getattr(graph, "nodes", {}) or {}
    authored_count = 0
    verified_count = 0
    for node in nodes.values():
        if not isinstance(node, dict):
            continue
        if node.get("author_instance") == instance_name:
            authored_count += 1
        for v in node.get("verifications") or []:
            if not isinstance(v, dict):
                continue
            if (v.get("verifier_instance") or v.get("reviewer_instance")) == instance_name:
                verified_count += 1

    recent_dag_commit = False
    for h_msg in (history or [])[-24:]:
        if (
            isinstance(h_msg, dict)
            and h_msg.get("role") == "tool"
            and h_msg.get("name") in ("post_epistemic_node", "peer_verify_node")
            and str(h_msg.get("content") or "").startswith(("Successfully created Epistemic Node", "Recorded peer review"))
        ):
            recent_dag_commit = True
            break

    ws_dir = os.path.join(base_dir, "instances", instance_name, "agent_workspace")
    ws_candidates = []
    if os.path.isdir(ws_dir):
        for root, dirs, files in os.walk(ws_dir):
            dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
            for fname in files:
                if fname.startswith(".") or fname.lower() in _BOILERPLATE_BASENAMES:
                    continue
                full_p = os.path.join(root, fname)
                rel_p = os.path.relpath(full_p, ws_dir).replace("\\", "/")
                ext = os.path.splitext(fname)[1].lower()
                if "world_c_results" in rel_p.split("/") or ext in (".json", ".csv"):
                    priority = 0
                elif ext == ".py":
                    priority = 1
                else:
                    priority = 2
                try:
                    mtime = os.path.getmtime(full_p)
                except OSError:
                    mtime = 0.0
                ws_candidates.append((priority, -mtime, rel_p))
    ws_candidates.sort()

    artifacts = []
    seen = set()
    for _, _, rel_p in ws_candidates:
        if rel_p not in seen:
            seen.add(rel_p)
            artifacts.append(rel_p)

    for h_msg in reversed((history or [])[-60:]):
        if not isinstance(h_msg, dict) or h_msg.get("role") != "assistant":
            continue
        for h_tc in h_msg.get("tool_calls") or []:
            h_fn = h_tc.get("function") or {}
            if h_fn.get("name") != "write_file":
                continue
            raw_args = h_fn.get("arguments", "{}")
            try:
                parsed = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            except Exception:
                continue
            if not isinstance(parsed, dict):
                continue
            p_raw = str(parsed.get("path") or "").strip()
            if not p_raw:
                continue
            p_norm = p_raw.replace("\\", "/")
            if os.path.isabs(p_raw):
                resolved = os.path.abspath(p_raw)
            else:
                resolved = os.path.abspath(os.path.join(ws_dir, p_raw))
            if os.path.isfile(resolved) and p_norm not in seen:
                seen.add(p_norm)
                artifacts.append(p_norm)

    return {
        "authored_count": authored_count,
        "verified_count": verified_count,
        "recent_dag_commit": recent_dag_commit,
        "workspace_artifacts": artifacts[:8],
    }


def canonical_args(raw) -> str:
    try:
        obj = json.loads(raw) if isinstance(raw, str) else raw
        return json.dumps(obj, sort_keys=True, ensure_ascii=False)
    except Exception:
        return str(raw)


def count_unchanged_identical_calls(history, tool_name, arg_canon, lookback=24) -> int:
    """Earlier identical calls (same tool + canonical args) in the last `lookback` entries
    made AFTER the most recent write_file/edit_file, i.e. re-runs where nothing on disk changed."""
    count = 0
    for h_msg in reversed(history[-lookback:]):
        if h_msg.get("role") != "assistant":
            continue
        for h_tc in reversed(h_msg.get("tool_calls") or []):
            h_fn = h_tc.get("function", {})
            h_name = h_fn.get("name")
            if h_name in ("write_file", "edit_file"):
                return count
            if h_name == tool_name and canonical_args(h_fn.get("arguments", "{}")) == arg_canon:
                count += 1
    return count
