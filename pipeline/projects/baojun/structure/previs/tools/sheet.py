import sys,json
from PIL import Image,ImageDraw,ImageFont
pre,out=sys.argv[1],sys.argv[2]; caps=json.loads(sys.argv[3])
ids=list(caps.keys()); ims=[Image.open(f'{pre}_{i}.png').convert('RGB') for i in ids]
w,h=ims[0].size; pad=16; capH=70
S=Image.new('RGB',(len(ims)*(w+pad)+pad,h+capH+pad*2),'#0c0e13'); d=ImageDraw.Draw(S)
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26); f2=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',20)
for k,(i,im) in enumerate(zip(ids,ims)):
    x=pad+k*(w+pad); S.paste(im,(x,pad)); d.text((x,h+pad+8),i,font=f,fill='#f1b85a'); d.text((x+34,h+pad+12),caps[i],font=f2,fill='#ebe5d8')
S.save(out)
