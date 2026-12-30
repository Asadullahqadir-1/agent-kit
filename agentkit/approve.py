"""Some things need a yes from a person: sending, deleting, paying."""


def ask_in_terminal(call):
    print(f"\nThe agent wants to use {call.tool} with:")
    for k, v in call.args.items():
        print(f"   {k} = {v!r}")
    return input("Allow? Type yes to allow: ").strip().lower() == "yes"


def never(call):
    return False


class Approval:
    """Asks for every risky call. A yes counts for this one call with these values and for nothing else."""

    def __init__(self, ask=never):
        self.ask, self.log = ask, []

    def __call__(self, tool, call):
        if not tool.risky:
            return True
        ok = self.ask(call) is True
        self.log.append((call.tool, dict(call.args), ok))
        return ok
