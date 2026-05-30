from cahoot_mobile.commands import LocalCommand, OperatorInput, Send, SetTarget, parse_line


def test_parse_at_mention():
    assert parse_line("@hermes hello") == Send("hermes", "hello")


def test_parse_dm_and_all():
    assert parse_line("/dm gonzo hi") == Send("gonzo", "hi")
    assert parse_line("/all hi") == Send("all", "hi")


def test_parse_target_and_roster_alias():
    assert parse_line("/t hermes") == SetTarget("hermes")
    assert parse_line("/r") == OperatorInput("/roster")


def test_parse_local_help_quit():
    assert parse_line("/h") == LocalCommand("help")
    assert parse_line("/q") == LocalCommand("quit")
