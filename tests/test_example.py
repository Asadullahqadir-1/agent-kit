from examples.notes_agent import main


def test_example():
    result, saved = main()
    assert result.ok and saved == "Total: 2970 rupees"
