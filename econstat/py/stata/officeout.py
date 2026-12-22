"""Minimal .xlsx and .docx writers (no external packages)."""
import struct
import zipfile
from html import escape

HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PREL = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
SS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'


def col_name(j):
    s = ''
    j += 1
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def _rels(items):
    return f'<Relationships xmlns="{PREL}">' + ''.join(f'<Relationship Id="{i}" Type="{REL}/{t}" Target="{g}"/>' for i, t, g in items) + '</Relationships>'


def write_xlsx(path, sheets):
    """sheets: {name: rows}; a cell is None, a number, a string, '=formula', or (value, {'bold','italic','nf','top','bottom','align'})."""
    styles, ids = [], {}
    parts = {}
    for i, nm in enumerate(sheets, 1):
        out = []
        for r, row in enumerate(sheets[nm], 1):
            cs = []
            for j, c in enumerate(row):
                st = {}
                if isinstance(c, tuple):
                    c, st = c
                s = ''
                if st:
                    k = tuple(sorted(st.items()))
                    if k not in ids:
                        styles.append(st)
                        ids[k] = len(styles)
                    s = f' s="{ids[k]}"'
                ref = f'{col_name(j)}{r}'
                if c is None or c == '' or (isinstance(c, float) and c != c):
                    if st:
                        cs.append(f'<c r="{ref}"{s}/>')
                elif isinstance(c, (int, float)):
                    cs.append(f'<c r="{ref}"{s}><v>{float(c)!r}</v></c>')
                elif c.startswith('=') and len(c) > 1:
                    cs.append(f'<c r="{ref}"{s}><f>{escape(c[1:], False)}</f></c>')
                else:
                    cs.append(f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(c, False)}</t></is></c>')
            if cs:
                out.append(f'<row r="{r}">{"".join(cs)}</row>')
        parts[f'xl/worksheets/sheet{i}.xml'] = f'<worksheet {SS}><sheetData>{"".join(out)}</sheetData></worksheet>'
    base = '<sz val="11"/><name val="Calibri"/></font>'
    fonts, borders, nfs, xfs = ['<font>' + base], ['<border/>'], [], ['<xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>']
    for st in styles:
        f = b = n = 0
        if st.get('bold') or st.get('italic'):
            fonts.append(f'<font>{"<b/>" if st.get("bold") else ""}{"<i/>" if st.get("italic") else ""}' + base)
            f = len(fonts) - 1
        if st.get('top') or st.get('bottom'):
            borders.append('<border><left/><right/>' + ''.join(f'<{q} style="thin"/>' if st.get(q) else f'<{q}/>' for q in ('top', 'bottom')) + '</border>')
            b = len(borders) - 1
        if st.get('nf'):
            nfs.append(st['nf'])
            n = 163 + len(nfs)
        al = f' applyAlignment="1"><alignment horizontal="{st["align"]}"/></xf>' if st.get('align') else '/>'
        xfs.append(f'<xf numFmtId="{n}" fontId="{f}" fillId="0" borderId="{b}" applyFont="1" applyBorder="1" applyNumberFormat="1"{al}')
    nx = f'<numFmts count="{len(nfs)}">' + ''.join(f'<numFmt numFmtId="{164 + i}" formatCode="{escape(x)}"/>' for i, x in enumerate(nfs)) + '</numFmts>' if nfs else ''
    parts['xl/styles.xml'] = (f'<styleSheet {SS}>{nx}<fonts count="{len(fonts)}">{"".join(fonts)}</fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                              f'<borders count="{len(borders)}">{"".join(borders)}</borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="{len(xfs)}">{"".join(xfs)}</cellXfs></styleSheet>')
    parts['xl/workbook.xml'] = f'<workbook {SS} xmlns:r="{REL}"><sheets>' + ''.join(f'<sheet name="{escape(n[:31])}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(sheets, 1)) + '</sheets></workbook>'
    parts['xl/_rels/workbook.xml.rels'] = _rels([(f'rId{i}', 'worksheet', f'worksheets/sheet{i}.xml') for i in range(1, len(sheets) + 1)] + [('rIdS', 'styles', 'styles.xml')])
    parts['_rels/.rels'] = _rels([('rId1', 'officeDocument', 'xl/workbook.xml')])
    c = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
    ov = [('/xl/workbook.xml', 'sheet.main'), ('/xl/styles.xml', 'styles')] + [(f'/xl/worksheets/sheet{i}.xml', 'worksheet') for i in range(1, len(sheets) + 1)]
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', HDR + f'<Types xmlns="{CT}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>' + ''.join(f'<Override PartName="{a}" ContentType="{c}{b}+xml"/>' for a, b in ov) + '</Types>')
        for k, v in parts.items():
            z.writestr(k, HDR + v)


def write_docx(path, blocks):
    """blocks: ('p', text | [(text, {'bold','italic'})], style, align) | ('table', rows, nheader) | ('image', png_path, width_in) | ('pagebreak',)."""
    W = f'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="{REL}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'

    def run(t, o=None):
        o = o or {}
        pr = ('<w:b/>' if o.get('bold') else '') + ('<w:i/>' if o.get('italic') else '')
        return f'<w:r><w:rPr>{pr}</w:rPr><w:t xml:space="preserve">{escape(str(t), False)}</w:t></w:r>'
    body, media = [], []
    for b in blocks:
        if b[0] == 'p':
            rs = b[1] if isinstance(b[1], list) else [(b[1], {})]
            st, al = (b[2] if len(b) > 2 else None), (b[3] if len(b) > 3 else None)
            pr = (f'<w:pStyle w:val="{st}"/>' if st else '') + (f'<w:jc w:val="{al}"/>' if al else '')
            body.append(f'<w:p><w:pPr>{pr}</w:pPr>{"".join(run(t, o) for t, o in rs)}</w:p>')
        elif b[0] == 'pagebreak':
            body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        elif b[0] == 'table':
            rows, nh, o = b[1], (b[2] if len(b) > 2 else 0), []
            nc = max(len(r) for r in rows)
            for i, r in enumerate(rows):
                r = list(r) + [''] * (nc - len(r))
                bd = ('<w:top w:val="single" w:sz="6" w:color="auto"/>' if i == 0 else '') + ('<w:bottom w:val="single" w:sz="6" w:color="auto"/>' if i in (nh - 1, len(rows) - 1) else '')
                o.append('<w:tr>' + ''.join(f'<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/><w:tcBorders>{bd}</w:tcBorders></w:tcPr><w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:jc w:val="{"left" if j == 0 else "center"}"/></w:pPr>{run("" if c is None else c)}</w:p></w:tc>' for j, c in enumerate(r)) + '</w:tr>')
            body.append('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/></w:tblPr><w:tblGrid>' + '<w:gridCol/>' * nc + '</w:tblGrid>' + ''.join(o) + '</w:tbl><w:p/>')
        elif b[0] == 'image':
            with open(b[1], 'rb') as fh:
                data = fh.read()
            w, h = struct.unpack('>II', data[16:24])
            media.append(data)
            i = len(media)
            cx = int((b[2] if len(b) > 2 and b[2] else 6) * 914400)
            cy = int(cx * h / w)
            body.append(f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{i}" name="Picture {i}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{i}" name="image{i}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdI{i}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    sty = f'<w:styles {W}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>' + ''.join(f'<w:style w:type="paragraph" w:styleId="{s}"><w:name w:val="{n}"/><w:rPr><w:b/><w:sz w:val="{z}"/></w:rPr></w:style>' for s, n, z in (('Title', 'Title', 36), ('Heading1', 'heading 1', 30), ('Heading2', 'heading 2', 26), ('Heading3', 'heading 3', 24))) + '</w:styles>'
    c = 'application/vnd.openxmlformats-officedocument.wordprocessingml.'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', HDR + f'<Types xmlns="{CT}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="{c}document.main+xml"/><Override PartName="/word/styles.xml" ContentType="{c}styles+xml"/></Types>')
        z.writestr('_rels/.rels', HDR + _rels([('rId1', 'officeDocument', 'word/document.xml')]))
        z.writestr('word/_rels/document.xml.rels', HDR + _rels([('rId1', 'styles', 'styles.xml')] + [(f'rIdI{i}', 'image', f'media/image{i}.png') for i in range(1, len(media) + 1)]))
        z.writestr('word/styles.xml', HDR + sty)
        z.writestr('word/document.xml', HDR + f'<w:document {W}><w:body>{"".join(body)}<w:sectPr/></w:body></w:document>')
        for i, m in enumerate(media, 1):
            z.writestr(f'word/media/image{i}.png', m)
