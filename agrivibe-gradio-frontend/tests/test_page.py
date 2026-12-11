# Project: AgriVibes MCP Multi Agent Orchestration
# Maintained By: D.K.C.N Gomes
# Year: 2026

from contracts import page


def test_the_header_names_the_conversation_field_and_backend():
    assert page.header(None, None, None) == "**New conversation**"
    assert '<span class="backend-online">Backend online</span>' in page.header("Is *my* field ok?", "SL-1", True)


def test_the_greeting_uses_the_first_name():
    assert page.greeting("Domingo").startswith("## Hello, Domingo\n")
