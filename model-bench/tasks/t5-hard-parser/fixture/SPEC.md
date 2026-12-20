# EDIFACT interchange parser (simplified)

Implement `parse_interchange(text: str) -> dict` and the exception class `EdiError` in `edi.py`.
`EdiError(Exception)` has two attributes: `code` (str) and `segment_index` (int or None).

## 1. Service characters (UNA)

The interchange MAY start with a `UNA` service string advice: the 3 letters `UNA` followed by EXACTLY 6 characters, in this order:
component separator, data element separator, decimal mark, release character, reserved (normally a space), segment terminator.
There is no segment terminator after UNA (its 6th character IS the terminator character, it does not end a segment).
Without UNA the defaults are `:` `+` `.` `?` ` ` `'` (i.e. `UNA:+.? '`).
If the text starts with `UNA` but fewer than 6 characters follow, raise `EdiError("BAD_UNA", None)`.

## 2. Tokenizing

- Segments end with the segment terminator.
- The release character makes the NEXT character literal (separators, terminator, or the release character itself). The release character is not part of the value.
- A release character as the last character of the text: `DANGLING_RELEASE`.
- After a segment terminator, the characters `\r` and `\n` are ignored until the next segment starts. They are NOT ignored anywhere else (inside a value they are data).
- Text left after the last terminator (other than `\r`/`\n`): `UNTERMINATED_SEGMENT`. An empty text (or only UNA) has 0 segments.
- A segment is split into data elements by the element separator, each element into components by the component separator.
  The first data element is the tag (e.g. `UNH`). The tag must be 3 upper case letters A-Z, else `BAD_TAG` (segment_index = that segment).
- Each segment in the output is `{"tag": str, "elements": list[list[str]]}`. `elements` does NOT include the tag. Every element is a list of its components (strings, unescaped). An empty element is `[""]`. Empty components are kept as `""` (e.g. `a::b` -> `["a", "", "b"]`).

`segment_index` is the 0-based index of the segment in the list of segments (UNA is not a segment).

## 3. Structure

Output of `parse_interchange`:
```python
{
  "una": {"component": ":", "element": "+", "decimal": ".", "release": "?", "terminator": "'"},
  "segments": [...all segments in order...],
  "messages": [{"ref": "<UNH element 1, component 1>", "type": "<UNH element 2, component 1>", "segments": [...UNH..UNT inclusive...]}],
}
```
If segments exist, they must form: `UNB`, then 0 or more messages (`UNH` ... `UNT`), then `UNZ`, and nothing after UNZ.
Check in segment order and raise the FIRST error found:

| Problem | code | segment_index |
|---|---|---|
| first segment is not UNB | `MISSING_UNB` | 0 |
| a segment between messages (after UNB / after UNT) that is not UNH or UNZ | `UNEXPECTED_SEGMENT` | that segment |
| UNH while a message is open | `NESTED_MESSAGE` | the second UNH |
| UNT count (element 1, component 1) is not an integer, or not equal to the number of segments of the message counting UNH and UNT | `SEGMENT_COUNT_MISMATCH` | the UNT |
| UNT reference (element 2) != UNH reference (element 1) | `REFERENCE_MISMATCH` | the UNT |
| UNZ while a message is open, or the text ends with a message open | `UNCLOSED_MESSAGE` | the UNZ, or the last segment |
| UNZ count (element 1) != number of messages | `MESSAGE_COUNT_MISMATCH` | the UNZ |
| UNZ reference (element 2) != UNB element 5 (interchange control reference) | `CONTROL_REF_MISMATCH` | the UNZ |
| no UNZ at the end | `MISSING_UNZ` | the last segment |
| any segment after UNZ | `UNEXPECTED_SEGMENT` | that segment |

The count check runs before the reference check on the same UNT. Element values are compared as strings after unescaping, with their components joined by the component separator (for references only the first component is used).

## 4. Numbers

Also implement `to_number(value: str, una: dict) -> float`: converts a value that uses the interchange's decimal mark (e.g. `"12,50"` with decimal `,`) to a float. Both `.` and `,` are accepted as the decimal mark if the UNA decimal mark is one of them (EDIFACT rule). A leading `-` is allowed. Anything else: `EdiError("BAD_NUMBER", None)`.
