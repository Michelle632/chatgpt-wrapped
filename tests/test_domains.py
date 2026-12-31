from __future__ import annotations

import pytest

import generate_report
import generate_wrapped


@pytest.mark.parametrize("generator", [generate_report, generate_wrapped])
@pytest.mark.parametrize(
    "text",
    [
        "Use `https://example.com` here",
        "Check **https://example.com**!",
        "Visit https://example.com!",
        "See `https://example.com`/docs",
    ],
)
def test_domain_excludes_markdown_and_sentence_punctuation(generator, text: str) -> None:
    urls = generator.URL_RE.findall(text)
    assert [generator.clean_domain(url) for url in urls] == ["example.com"]
