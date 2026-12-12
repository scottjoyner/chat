"""Hermetic characterization tests for the pure ``chunk_text`` helper.

In-memory strings only: no I/O, network, DB, services or fixtures.

The source pattern is r'(?<=[.!?])\\s+' (two backslashes), which matches a
literal backslash followed by 's' -- NOT whitespace. These tests pin the
OBSERVED behavior so it cannot drift silently. The regex is a known defect;
fixing production code is deliberately out of scope and owner-gated.
"""

from tts_agent.tts.chunker import chunk_text


def test_empty_and_whitespace_only_input_returns_empty_list() -> None:
    assert chunk_text("", 2) == []
    assert chunk_text("  \n\t ", 2) == []


def test_ordinary_whitespace_is_not_a_delimiter_known_defect() -> None:
    # Because the pattern is literal '\\s', normal spaces never split a sentence.
    assert chunk_text("Hello. World. Third.", 2) == ["Hello. World. Third."]
    assert chunk_text("One! Two? Three.", 1) == ["One! Two? Three."]


def test_literal_backslash_s_is_the_actual_delimiter() -> None:
    # Split pieces are stripped and rejoined with a single space.
    assert chunk_text("a.\\sb.\\sc.\\sd.", 2) == ["a. b.", "c. d."]
    assert chunk_text("a.\\sb.\\sc.\\sd.", 1) == ["a.", "b.", "c.", "d."]
    assert chunk_text("a!\\sb?\\sc.\\sd.", 3) == ["a! b? c.", "d."]


def test_edges_stripped_but_internal_spacing_preserved() -> None:
    assert chunk_text("  Hello.  World.  ", 2) == ["Hello.  World."]


def test_chunk_count_and_trailing_delimiter() -> None:
    assert chunk_text("a.\\sb.\\sc.", 5) == ["a. b. c."]
    assert chunk_text("trail.\\s", 2) == ["trail."]
