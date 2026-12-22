"""Generate the local fictional Excel example from the same column mapping as the API."""
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"apps/api"))
from app.domain.close import COLUMNS  # noqa: E402

ROW="PALM,NET30,PO-101,2026-11-02,1000,120000,0,0,GR-01,800,INV-88,1000,120000,0,0,2026-11-22,PAY-19,96000000,CN-08,24000000"
NS="http://schemas.openxmlformats.org/"
REL=NS+"officeDocument/2006/relationships"
MAIN=NS+"spreadsheetml/2006/main"


def create(target):
    with ZipFile(target,"w",compression=ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",f'<Types xmlns="{NS}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        for path,kind,file in [("_rels/.rels","officeDocument","xl/workbook.xml"),("xl/_rels/workbook.xml.rels","worksheet","worksheets/sheet1.xml")]:
            z.writestr(path,f'<Relationships xmlns="{NS}package/2006/relationships"><Relationship Id="rId1" Type="{REL}/{kind}" Target="{file}"/></Relationships>')
        z.writestr("xl/workbook.xml",f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets><sheet name="Diesel history" sheetId="1" r:id="rId1"/></sheets></workbook>')
        rows=[]
        for number,values in enumerate((COLUMNS,ROW.split(",")),1):
            cells="".join(f'<c r="{chr(65+i)}{number}" t="inlineStr"><is><t>{escape(v)}</t></is></c>' for i,v in enumerate(values))
            rows.append(f'<row r="{number}">{cells}</row>')
        z.writestr("xl/worksheets/sheet1.xml",f'<worksheet xmlns="{MAIN}"><cols><col min="1" max="20" width="18" customWidth="1"/></cols><sheetData>{"".join(rows)}</sheetData></worksheet>')

if __name__=="__main__":
    create(ROOT/"apps/web/public/diesel-history.xlsx")
