"""Small, values-only OOXML workbooks. Never extract or execute uploaded content."""

import base64
import binascii
import io
import re
import zipfile
import zlib
from datetime import date, timedelta
from xml.etree import ElementTree as xml

from app.domain.close import COLUMNS, parse, require

SHEET = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PART = re.compile(
    r"(?:\[Content_Types\]\.xml|_rels/\.rels|docProps/(?:app|core|custom)\.xml|xl/(?:workbook\.xml|_rels/workbook\.xml\.rels|styles\.xml|theme/theme1\.xml|sharedStrings\.xml|worksheets/sheet1\.xml))"
)
ERROR = "Use one visible, values-only XLSX sheet and the original diesel template."


def check(condition):
    require(condition, ERROR, 422)


def plain(node):
    check(node is not None)
    return "".join(t.text or "" for t in node.iter(SHEET + "t"))


def text_value(cell, strings, field):
    kind = cell.get("t", "n")
    v = cell.findtext(SHEET + "v", "")
    if kind == "s":
        check(v.isascii() and v.isdecimal() and len(v) < 5 and int(v) < len(strings))
        v = strings[int(v)]
    elif kind == "inlineStr":
        v = plain(cell.find(SHEET + "is"))
    elif kind == "n":
        check(re.fullmatch(r"[0-9]{1,14}(?:\.0+)?", v))
        v = v.partition(".")[0]
        if field in ("award", "due"):
            check(36526 <= int(v) <= 73050)
            v = (date(1899, 12, 30) + timedelta(days=int(v))).isoformat()
    else:
        check(kind in ("str", "d"))
    check(v and len(v) <= 40 and not set(v).intersection(",\r\n\t"))
    return v


def convert(encoded, month):
    try:
        raw = base64.b64decode(encoded, validate=True)
        check(0 < len(raw) <= 131072)
        parts = {}
        with zipfile.ZipFile(io.BytesIO(raw)) as book:
            files = book.infolist()
            check(1 <= len(files) <= 24 and sum(f.file_size for f in files) <= 1048576)
            for f in files:
                name = f.filename
                check(
                    PART.fullmatch(name)
                    and name not in parts
                    and f.compress_type in (0, 8)
                    and not f.flag_bits & 1
                    and f.file_size <= 524288
                )
                contents = book.read(f).decode("utf-8-sig")
                check(
                    "<!" not in contents
                    and "\x00" not in contents
                    and "macroenabled" not in contents.lower()
                )
                root = xml.fromstring(contents)
                for n in root.iter():
                    check(
                        n.tag.split("}")[-1]
                        not in (
                            "f",
                            "formula",
                            "definedName",
                            "externalReference",
                            "hyperlink",
                            "oleObject",
                        )
                    )
                    check(n.get("TargetMode", "Internal") == "Internal")
                    if "Target" in n.attrib:
                        check(
                            re.fullmatch(r"/?[a-zA-Z0-9_/.-]+", n.get("Target"))
                            and ".." not in n.get("Target")
                        )
                parts[name] = root
        workbook = parts["xl/workbook.xml"]
        sheets = list(workbook.iter(SHEET + "sheet"))
        check(len(sheets) == 1 and sheets[0].get("state", "visible") == "visible")
        check(
            all(
                n.get("date1904", "0") in ("false", "0")
                for n in workbook.iter(SHEET + "workbookPr")
            )
        )
        sheet = parts["xl/worksheets/sheet1.xml"]
        check(sheet.tag == SHEET + "worksheet")
        strings = [
            plain(item)
            for item in parts.get("xl/sharedStrings.xml", [])
            if item.tag == SHEET + "si"
        ]
        lines = []
        for number, row in enumerate(sheet.iter(SHEET + "row"), 1):
            check(
                number <= 6
                and row.get("r") == str(number)
                and row.get("hidden", "0") in ("false", "0")
            )
            cells = row.findall(SHEET + "c")
            check(len(cells) == len(COLUMNS))
            values = []
            for i, cell in enumerate(cells):
                check(cell.get("r") == chr(65 + i) + str(number))
                values.append(text_value(cell, strings, COLUMNS[i] if number > 1 else None))
            lines.append(",".join(values))
        data = "\n".join(lines)
        check(len(data) <= 1350)
        parse(data, month)
        return data
    except (
        KeyError,
        ValueError,
        OverflowError,
        UnicodeError,
        xml.ParseError,
        binascii.Error,
        zipfile.BadZipFile,
        zlib.error,
        RuntimeError,
        EOFError,
        NotImplementedError,
    ) as exc:
        from fastapi import HTTPException

        raise HTTPException(422, ERROR) from exc
