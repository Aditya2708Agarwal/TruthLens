from docx import Document
p=r'C:\Users\LENOVO\Downloads\Third_Project_Presentation_schedule_7th_Sem_2026-27\1-Outer Cover Page-CSE.docx'
d=Document(p)
for i,x in enumerate(d.paragraphs):
 print(i,repr(x.text),x.style.name, x.alignment, len(x.runs),[bool(r._element.xpath('.//w:drawing')) for r in x.runs])
