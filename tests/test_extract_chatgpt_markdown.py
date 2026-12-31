from pathlib import Path

import pytest

from extract_chatgpt_markdown import branch_header_lines, file_reference_replacement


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
