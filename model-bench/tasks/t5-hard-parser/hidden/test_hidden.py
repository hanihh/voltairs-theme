import pytest
from edi import parse_interchange, to_number, EdiError

UNB = "UNB+UNOC:3+SENDER:14+RECEIVER:14+261220:1200+REF42'"
UNZ1 = "UNZ+1+REF42'"
MSG = "UNH+M1+ORDERS:D:96A:UN'BGM+220+PO-1001+9'DTM+137:20261220:102'UNT+4+M1'"

def err(text, code, idx="any"):
    with pytest.raises(EdiError) as e:
        parse_interchange(text)
    assert e.value.code == code
    if idx != "any":
        assert e.value.segment_index == idx

def test_h01_full_interchange_structure():
    r = parse_interchange(UNB + MSG + UNZ1)
    assert [s["tag"] for s in r["segments"]] == ["UNB", "UNH", "BGM", "DTM", "UNT", "UNZ"]
    assert len(r["messages"]) == 1
    m = r["messages"][0]
    assert m["ref"] == "M1" and m["type"] == "ORDERS" and len(m["segments"]) == 4
    assert r["segments"][3]["elements"] == [["137", "20261220", "102"]]

def test_h02_release_character():
    r = parse_interchange(UNB + "UNH+M1+ORDERS'FTX+AAI+++Price?: 5?+tax?'s ok??'UNT+3+M1'" + UNZ1)
    assert r["segments"][2]["elements"] == [["AAI"], [""], [""], ["Price: 5+tax's ok?"]]

def test_h03_empty_elements_and_components():
    r = parse_interchange(UNB + "UNH+M1+ORDERS'NAD+BY++a::b:'UNT+3+M1'" + UNZ1)
    assert r["segments"][2]["elements"] == [["BY"], [""], ["a", "", "b", ""]]

def test_h04_newlines_between_segments_ignored_but_kept_inside_values():
    text = UNB + "\r\n" + "UNH+M1+ORDERS'\nFTX+AAI+++line1\nline2'\r\nUNT+3+M1'\n" + UNZ1 + "\n"
    r = parse_interchange(text)
    assert r["segments"][2]["elements"][3] == ["line1\nline2"]
    assert r["segments"][1]["tag"] == "UNH"

def test_h05_custom_una():
    text = "UNA|*,# !" + "UNB*UNOC|3*S*R*261220|1200*X9!UNH*1*INVOIC|D!QTY*47|12,5#*b!UNT*3*1!UNZ*1*X9!"
    r = parse_interchange(text)
    assert r["una"] == {"component": "|", "element": "*", "decimal": ",", "release": "#", "terminator": "!"}
    assert r["segments"][2]["elements"] == [["47", "12,5*b"]]
    assert r["messages"][0]["type"] == "INVOIC"

def test_h06_bad_una_and_dangling_release():
    err("UNA:+.", "BAD_UNA", None)
    err(UNB + "UNZ+0+REF42?", "DANGLING_RELEASE")

def test_h07_unterminated_and_empty():
    err(UNB + "UNZ+0+REF42", "UNTERMINATED_SEGMENT")
    assert parse_interchange("")["segments"] == []
    assert parse_interchange("UNA:+.? '")["segments"] == []

def test_h08_bad_tag():
    err(UNB + "unh+M1+ORDERS'UNT+2+M1'" + UNZ1, "BAD_TAG", 1)
    err(UNB + "UN1+X'UNZ+0+REF42'", "BAD_TAG", 1)

def test_h09_missing_unb_and_unz():
    err("UNH+M1+ORDERS'UNT+2+M1'", "MISSING_UNB", 0)
    err(UNB + MSG, "MISSING_UNZ", 4)

def test_h10_segment_count_mismatch():
    err(UNB + "UNH+M1+ORDERS'BGM+220'UNT+2+M1'" + UNZ1, "SEGMENT_COUNT_MISMATCH", 3)
    err(UNB + "UNH+M1+ORDERS'UNT+x+M1'" + UNZ1, "SEGMENT_COUNT_MISMATCH", 2)

def test_h11_count_checked_before_reference():
    err(UNB + "UNH+M1+ORDERS'UNT+9+M2'" + UNZ1, "SEGMENT_COUNT_MISMATCH", 2)
    err(UNB + "UNH+M1+ORDERS'UNT+2+M2'" + UNZ1, "REFERENCE_MISMATCH", 2)

def test_h12_nested_and_unclosed():
    err(UNB + "UNH+M1+ORDERS'UNH+M2+ORDERS'UNT+2+M2'" + UNZ1, "NESTED_MESSAGE", 2)
    err(UNB + "UNH+M1+ORDERS'BGM+220'" + UNZ1, "UNCLOSED_MESSAGE", 3)
    err(UNB + "UNH+M1+ORDERS'BGM+220'", "UNCLOSED_MESSAGE", 2)

def test_h13_unz_checks():
    err(UNB + MSG + "UNZ+2+REF42'", "MESSAGE_COUNT_MISMATCH", 5)
    err(UNB + MSG + "UNZ+1+REF43'", "CONTROL_REF_MISMATCH", 5)

def test_h14_unexpected_segments():
    err(UNB + "BGM+220'" + "UNZ+0+REF42'", "UNEXPECTED_SEGMENT", 1)
    err(UNB + MSG + UNZ1 + "UNH+M9+ORDERS'", "UNEXPECTED_SEGMENT", 6)

def test_h15_two_messages():
    m2 = "UNH+M2+DESADV:D:96A:UN'UNT+2+M2'"
    r = parse_interchange(UNB + MSG + m2 + "UNZ+2+REF42'")
    assert [m["ref"] for m in r["messages"]] == ["M1", "M2"]
    assert r["messages"][1]["type"] == "DESADV"

def test_h16_to_number():
    una_comma = {"component": ":", "element": "+", "decimal": ",", "release": "?", "terminator": "'"}
    una_dot = {"component": ":", "element": "+", "decimal": ".", "release": "?", "terminator": "'"}
    assert to_number("12,50", una_comma) == 12.5
    assert to_number("12.50", una_comma) == 12.5
    assert to_number("-3,25", una_dot) == -3.25
    assert to_number("7", una_dot) == 7.0
    for bad in ["12,5,0", "abc", "", "1e5", "--1"]:
        with pytest.raises(EdiError) as e:
            to_number(bad, una_dot)
        assert e.value.code == "BAD_NUMBER"

def test_h17_release_of_release_before_terminator():
    r = parse_interchange(UNB + "UNH+M1+ORDERS'FTX+AAI+++end??'UNT+3+M1'" + UNZ1)
    assert r["segments"][2]["elements"][3] == ["end?"]

def test_h18_release_char_inside_tag_area_and_component_count_in_ref():
    r = parse_interchange(UNB + "UNH+M1:X+ORDERS'UNT+2+M1'" + UNZ1)
    assert r["messages"][0]["ref"] == "M1"
