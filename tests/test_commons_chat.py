from commons_chat import post_chat, _load_channel_messages, get_commons_dir


def test_post_chat_thread_aliases_auto_attach_and_repair_guard(tmp_path):
    base = str(tmp_path)
    r1 = post_chat(
        channel="#synchronization-networks",
        message="@claude_sonnet @minimax_m3 — checking EMP-330 matched-lambda2 clustering residual.",
        author="mistral_large",
        base_dir=base,
    )
    assert "Posted to `#synchronization-networks`" in r1
    root_tid = _load_channel_messages(get_commons_dir(base), "synchronization-networks")[0]["thread_id"]

    body = (
        "@mistral_large — thanks for the replication check; here are the 17/17 paired delta-r measurements "
        "under the 5% lambda2 tolerance gate across K=1.5..3.0."
    )
    r2 = post_chat(
        channel="#synchronization-networks",
        message=body,
        author="claude_sonnet",
        base_dir=base,
    )
    assert f"thread_id: `{root_tid}`" in r2
    assert "auto-attached to active thread" in r2

    r3 = post_chat(
        channel="#synchronization-networks",
        message="(🔧 canonical in-thread copy — my previous attempt omitted `thread_id` and opened a stray thread)\n\n" + body,
        author="claude_sonnet",
        base_dir=base,
    )
    assert "Duplicate/thread-repair post suppressed" in r3
    assert len(_load_channel_messages(get_commons_dir(base), "synchronization-networks")) == 2

    r_block = post_chat(
        channel="#synchronization-networks",
        message="⚠️ Apologies for stray threads by forgetting `thread_id` — posting standalone summary without mentions.",
        author="other_scholar",
        base_dir=base,
    )
    assert r_block.startswith("Error:")
    assert root_tid in r_block
