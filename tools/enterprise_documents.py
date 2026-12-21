"""Render active requirements and approved customer copy with python-docx."""
import re
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement as element
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor

def clean(line):
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',line).replace('**','').replace('`','')

def generate(src,out,profile=False):
    doc=Document()
    sec=doc.sections[0]
    sec.page_height,sec.page_width=Inches(11.69),Inches(8.27)
    sec.top_margin,sec.bottom_margin=Inches(1),Inches(.88)
    sec.left_margin=sec.right_margin=Inches(.86)
    title='Company profile' if profile else 'Product requirements'
    doc.core_properties.title='LitravaEnergies '+title
    doc.core_properties.author='LitravaEnergies'
    h=sec.header.paragraphs[0]
    h.add_run().add_picture("brand/logos/horizontal-navy.png",width=Inches(1.7))
    footer=sec.footer.paragraphs[0]
    footer.add_run('LAGOS STATE    /    PREVIEW     •     '+('COMPANY PROFILE     05' if profile else 'INTERNAL     /     PRD   0.22')+'                              ')
    page=element('w:fldSimple'); page.set(qn("w:instr"),"PAGE"); footer._p.append(page)
    for name,size,color in [('Normal',12 if profile else 10.5,'172945'),('Heading 1',18,'04122A'),('Heading 2',14,'12534C'),('Footer',9,'42536D')]:
        st=doc.styles[name]
        st.font.name='Calibri'
        st.font.size=Pt(size)
        st.font.color.rgb=RGBColor.from_string(color)
    doc.styles['Normal'].paragraph_format.space_after=Pt(9)
    doc.styles['Normal'].paragraph_format.line_spacing=1.14
    p=doc.add_paragraph(style='Title')
    run=p.add_run(title)
    run.font.size=Pt(29)
    run.bold=True
    run.font.color.rgb=RGBColor.from_string("000000")
    lines=Path(src).read_text(encoding='utf8').splitlines()
    table=None
    for raw in lines:
        if not raw or raw.startswith('# '):
            table=None
            continue
        if raw.startswith('|'):
            if re.fullmatch(r'[- |:]+',raw):continue
            row=raw.strip('|').split('|')
            head=table is None
            if head:table=doc.add_table(rows=0,cols=len(row))
            cells=table.add_row().cells
            if head:table.rows[-1]._tr.get_or_add_trPr().append(element('w:tblHeader'))
            for c,value in zip(cells,row):
                shading=element('w:shd')
                shading.set(qn('w:fill'),'04122A' if head else ('EDF3F3' if len(table.rows)%2==0 else 'F8FAFB'))
                c._tc.get_or_add_tcPr().append(shading)
                p=c.paragraphs[0]
                p.paragraph_format.space_before=Pt(4)
                p.paragraph_format.space_after=Pt(5)
                r=p.add_run(clean(value.strip()))
                r.font.size=Pt(9.5)
                if head:
                    r.bold=True
                    r.font.color.rgb=RGBColor.from_string('C1FE55')
            continue
        table=None
        if raw.startswith('##'):
            doc.add_heading(clean(raw.lstrip('# ')),2 if raw.startswith('###') else 1)
        elif profile and raw.startswith('**'):
            doc.add_heading(clean(raw),1)
        else:
            p=doc.add_paragraph()
            m=re.match(r'^([A-Z]+\d{2}   [^.]+\.)(.*)',raw)
            if m:
                p.add_run(m[1]).bold=True
                p.add_run(clean(m[2]))
            else:p.add_run(clean(raw))
    doc.save(out+'.docx')
    print(out,len(doc.paragraphs),len(doc.tables))

generate('PRD.md','docs/LitravaEnergies_PRD_v0_22')
generate('customer/Profile_v5.md','customer/Profile_v5',True)
