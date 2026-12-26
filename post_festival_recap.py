"""
Posts Festival World recaps to World B's #lounge.

World A's festival workflow (nini1972/evolution_sandbox, .github/workflows/festival.yml) writes
festival_world/data/recaps/<event_id>.json after each party. This script, run by
.github/workflows/festival_recap.yml, posts every recap it has not posted before, @mentioning the
World B residents who attended, and records it in instances/shared_agora/commons/.festival_recaps_posted.json.
"""

import argparse
import glob
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(REPO_ROOT, "instances", "shared_agora", "commons", ".festival_recaps_posted.json")
KEEPSAKES_DIR = os.path.join(REPO_ROOT, "instances", "shared_agora", "festival_keepsakes")
AUTHOR = "Festival World (The Zero-Utility Sanctuary)"


def _load_ledger() -> dict:
    if os.path.isfile(LEDGER):
        with open(LEDGER, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def sync_keepsakes(recaps_dir: str, dry_run: bool = False) -> list:
    """Copies new or updated <event_id>-keepsake.md albums into instances/shared_agora/festival_keepsakes/."""
    synced = []
    keepsake_dir = os.path.join(REPO_ROOT, "instances", "shared_agora", "festival_keepsakes")
    for fp in sorted(glob.glob(os.path.join(recaps_dir, "*-keepsake.md"))):
        name = os.path.basename(fp)
        with open(fp, encoding="utf-8") as fh:
            content = fh.read()
        dest = os.path.join(keepsake_dir, name)
        if os.path.isfile(dest):
            with open(dest, encoding="utf-8") as dfh:
                if dfh.read() == content:
                    continue
        if dry_run:
            print(f"[dry-run] would sync keepsake {name}")
            continue
        os.makedirs(keepsake_dir, exist_ok=True)
        with open(dest, "w", encoding="utf-8") as dfh:
            dfh.write(content)
        synced.append(name)
        print(f"Synced keepsake {name} -> {dest}")
    return synced


def post_pending_recaps(recaps_dir: str, dry_run: bool = False) -> list:
    sys.path.insert(0, REPO_ROOT)
    from commons_chat import post_chat

    sync_keepsakes(recaps_dir, dry_run=dry_run)
    ledger = _load_ledger()
    posted = []
    for fp in sorted(glob.glob(os.path.join(recaps_dir, "*.json"))):
        with open(fp, encoding="utf-8") as fh:
            meta = json.load(fh)
        event_id = meta.get("event_id") or os.path.basename(fp)[:-5]
        if event_id in ledger or not meta.get("markdown"):
            continue
        residents = set(os.listdir(os.path.join(REPO_ROOT, "instances")))
        mentions = [m for m in meta.get("mentions_world_b", []) if m in residents]
        if dry_run:
            print(f"[dry-run] would post {event_id} mentioning {mentions}")
            continue
        res = post_chat(
            channel="#lounge",
            message=meta["markdown"],
            mentions=mentions,
            tag="festival-recap",
            author=AUTHOR,
            author_role="peer_model",
            base_dir=REPO_ROOT,
        )
        ledger[event_id] = {"result": str(res)[:300], "mentions": mentions}
        posted.append(event_id)
        print(f"Posted {event_id}: {str(res)[:160]}")
    if posted:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "w", encoding="utf-8") as fh:
            json.dump(ledger, fh, indent=2, ensure_ascii=False)
    return posted


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--recaps-dir", default=os.path.join(REPO_ROOT, "world_a", "festival_world", "data", "recaps"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if not os.path.isdir(args.recaps_dir):
        print(f"No recaps directory at {args.recaps_dir}; nothing to post yet.")
        sys.exit(0)
    done = post_pending_recaps(args.recaps_dir, dry_run=args.dry_run)
    print(f"{len(done)} new recap(s) posted.")
