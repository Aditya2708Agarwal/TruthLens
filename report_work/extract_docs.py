from docx import Document
from pathlib import Path
files = [
Path(r'C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\1-Outer Cover Page-CSE.docx'),
Path(r'C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\2-General Guidelines.docx'),
Path(r'C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\3-CSE_Initial Pages.docx'),
Path(r'C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\4-Chapertization.docx'),
Path(r'C:\Users\LENOVO\Downloads\TruthLens_Paper1_IEEE.docx')]
for f in files:
 d=Document(f)
 print('\n'+'='*100+'\nFILE:',f.name,'SECTIONS:',len(d.sections),'PARAS:',len(d.paragraphs),'TABLES:',len(d.tables))
 for i,s in enumerate(d.sections): print('SECTION',i,'size',s.page_width/914400,s.page_height/914400,'margins',s.top_margin/914400,s.bottom_margin/914400,s.left_margin/914400,s.right_margin/914400)
 for p in d.paragraphs:
  t=p.text.strip()
  if t: print('P:',t)
 for ti,tab in enumerate(d.tables):
  print('TABLE',ti)
  for row in tab.rows:
   print(' | '.join(c.text.replace('\n',' / ') for c in row.cells))
 for si,s in enumerate(d.sections):
  for label,hf in [('HEADER',s.header),('FOOTER',s.footer)]:
   vals=[p.text.strip() for p in hf.paragraphs if p.text.strip()]
   if vals: print(label,si,vals)
