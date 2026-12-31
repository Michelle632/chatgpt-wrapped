import json
from pathlib import Path

from extract_chatgpt_markdown import branch_header_lines, role_label, write_markdown_files


def test_export_normalizes_known_glyphs_in_titles(tmp_path: Path) -> None:
    example = Path(__file__).resolve().parents[1] / "examples" / "synthetic-export" / "conversations.json"
    conversations = json.loads(example.read_text(encoding="utf-8"))
    conversations[0]["title"] = "Shortcuts with \uf8ff"
    (tmp_path / "conversations.json").write_text(json.dumps(conversations), encoding="utf-8")

    written = write_markdown_files(tmp_path, tmp_path / "out", None, False, export_all=True, output_mode="normal")

    assert written
    for path in written:
        assert path.read_text(encoding="utf-8").splitlines()[0] == "# Shortcuts with Apple menu"


def test_header_labels_remove_markers_and_expand_glyphs() -> None:
    text = "\ue200cite\ue202turn0search0\ue201\uf8ff"
    lines = branch_header_lines({}, Path("example.json"), 1, 1, [], [], text, False)
    assert "- Search string: `Apple menu`" in lines
    assert role_label({"author": {"role": "assistant", "name": text}}) == "Assistant (Apple menu)"
