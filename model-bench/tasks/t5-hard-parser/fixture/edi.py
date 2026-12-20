"""EDIFACT interchange parser. See SPEC.md."""


class EdiError(Exception):
    def __init__(self, code, segment_index=None):
        super().__init__(f"{code} at segment {segment_index}")
        self.code = code
        self.segment_index = segment_index


def parse_interchange(text):
    raise NotImplementedError


def to_number(value, una):
    raise NotImplementedError
