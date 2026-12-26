import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tools


def _setup_agora_dirs(monkeypatch, tmp_path):
    shared_dir = tmp_path / "shared_agora"
    ws_dir = tmp_path / "agent_workspace"
    (shared_dir / "artifacts").mkdir(parents=True)
    ws_dir.mkdir(parents=True)
    monkeypatch.setattr(tools, "get_shared_agora_dir", lambda: str(shared_dir))
    monkeypatch.setattr(tools, "get_workspace_dir", lambda: str(ws_dir))
    return shared_dir, ws_dir


def test_workspace_prefix_write_and_run_with_existing_workspace_subdir(monkeypatch, tmp_path):
    shared_dir, ws_dir = _setup_agora_dirs(monkeypatch, tmp_path)
    (ws_dir / "workspace").mkdir()

    # 1. Writing workspace/sample_script.py strips redundant prefix and reports resolved path
    msg = tools.write_file("workspace/sample_script.py", "print('OK_ROOT')\n")
    assert (ws_dir / "sample_script.py").exists()
    assert not (ws_dir / "workspace" / "sample_script.py").exists()
    assert msg.startswith("Successfully wrote to sample_script.py")
    assert "resolved from 'workspace/sample_script.py'" in msg

    # 2. Running python3 workspace/sample_script.py resolves per-token even when workspace/ exists
    out = tools.run_command(f"{sys.executable} workspace/sample_script.py")
    assert "OK_ROOT" in out
    assert "No such file" not in out

    # 3. Real nested files under workspace/ are preserved and still executable
    (ws_dir / "workspace" / "nested_only.py").write_text("print('OK_NESTED')\n", encoding="utf-8")
    out_nested = tools.run_command(f"{sys.executable} workspace/nested_only.py")
    assert "OK_NESTED" in out_nested

    # 4. Writing and running via shared_agora/ alias resolves cleanly from workspace cwd
    msg_shared = tools.write_file("shared_agora/artifacts/shared_probe.py", "print('OK_SHARED')\n")
    assert (shared_dir / "artifacts" / "shared_probe.py").exists()
    assert msg_shared.startswith("Successfully wrote to")
    assert "relative to your workspace cwd" in msg_shared
    out_shared = tools.run_command(f"{sys.executable} shared_agora/artifacts/shared_probe.py")
    assert "OK_SHARED" in out_shared


def test_bare_colony_lib_api_resolves_in_run_command(monkeypatch, tmp_path):
    shared_dir = tmp_path / "instances" / "shared_agora"
    ws_dir = tmp_path / "instances" / "xiaomi_mimo" / "agent_workspace"
    shared_dir.mkdir(parents=True)
    ws_dir.mkdir(parents=True)
    monkeypatch.setattr(tools, "get_shared_agora_dir", lambda: str(shared_dir))
    monkeypatch.setattr(tools, "get_workspace_dir", lambda: str(ws_dir))

    (shared_dir / "COLONY_LIB_API.md").write_text("API_DOC_OK\n", encoding="utf-8")

    out = tools.run_command(
        f'{sys.executable} -c "import sys; print(open(sys.argv[1]).read())" COLONY_LIB_API.md'
    )
    assert "API_DOC_OK" in out

    qualified = "../../shared_agora/COLONY_LIB_API.md"
    assert (
        tools._normalize_workspace_command_paths(
            f"grep API_DOC_OK {qualified}", str(ws_dir), str(shared_dir), "shared_agora"
        )
        == f"grep API_DOC_OK {qualified}"
    )
