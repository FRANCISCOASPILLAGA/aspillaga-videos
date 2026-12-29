import sys,glob
from PIL import Image,ImageDraw,ImageFont
fs=sorted(glob.glob(sys.argv[1]+'/*.jpg'));cols=int(sys.argv[3]) if len(sys.argv)>3 else 4;w=360;h=640
rows=(len(fs)+cols-1)//cols;S=Image.new('RGB',(cols*w,rows*(h+30)),'#222');d=ImageDraw.Draw(S);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
for i,p in enumerate(fs):
    im=Image.open(p).resize((w,h));x=(i%cols)*w;y=(i//cols)*(h+30);S.paste(im,(x,y+30));d.text((x+8,y+3),p.split('/')[-1],fill='#ff0',font=f)
S.save(sys.argv[2],quality=88)
