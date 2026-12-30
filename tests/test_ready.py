import pytest

from agentkit.ready import calculate
from agentkit.tools import ToolError


@pytest.mark.parametrize("formula,want", [("2+3*4", 14), ("(1+2)^2", 9), ("1,500 * 2", 3000), ("sqrt(16) - -1", 5), ("max(1, 7)", 7)])
def test_calculate(formula, want):
    assert calculate.run(formula) == want


@pytest.mark.parametrize("bad", ["__import__('os')", "1/0", "9**999999", "a+1", "(1).real", "'x'*9", "1+"])
def test_refuses(bad):
    with pytest.raises(ToolError):
        calculate.run(bad)


def test_folder(tmp_path):
    from agentkit.ready import Folder
    (tmp_path / "in").mkdir()
    (tmp_path / "secret.txt").write_text("key")
    ls, read, write = Folder(tmp_path / "in").tools()
    assert write.risky and "5 letters" in write.run("sub/a.txt", "hello") and ls.run() == "sub/" and read.run("sub/a.txt") == "hello"
    for name in ("../secret.txt", str(tmp_path / "secret.txt"), "sub/../../secret.txt"):
        with pytest.raises(ToolError, match="outside"):
            read.run(name)


def test_a_link_does_not_lead_out(tmp_path):
    from agentkit.ready import Folder
    (tmp_path / "in").mkdir()
    (tmp_path / "secret.txt").write_text("key")
    (tmp_path / "in" / "link").symlink_to(tmp_path / "secret.txt")
    with pytest.raises(ToolError, match="outside"):
        Folder(tmp_path / "in").tools()[1].run("link")


def test_dates():
    import datetime
    from agentkit.ready import days_between, today
    assert days_between.run("2026-12-31", "2027-01-02").startswith("2 days. 2026-12-31 is a Thursday")
    assert today(lambda: datetime.date(2026, 12, 31)).run() == "Thursday, 2026-12-31"
    with pytest.raises(ToolError):
        days_between.run("31.12.2026", "x")
