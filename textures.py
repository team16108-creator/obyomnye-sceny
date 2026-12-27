from PIL import Image,ImageDraw,ImageFilter
import random,math
random.seed(3)
for k in range(4):
    im=Image.new('RGB',(900,1200),(236,228,210));d=ImageDraw.Draw(im);y=90
    if k!=1:
        d.rectangle((300,y,600,y+16),fill=(60,55,52));y+=60
    while y<1080:
        x=90+(50 if random.random()<.25 else 0);end=random.choice([810,810,800,500])
        while x<end:
            w=random.randint(18,85);d.rounded_rectangle((x,y,min(x+w,end),y+11),4,fill=(88,82,78));x+=w+12
        y+=27 if random.random()<.85 else 55
    if k in(1,2):
        p=[(560+i*7,1090+18*math.sin(i*.9)*math.cos(i*.31)) for i in range(34)];d.line(p,fill=(40,50,120),width=5)
    im.filter(ImageFilter.GaussianBlur(.7)).save(f'tex/p{k}.png')
S=700;im=Image.new('RGBA',(S,S),(150,22,34,0));d=ImageDraw.Draw(im);c=(150,22,34,235)
d.ellipse((30,30,670,670),outline=c,width=34);d.ellipse((95,95,605,605),outline=c,width=12);d.line([(210,360),(315,465),(500,245)],fill=c,width=62,joint='curve')
px=im.load()
for _ in range(26000):
    x,y=random.randrange(S),random.randrange(S)
    for a in range(random.randint(1,3)):
        if x+a<S: r=px[x+a,y];px[x+a,y]=(r[0],r[1],r[2],int(r[3]*.35))
im.rotate(-14).save('tex/st.png')
