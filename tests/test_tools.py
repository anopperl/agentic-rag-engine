from app.tools.bio_tools import gc_content, reverse_complement


def test_gc_content():
    seq = "ATGC"
    result = gc_content(seq)
    assert result == 50.0


def test_reverse_complement():
    seq = "ATGC"
    result = reverse_complement(seq)
    assert result == "GCAT"
