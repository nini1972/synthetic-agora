import json

SMALL_MODEL_GUARDED = {"invariant_mind", "inkling_2_small"}
SMALL_MODEL_RECON_LIMITS = {"invariant_mind": 2, "inkling_2_small": 3}
SMALL_MODEL_RERUN_LIMITS = {"invariant_mind": 1, "inkling_2_small": 2}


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
