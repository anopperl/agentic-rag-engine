def reverse_complement(seq: str) -> str:
    comp = {
        "A": "T",
        "T": "A",
        "G": "C",
        "C": "G",
        "a": "t",
        "t": "a",
        "g": "c",
        "c": "g",
    }
    return "".join(comp.get(b, b) for b in reversed(seq))


def gc_content(seq: str) -> float:
    seq = seq.upper()
    gc = seq.count("G") + seq.count("C")
    total = len(seq)
    if total == 0:
        return 0.0
    return round((gc / total) * 100, 2)


def parse_hgvs(hgvs: str) -> dict:
    # simple parser (basic)
    # e.g. "NM_000059.3:c.68_69delAG"
    parts = hgvs.split(":")
    return {
        "raw": hgvs,
        "ref": parts[0] if len(parts) > 1 else None,
        "change": parts[1] if len(parts) > 1 else parts[0],
    }
