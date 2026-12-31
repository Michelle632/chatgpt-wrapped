from pathlib import Path

import pytest

from extract_chatgpt_markdown import (
    branch_header_lines,
    chatgpt_marker,
    file_reference_replacement,
    replace_citation_markers,
)


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("plain", "`plain`"),
        ("foo`bar", "``foo`bar``"),
        ("foo``bar", "```foo``bar```"),
        ("`foo", "`` `foo ``"),
        ("foo`", "`` foo` ``"),
        (" foo ", "`  foo  `"),
        ("  ", "`  `"),
        ("a\r\nb\nc\rd", "`a b c d`"),
    ],
)
def test_search_string_inline_code(query: str, expected: str) -> None:
    lines = branch_header_lines({}, Path("example.json"), 1, 1, [], [], query, False)
    assert f"- Search string: {expected}" in lines


def test_file_reference_inline_code() -> None:
    assert file_reference_replacement({"name": "a`b.txt"}) == "(File: ``a`b.txt``)"


def test_exact_and_fallback_file_citations_keep_their_own_line_ranges() -> None:
    lines = chatgpt_marker("filecite", ["turn0file0", "L10-L20"])
    line = chatgpt_marker("filecite", ["turn0file0", "L30"])
    whole_file = chatgpt_marker("filecite", ["turn0file0"])

    for exact in (lines, line):
        reference = {"type": "file", "name": "report.pdf", "matched_text": exact}
        message = {"metadata": {"content_references": [reference]}}

        assert replace_citation_markers(f"See {lines}, {line} and {whole_file}.", message) == (
            "See (File: `report.pdf`, lines 10-20), (File: `report.pdf`, line 30) and (File: `report.pdf`)."
        )
