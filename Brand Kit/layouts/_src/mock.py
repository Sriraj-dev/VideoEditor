import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
F=sys.argv[1]
W,H=1080,1920
src=Image.open('talk_35.png').convert('RGB'); m=Image.open('mask_35.png').convert('L')
# remove the chair edge on the right (mock-up only; real pipeline would track it)
import numpy as np
A=np.array(src).astype(int); M=np.array(m)
bright=(A.sum(2)>330); M[470:,1040:][bright[470:,1040:]]=0; m=Image.fromarray(M)
m=m.filter(ImageFilter.GaussianBlur(1.2))
# person crop, scaled to fill width 1080 like the current split (face_zoom 1.1)
box=(300,0,1240,720); p=src.crop(box); pm=m.crop(box)
sc=1180/p.width; p=p.resize((int(p.width*sc),int(p.height*sc)),Image.LANCZOS); pm=pm.resize(p.size,Image.LANCZOS)
def person_layer(rim=None, rimw=10):
    L=Image.new('RGBA',p.size,(0,0,0,0))
    if rim:
        g=pm.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(rimw))
        glow=Image.new('RGBA',p.size,rim+(0,)); glow.putalpha(g.point(lambda v:min(255,int(v*1.4))))
        L=Image.alpha_composite(L,glow)
    q=p.convert('RGBA'); q.putalpha(pm); return Image.alpha_composite(L,q)
def place(canvas, layer, y_bottom=H, dx=-50):
    canvas.alpha_composite(layer,(dx, y_bottom-layer.height))
def dotted(c=(14,14,18), dot=(40,40,52), glow=None, size=(W,H)):
    im=Image.new('RGBA',size,c+(255,)); d=ImageDraw.Draw(im)
    for x in range(20,size[0],40):
        for y in range(20,size[1],40): d.ellipse([x-1.5,y-1.5,x+1.5,y+1.5],fill=dot)
    if glow:
        gl=Image.new('RGBA',size,(0,0,0,0)); ImageDraw.Draw(gl).ellipse(glow[0],fill=glow[1]+(110,))
        im=Image.alpha_composite(im,gl.filter(ImageFilter.GaussianBlur(160)))
    return im
gfx=Image.open('gfx_s3.png').convert('RGBA')
cap=ImageFont.truetype(F+'/Montserrat-Black.ttf',64)
def caption(im,text,y,col=(255,229,0)):
    d=ImageDraw.Draw(im); w=d.textlength(text,font=cap)
    d.text(((W-w)/2,y),text,font=cap,fill=col,stroke_width=6,stroke_fill=(0,0,0))
out=[]
# 1) split, but your half has the same dark dotted world (no room, no divider)
c=dotted(glow=((200,1100,880,1800),(30,80,200))); c.alpha_composite(gfx,(0,0))
place(c,person_layer(rim=(77,163,255),rimw=8)); caption(c,'INFORMATION',920); out.append(('1_same_world',c))
# 2) full screen: you standing INSIDE the animation (like reel #9)
c=dotted(glow=((140,300,940,1200),(20,60,170))); big=gfx.resize((1080,960)); c.alpha_composite(big,(0,260))
pl=person_layer(rim=(77,163,255),rimw=10); pl=pl.resize((int(pl.width*0.78),int(pl.height*0.78)))
c.alpha_composite(pl,(250,H-pl.height)); caption(c,'INFORMATION',180); out.append(('2_inside_animation',c))
# 3) big word BEHIND you (text-behind-person)
c=dotted(glow=((200,1000,880,1800),(120,60,220))); c.alpha_composite(gfx,(0,0))
dd=ImageDraw.Draw(c); bf=ImageFont.truetype(F+'/Anton-Regular.ttf',330)
t='AIRDROP'; w=dd.textlength(t,font=bf); dd.text(((W-w)/2,1040),t,font=bf,fill=(255,255,255,60))
place(c,person_layer()); caption(c,'INFORMATION',920); out.append(('3_word_behind_you',c))
# 4) theme H paper page behind you (light theme)
pg=Image.new('RGBA',(W,H),(250,250,252,255)); d=ImageDraw.Draw(pg)
for y in range(0,H,56): d.line([0,y,W,y],fill=(226,230,240),width=2)
d.text((40,990),'01',font=ImageFont.truetype(F+'/Anton-Regular.ttf',420),fill=None,stroke_width=3,stroke_fill=(200,210,240))
d.rounded_rectangle([40,60,W-40,900],radius=40,fill=(255,255,255),outline=(220,226,240),width=3)
gs=gfx.resize((900,800)); pg.alpha_composite(gs,(90,80))
pill=ImageFont.truetype(F+'/Poppins-ExtraBold.ttf',40); d.rounded_rectangle([340,925,740,995],radius=35,fill=(37,99,235)); d.text((375,935),'2/4  BLUETOOTH',font=pill,fill='white')
place(pg,person_layer(rim=(37,99,235),rimw=6)); out.append(('4_paper_page',pg))
# 5) G2 night notebook: slate lined page, chalk notes beside you
nb=Image.new('RGBA',(W,H),(32,36,44,255)); d=ImageDraw.Draw(nb)
for y in range(960,H,60): d.line([0,y,W,y],fill=(52,58,70),width=2)
d.line([90,960,90,H],fill=(150,70,70),width=3)
nb.alpha_composite(gfx,(0,0))
hand=ImageFont.truetype(F+'/Caveat[wght].ttf',72)
hl=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(hl).rectangle([110,1045,470,1085],fill=(255,229,0,110)); nb.alpha_composite(hl)
d=ImageDraw.Draw(nb); d.text((115,995),'Bluetooth',font=hand,fill=(240,240,230)); d.text((115,1075),'= find',font=hand,fill=(240,240,230))
d.text((115,1175),'Wi-Fi',font=hand,fill=(240,240,230)); d.text((115,1255),'= send',font=hand,fill=(240,240,230))
pl=person_layer(); pl=pl.resize((int(pl.width*.85),int(pl.height*.85))); nb.alpha_composite(pl,(330,H-pl.height)); out.append(('5_night_notebook',nb))
for n,im in out: im.convert('RGB').save(n+'.png')
# contact sheet
th=[im.convert('RGB').resize((432,768)) for _,im in out]
sheet=Image.new('RGB',(432*5+60,768+90),(20,20,24)); d=ImageDraw.Draw(sheet); lf=ImageFont.truetype(F+'/Poppins-ExtraBold.ttf',30)
for i,(t,(n,_)) in enumerate(zip(th,out)):
    sheet.paste(t,(10+i*442,80)); d.text((10+i*442,25),n.replace('_',' '),font=lf,fill='white')
sheet.save('bg_ideas.jpg',quality=88)
