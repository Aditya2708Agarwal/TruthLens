import fitz
p=fitz.open(r'C:\Users\LENOVO\OneDrive\Desktop\major\report_work\TruthLens_Project_Report.pdf')
for i,page in enumerate(p):
 text=' '.join((page.get_text() or '').split())
 print(f'{i+1:02d}: {text[:270]}')
