from app.rag.chunker import split_into_chunks


def test_each_chunk_carries_its_heading():
    text = "# Refunds\n\nYou can cancel any time.\n\n# Entry\n\nGates open at 6 pm."

    chunks = split_into_chunks(text)

    assert chunks == [
        "Refunds: You can cancel any time.",
        "Entry: Gates open at 6 pm.",
    ]


def test_long_paragraph_is_split_under_the_limit():
    text = "# Rules\n\n" + ("word " * 200)

    chunks = split_into_chunks(text, max_chars=100)

    assert len(chunks) > 1
    assert all(len(chunk) <= 100 for chunk in chunks)


def test_empty_text_gives_no_chunks():
    assert split_into_chunks("") == []



def test_text_without_a_heading_does_not_crash():
    chunks = split_into_chunks("Tickets can be cancelled.")

    assert chunks == ["Tickets can be cancelled."]    