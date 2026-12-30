from agentkit.limits import shorten


def test_shorten():
    got = shorten("a" * 600 + "b" * 600, 300)
    assert got.startswith("a" * 200) and got.endswith("b" * 100) and "900 letters left out" in got and shorten("hi") == "hi"
