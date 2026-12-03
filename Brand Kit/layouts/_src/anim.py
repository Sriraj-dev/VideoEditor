import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageDraw
W,H,FPS=1080,1920,30
Ly={k:Image.open(f'ly/{k}.png').convert('RGBA') for k in ['bg','arc','phoneL','sendbtn','phoneR','sticker','marker','head','pill','battery']}
frames=sorted(os.listdir('fr')); N=min(300,len(frames))
def cl(x): return max(0.,min(1.,x))
def ease(x): x=cl(x); return 1-(1-x)**3
def back(x): x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def shifted(im,dx=0,dy=0,a=1.0):
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(im,(int(dx),int(dy)))
    if a<1: out.putalpha(out.getchannel('A').point(lambda v:int(v*a)))
    return out
def pop(im,t,cx,cy):  # scale pop around a centre
    s=back(t)
    if s<=0.01: return None
    w,h=im.size; sm=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.BILINEAR)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(sm,(int(cx-cx*s),int(cy-cy*s)) if True else (0,0)); 
    out.putalpha(out.getchannel('A').point(lambda v:int(v*cl(t*3)))); return out
def wipe(im,t,x0,x1):
    if t<=0: return None
    out=im.copy(); a=np.array(out.getchannel('A')); x=int(x0+(x1-x0)*ease(t)); a[:,x:]=0; out.putalpha(Image.fromarray(a)); return out
# masks with temporal smoothing + chair cleanup
def mask(i):
    ms=[np.array(Image.open('mk/'+frames[j]).convert('L')).astype(float) for j in (max(0,i-1),i,min(N-1,i+1))]
    m=(ms[0]*.25+ms[1]*.5+ms[2]*.25)
    src=np.array(Image.open('fr/'+frames[i]).convert('RGB')).astype(int)
    m[470:,1040:][(src.sum(2)>330)[470:,1040:]]=0
    return Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
BOX=(60,0,1280,720); SC=0.74; PX=289
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','talk.wav',
  '-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','aac','-b:a','160k','-shortest','C_test_10s.mp4'],stdin=subprocess.PIPE)
for i in range(N):
    t=i/FPS
    c=Ly['bg'].copy()
    c.alpha_composite(wipe(Ly['arc'],(t-1.1)/0.5,370,710) or Image.new('RGBA',(W,H)))
    k=ease(t/0.7); c.alpha_composite(shifted(Ly['phoneL'],-700*(1-k),0)); c.alpha_composite(shifted(Ly['phoneR'],700*(1-k),0))
    if t>5.1: c.alpha_composite(shifted(Ly['sendbtn'],0,0,cl((t-5.1)/0.25)))
    if t>1.6:  # red dot travelling along the arc, looping
        u=((t-1.6)/1.4)%1; x=(1-u)**2*375+2*(1-u)*u*540+u*u*705; y=(1-u)**2*640+2*(1-u)*u*540+u*u*640
        d=ImageDraw.Draw(c); r=11; d.ellipse([x-r,y-r,x+r,y+r],fill=(227,52,47,255))
    p=pop(Ly['sticker'],(t-0.6)/0.35,840,440); 
    if p: c.alpha_composite(p)
    if t>3.1:
        c.alpha_composite(shifted(Ly['head'],0,30*(1-ease((t-3.1)/0.4)),cl((t-3.1)/0.3)))
    m=wipe(Ly['marker'],(t-3.55)/0.35,640,960)
    if m: c.alpha_composite(m)
    p=pop(Ly['pill'],(t-3.3)/0.35,540,1070)
    if p: c.alpha_composite(p)
    p=pop(Ly['battery'],(t-9.1)/0.4,260,1390)
    if p: c.alpha_composite(p)
    # slow push-in on the scene
    z=1+0.025*t/10; cz=c.resize((int(W*z),int(H*z)),Image.BILINEAR); c=cz.crop((int((cz.width-W)/2),int((cz.height-H)*0.4),int((cz.width-W)/2)+W,int((cz.height-H)*0.4)+H))
    # person
    src=Image.open('fr/'+frames[i]).convert('RGB').crop(BOX); pm=mask(i).crop(BOX)
    src=src.resize((int(src.width*SC),int(src.height*SC)),Image.LANCZOS); pm=pm.resize(src.size,Image.LANCZOS)
    x=PX; y=H-src.height
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); a=Image.new('L',(W,H),0); a.paste(pm,(x-26,y+16)); sh.putalpha(a.point(lambda v:int(v*.25)).filter(ImageFilter.GaussianBlur(24))); c=Image.alpha_composite(c,sh)
    rim=Image.new('RGBA',src.size,(255,255,255,0)); rim.putalpha(pm.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))); c.alpha_composite(rim,(x,y))
    q=src.convert('RGBA'); q.putalpha(pm); c.alpha_composite(q,(x,y))
    ff.stdin.write(c.convert('RGB').tobytes())
    if i in (15,60,105,165,285): c.convert('RGB').save(f'chk_{i:03d}.jpg',quality=85)
ff.stdin.close(); ff.wait(); print('done',N)
