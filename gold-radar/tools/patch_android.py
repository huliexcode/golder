import os,re,sys,glob
from PIL import Image,ImageDraw
A=sys.argv[1]  # android dir
RES=os.path.join(A,'app/src/main/res')
BG=(15,17,21,255);GOLD=(224,180,76,255);DARK=(15,17,21,255)
def icon(size,shape='square',content=1.0,transparent=False):
    S=size*4
    im=Image.new('RGBA',(S,S),(0,0,0,0) if transparent else BG)
    d=ImageDraw.Draw(im)
    r=S*0.5*0.72*content
    c=S/2
    d.ellipse([c-r,c-r,c+r,c+r],fill=GOLD)
    # rising chart line inside circle
    pts=[(-0.62,0.40),(-0.30,0.08),(-0.08,0.26),(0.20,-0.18),(0.55,-0.48)]
    P=[(c+x*r,c+y*r) for x,y in pts]
    w=max(2,int(r*0.15))
    d.line(P,fill=DARK,width=w,joint='curve')
    for p in (P[0],P[-1]):d.ellipse([p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2],fill=DARK)
    # arrow head at end
    x,y=P[-1];a=r*0.30
    d.polygon([(x+a*0.55,y-a*0.55),(x-a*0.55,y-a*0.5),(x+a*0.5,y+a*0.6)],fill=DARK)
    im=im.resize((size,size),Image.LANCZOS)
    if shape=='round':
        m=Image.new('L',(size,size),0);ImageDraw.Draw(m).ellipse([0,0,size-1,size-1],fill=255)
        o=Image.new('RGBA',(size,size),(0,0,0,0));o.paste(im,(0,0),m);im=o
    return im
legacy={'mdpi':48,'hdpi':72,'xhdpi':96,'xxhdpi':144,'xxxhdpi':192}
for dn,s in legacy.items():
    d=os.path.join(RES,'mipmap-'+dn)
    icon(s,'square',1.15).save(os.path.join(d,'ic_launcher.png'))
    icon(s,'round',1.15).save(os.path.join(d,'ic_launcher_round.png'))
    icon(s*9//4,'square',0.85,True).save(os.path.join(d,'ic_launcher_foreground.png'))
for f in glob.glob(os.path.join(RES,'drawable*/ic_launcher_foreground.xml')):os.remove(f)
open(os.path.join(RES,'values/ic_launcher_background.xml'),'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0f1115</color>\n</resources>\n')
bgx=os.path.join(RES,'drawable/ic_launcher_background.xml')
if os.path.exists(bgx):os.remove(bgx)
for f in glob.glob(os.path.join(RES,'drawable*/splash.png')):
    w,h=Image.open(f).size
    im=Image.new('RGBA',(w,h),BG);ic=icon(int(min(w,h)*0.28),'square',1.15,False)
    im.paste(ic,((w-ic.width)//2,(h-ic.height)//2));im.convert('RGB').save(f)
# colors
cp=os.path.join(RES,'values/colors.xml')
open(cp,'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="colorPrimary">#0f1115</color>\n    <color name="colorPrimaryDark">#0f1115</color>\n    <color name="colorAccent">#e0b44c</color>\n</resources>\n')
# styles
sp=os.path.join(RES,'values/styles.xml');s=open(sp).read()
extra='''
        <item name="android:statusBarColor">#0f1115</item>
        <item name="android:navigationBarColor">#0f1115</item>
        <item name="android:windowBackground">#0f1115</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:windowLightNavigationBar">false</item>
'''
s=s.replace('<item name="android:background">@null</item>','<item name="android:background">@null</item>'+extra,1)
s=s.replace('<item name="android:background">@drawable/splash</item>','<item name="android:background">@drawable/splash</item>\n        <item name="android:statusBarColor">#0f1115</item>\n        <item name="android:navigationBarColor">#0f1115</item>',1)
open(sp,'w').write(s)
# manifest
mp=os.path.join(A,'app/src/main/AndroidManifest.xml');m=open(mp).read()
if 'screenOrientation' not in m:
    m=m.replace('android:launchMode="singleTask"','android:launchMode="singleTask"\n            android:screenOrientation="portrait"',1)
open(mp,'w').write(m)
# gradle: version + signing
gp=os.path.join(A,'app/build.gradle');g=open(gp).read()
vc=os.environ.get('VC','1');vn=os.environ.get('VN','1.0')
g=g.replace('versionCode 1','versionCode '+vc).replace('versionName "1.0"','versionName "'+vn+'"')
g+='''
android {
    signingConfigs {
        radar {
            storeFile file("${rootProject.projectDir}/../radar.keystore")
            storePassword "goldradar"
            keyAlias "radar"
            keyPassword "goldradar"
        }
    }
    buildTypes {
        release { signingConfig signingConfigs.radar }
    }
}
'''
open(gp,'w').write(g)
print('patched')
