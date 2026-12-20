"""Reference implementation."""
import re


class EdiError(Exception):
    def __init__(self, code, segment_index=None):
        super().__init__(f"{code} at segment {segment_index}")
        self.code = code
        self.segment_index = segment_index


def _tokenize(body, una):
    comp, elem, rel, term = una["component"], una["element"], una["release"], una["terminator"]
    segments, cur_seg, cur_el, cur = [], [], [], []
    i, n, at_seg_start, pending = 0, len(body), True, False
    while i < n:
        c = body[i]
        if at_seg_start and c in "\r\n":
            i += 1; continue
        at_seg_start = False; pending = True
        if c == rel:
            if i + 1 >= n:
                raise EdiError("DANGLING_RELEASE", len(segments))
            cur.append(body[i + 1]); i += 2; continue
        if c == comp:
            cur_el.append("".join(cur)); cur = []
        elif c == elem:
            cur_el.append("".join(cur)); cur_seg.append(cur_el); cur_el, cur = [], []
        elif c == term:
            cur_el.append("".join(cur)); cur_seg.append(cur_el)
            segments.append(cur_seg); cur_seg, cur_el, cur = [], [], []
            at_seg_start = True; pending = False
        else:
            cur.append(c)
        i += 1
    if pending:
        raise EdiError("UNTERMINATED_SEGMENT", len(segments))
    out = []
    for idx, seg in enumerate(segments):
        tag_el = seg[0]
        tag = una["component"].join(tag_el)
        if not re.fullmatch(r"[A-Z]{3}", tag):
            raise EdiError("BAD_TAG", idx)
        out.append({"tag": tag, "elements": seg[1:]})
    return out


def parse_interchange(text):
    una = {"component": ":", "element": "+", "decimal": ".", "release": "?", "terminator": "'"}
    body = text
    if text.startswith("UNA"):
        if len(text) < 9:
            raise EdiError("BAD_UNA", None)
        s = text[3:9]
        una = {"component": s[0], "element": s[1], "decimal": s[2], "release": s[3], "terminator": s[5]}
        body = text[9:]
    segs = _tokenize(body, una)
    j = lambda el: una["component"].join(el)
    first = lambda seg, k: seg["elements"][k][0] if len(seg["elements"]) > k else None
    messages = []
    if segs:
        if segs[0]["tag"] != "UNB":
            raise EdiError("MISSING_UNB", 0)
        unb = segs[0]; open_msg = None; unz_seen = None
        for idx in range(1, len(segs)):
            s = segs[idx]
            if unz_seen is not None:
                raise EdiError("UNEXPECTED_SEGMENT", idx)
            if open_msg is not None:
                if s["tag"] == "UNH":
                    raise EdiError("NESTED_MESSAGE", idx)
                if s["tag"] == "UNZ":
                    raise EdiError("UNCLOSED_MESSAGE", idx)
                open_msg["segments"].append(s)
                if s["tag"] == "UNT":
                    cnt = first(s, 0)
                    if cnt is None or not re.fullmatch(r"\d+", cnt) or int(cnt) != len(open_msg["segments"]):
                        raise EdiError("SEGMENT_COUNT_MISMATCH", idx)
                    if first(s, 1) != open_msg["ref"]:
                        raise EdiError("REFERENCE_MISMATCH", idx)
                    messages.append(open_msg); open_msg = None
                continue
            if s["tag"] == "UNH":
                open_msg = {"ref": first(s, 0), "type": first(s, 1), "segments": [s]}
            elif s["tag"] == "UNZ":
                if first(s, 0) != str(len(messages)):
                    raise EdiError("MESSAGE_COUNT_MISMATCH", idx)
                if first(s, 1) != first(unb, 4):
                    raise EdiError("CONTROL_REF_MISMATCH", idx)
                unz_seen = idx
            else:
                raise EdiError("UNEXPECTED_SEGMENT", idx)
        if open_msg is not None:
            raise EdiError("UNCLOSED_MESSAGE", len(segs) - 1)
        if unz_seen is None:
            raise EdiError("MISSING_UNZ", len(segs) - 1)
    return {"una": una, "segments": segs, "messages": messages}


def to_number(value, una):
    v = value
    if una["decimal"] in ".,":
        v = v.replace(",", ".")
    elif una["decimal"] != ".":
        v = v.replace(una["decimal"], ".")
    if not re.fullmatch(r"-?(\d+(\.\d*)?|\.\d+)", v):
        raise EdiError("BAD_NUMBER", None)
    return float(v)
