from extract_chatgpt_markdown import matching_node_ids


def test_search_matches_visible_text_instead_of_content_type() -> None:
    mapping = {
        node_id: {"message": {"content": {"content_type": "text", "parts": [body]}}}
        for node_id, body in [
            ("other", "Hello world"),
            ("empty", ""),
            ("match", "some text"),
            ("uppercase", "TEXT"),
        ]
    }

    assert matching_node_ids(mapping, "text", ignore_case=False) == ["match"]
    assert matching_node_ids(mapping, "text", ignore_case=True) == ["match", "uppercase"]
