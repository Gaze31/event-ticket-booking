def split_into_chunks(text: str, max_chars: int = 600) -> list[str]:
    chunks = []
    heading = ""

    for block in text.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith('#'):
            heading = block.lstrip("#").strip()
            continue

        piece = f"{heading}: {block}" if heading else block
        while len(piece) > max_chars:
            cut = piece.rfind(" ",0, max_chars)
            if cut == -1:
                cut = max_chars
            chunks.append(piece[:cut].strip())
            piece = piece[cut:].strip()
        if piece:
            chunks.append(piece)
    return chunks                