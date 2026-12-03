from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
base=Path(r'C:\Users\LENOVO\OneDrive\Desktop\major\report_work\renders')
for folder in ['1-Outer Cover Page-CSE','2-General Guidelines','3-CSE_Initial Pages','4-Chapertization']:
 files=sorted((base/folder).glob('page-*.png'),key=lambda p:int(p.stem.split('-')[1]))
 thumbs=[]
 for p in files:
  im=Image.open(p).convert('RGB'); im.thumbnail((340,460)); canvas=Image.new('RGB',(360,500),'#ddd'); canvas.paste(im,((360-im.width)//2,20)); ImageDraw.Draw(canvas).text((10,480),p.stem,fill='black'); thumbs.append(canvas)
 cols=2; rows=(len(thumbs)+cols-1)//cols; sheet=Image.new('RGB',(cols*360,rows*500),'white')
 for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*360,(i//cols)*500))
 sheet.save(base/f'{folder}-contact.png')
