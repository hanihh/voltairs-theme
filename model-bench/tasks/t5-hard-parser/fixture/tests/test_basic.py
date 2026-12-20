from edi import parse_interchange

def test_minimal_interchange():
    text = "UNB+UNOC:3+SENDER+RECEIVER+261220:1200+42'UNZ+0+42'"
    r = parse_interchange(text)
    assert [s["tag"] for s in r["segments"]] == ["UNB", "UNZ"]
    assert r["messages"] == []
    assert r["segments"][0]["elements"][0] == ["UNOC", "3"]
