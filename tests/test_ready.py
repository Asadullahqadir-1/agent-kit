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
