from src.runtime import *
import re,math,copy,shutil
from docx import Document
from docx.shared import Mm,Pt
from docx.enum.section import WD_SECTION,WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree
import fitz
def display(s):
 s=str(s)
 for a,b in [('pooled','combined'),('Pooled','Combined'),('strata','site-cover-type groups'),('stratum','group'),('frozen',''),('stored',''),('component scores','principal-axis scores'),('Components:','Latent variables:'),('components','latent variables')]:s=s.replace(a,b)
 # Minus signs in numbers only; preserve normal hyphenated terminology.
 return re.sub(r'(?<![A-Za-z])-(?=\d)', '−', s)

def setup(doc,landscape=False):
 sec=doc.sections[-1];sec.orientation=WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
 sec.page_width=Mm(297 if landscape else 210);sec.page_height=Mm(210 if landscape else 297)
 sec.left_margin=sec.right_margin=Mm(10);sec.top_margin=sec.bottom_margin=Mm(12)
 sec.header_distance=sec.footer_distance=Mm(5)
 for name in ['Normal']:
  st=doc.styles[name];st.font.name='Arial';st.font.size=Pt(9)
  st.paragraph_format.space_before=Pt(0);st.paragraph_format.space_after=Pt(3);st.paragraph_format.line_spacing=1
 return sec

def caption(doc,label,title,body):
 p=doc.add_paragraph();p.paragraph_format.keep_with_next=True;r=p.add_run(label+' '+display(title));r.bold=True
 if body:p.add_run(' '+display(body))
 return p

def wordtable(doc,header,rows,size=8,widths=None):
 t=doc.add_table(rows=1,cols=len(header));t.style='Table Grid';t.autofit=False
 width=277 if doc.sections[-1].orientation==WD_ORIENT.LANDSCAPE else 190
 if widths is None:
  if len(header)==21:widths=[8,31,16,12,12,21]+[12]*5+[8]*5+[9,11,10,10,10]
  elif len(header)==11:widths=[12,15,12]+[29.5]*8
  elif len(header)==9:widths=[32,12,18,24,11,11,11,22,49]
  elif len(header)==5 and header[0]=='Setting':widths=[25,24,44,49,48]
  elif len(header)==5 and header[0]=='Validation / metric':widths=[54,34,34,34,34]
  elif len(header)==5 and header[0]=='Trait / source':widths=[31,39,39,39,42]
  else:widths=[width/len(header)]*len(header)
 factor=width/sum(widths);widths=[v*factor for v in widths]
 for col,w in zip(t.columns,widths):col.width=Mm(w)
 for vals,rr in [(header,t.rows[0])]+[(row,t.add_row()) for row in rows]:
  for i,val in enumerate(vals):
   cell=rr.cells[i];cell.width=Mm(widths[i]);p=cell.paragraphs[0];p.paragraph_format.space_after=Pt(1);p.paragraph_format.line_spacing=1
   run=p.add_run(display(val));run.font.name='Arial';run.font.size=Pt(size);run.bold=rr is t.rows[0]
   if vals is header:run.bold=True
  trpr=rr._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
 trpr=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');repeat.set(qn('w:val'),'true');trpr.append(repeat)
 return t

def emit_table(name):
    derived=name in ['TableS1','TableS7','TableS8_split','TableS12','TableS13']
    source=(CURRENT/'tables' if derived else DATA/'intermediate/accepted_tables')/(name+'.csv')
    (TABLES/(name+'.csv')).write_bytes(source.read_bytes())
    # XML describes the accepted presentation, including author-adopted wording,
    # precision and grouping. It contains no executable code or binary DOCX.
    body=etree.fromstring((DATA/'layouts'/(name+'.xml')).read_bytes())
    doc=Document()
    old=doc.element.body
    old.getparent().replace(old,body)
    doc.save(TABLES/(name+'.docx'))
    print(name,flush=True)
