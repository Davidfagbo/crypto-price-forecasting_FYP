from src.config import load_env


def test_env_file_is_loaded(tmp_path, monkeypatch):
    monkeypatch.delenv("FYP_TEST_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text("# comment\nFYP_TEST_KEY=abc123\n\n")
    load_env(env)
    import os
    assert os.environ["FYP_TEST_KEY"] == "abc123"


def test_existing_variable_is_not_overwritten(tmp_path, monkeypatch):
    monkeypatch.setenv("FYP_TEST_KEY", "already-set")
    env = tmp_path / ".env"
    env.write_text("FYP_TEST_KEY=from-file\n")
    load_env(env)
    import os
    assert os.environ["FYP_TEST_KEY"] == "already-set"


def test_missing_env_file_is_ignored(tmp_path):
    load_env(tmp_path / "nope.env")
