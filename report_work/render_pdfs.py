import fitz
from pathlib import Path
base=Path(r'C:\Users\LENOVO\OneDrive\Desktop\major\report_work\renders')
for p in base.glob('*.pdf'):
 d=fitz.open(p); out=base/p.stem; out.mkdir(exist_ok=True)
 for i,page in enumerate(d): page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(out/f'page-{i+1}.png')
 print(p.name,len(d))
