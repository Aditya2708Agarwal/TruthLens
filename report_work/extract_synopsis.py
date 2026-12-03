from pypdf import PdfReader
from pathlib import Path
p=Path(r'C:\Users\LENOVO\Downloads\synopsis (1).pdf')
r=PdfReader(str(p))
print('PAGES',len(r.pages))
for i,page in enumerate(r.pages):
 text=page.extract_text() or ''
 print(f'\n--- PAGE {i+1} ---\n{text[:5000]}')
