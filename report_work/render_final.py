import fitz
from pathlib import Path
p=Path(r'C:\Users\LENOVO\OneDrive\Desktop\major\report_work\TruthLens_Project_Report.pdf')
d=fitz.open(p); out=p.parent/'TruthLens_Project_Report'; out.mkdir(exist_ok=True)
for i,page in enumerate(d): page.get_pixmap(matrix=fitz.Matrix(1.35,1.35),alpha=False).save(out/f'page-{i+1}.png')
print('rendered_pages',len(d))
