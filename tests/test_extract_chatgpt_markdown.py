from pathlib import Path

import pytest

from extract_chatgpt_markdown import (
    OutputMode,
    branch_header_lines,
    chatgpt_marker,
    demote_markdown_headings,
    file_reference_replacement,
    replace_citation_markers,
    write_markdown_files,
)


@pytest.mark.parametrize("mode", ["reasoning", "both"])
def test_repeat_reasoning_export(tmp_path: Path, mode: OutputMode) -> None:
    example = Path(__file__).resolve().parents[1] / "examples" / "synthetic-export"
    first = write_markdown_files(example, tmp_path, None, False, export_all=True, output_mode="reasoning")
    assert first
    repeated = write_markdown_files(example, tmp_path, None, False, export_all=True, output_mode=mode)

    expected = []
    for path in first:
        stem = path.name.removesuffix("-reasoning.md")
        if mode == "both":
            expected.append(tmp_path / f"{stem}-2.md")
        expected.append(tmp_path / f"{stem}-2-reasoning.md")
    assert repeated == expected


@pytest.mark.parametrize(
    "text",
    [
        "# Shopping List\n\n* Apples\n* Bananas",
        "# Summary\n\n**Key point:** text",
        "# First\n# Second\n* Item",
    ],
)
def test_demote_headings_in_markdown_prose(text: str) -> None:
    assert demote_markdown_headings(text) == text.replace("# ", "### ")


@pytest.mark.parametrize(
    "text",
    [
        "# A helper\ndef foo(): pass",
        "#!/usr/bin/env bash\n# Print a greeting\necho hello",
    ],
)
def test_preserve_comments_in_raw_scripts(text: str) -> None:
    assert demote_markdown_headings(text) == text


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
