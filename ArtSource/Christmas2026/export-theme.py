#!/usr/bin/env python3
"""Draw editable, flat SVG artwork and export Unity sprite images using Inkscape."""
from pathlib import Path
from random import Random
import subprocess
import re
import sys

HERE=Path(__file__).resolve().parent
SRC=HERE/'theme'
ART=HERE.parents[1]/'Assets'/'Art'
INK='#312733'; DARK='#162a32'; MID='#203c45'
SNOW='#f6eee0'; ICE='#bbd2cb'; GOLD='#f6c57a'; FIR='#256653'; PINE='#194b46'; RED='#a83348'
FONT='DejaVu Sans'
art={}

def roundrect(x,y,w,h,r,c, stroke='none', sw=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'

def path(d,c,stroke='none',sw=0):
    return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'

def oval(x,y,rx,ry,c,stroke='none',sw=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'

def text(x,y,s,size=40,c=SNOW,w=700,family=FONT,spacing=0):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{w}" letter-spacing="{spacing}" text-anchor="middle" fill="{c}">{s}</text>'

def gleam(x,y,r,c=GOLD):
    return path(f'M{x-r} {y}q{r} 0 {r} {-r}q0 {r} {r} {r}q{-r} 0 {-r} {r}q0 {-r} {-r} {-r}Z',c)

def pine(ornaments=True):
    body=roundrect(245,592,74,137,16,'#7d5247',INK,10)
    for top,left,right,y in [(280,15,545,641),(151,68,492,490),(33,131,430,339)]:
        shape=f'M280 {top}Q{left+44} {y-82} {left} {y-23}Q280 {y+38} {right} {y-23}Q{right-43} {y-95} 280 {top}Z'
        body+=path(shape,FIR if top!=151 else PINE,INK,10)
        body+=path(f'M{left+23} {y-27}q63 27 131 13t126 8t131-11t{right-left-449} -13q-39 45-90 28t-128 7t-126-6t-44-26z',SNOW)
    if ornaments:
        body+=path('M142 390q145 52 275-13m-341 148q198 60 408-10','none',GOLD,7)
        for x,y,c in [(166,403,RED),(210,442,GOLD),(336,433,'#ac5b55'),(396,399,GOLD),(125,554,GOLD),(208,569,RED),(325,575,GOLD),(425,549,RED),(249,299,GOLD),(311,325,RED)]:
            body+=oval(x,y,13,15,c,INK,3)+oval(x-3,y-4,4,5,SNOW)
        body+=gleam(280,47,39)+gleam(280,47,17,SNOW)
    return oval(280,729,256,25,ICE)+body

def house(c, roof, chim, doorx):
    b=oval(450,799,430,26,ICE)+roundrect(140,393,628,383,17,c,INK,13)
    b+=path('M150 715h604v53H150z','#c38d6b')
    for y in (447,500,553,607,660):
        b+=path(f'M151 {y}H754','none','#ba8669',3)
    b+=roundrect(chim-71,57,142,277,9,'#7c4345',INK,11)
    for y in (112,158,204,250):
        b+=path(f'M{chim-66} {y}h132 M{chim+(23 if y%4 else -22)} {y}v45','none','#a86959',5)
    b+=roundrect(chim-76,46,152,44,8,INK,INK,6)
    b+=roundrect(chim-59,51,118,24,6,'#51343c')
    b+=path(f'M{chim-76} 59h17v14h118V59h17v30h-152z',SNOW)
    b+=path('M70 437L447 78l378 359Z',roof,INK,17)
    b+=path('M105 421L447 105l338 316','none','#e09a77',8)
    for y,start,end in [(251,333,559),(298,273,620),(345,228,670),(392,179,716)]:
        b+=path(f'M{start} {y}H{end}','none','#663645',5)
    b+=path('M62 429L438 74q10-12 21 0l376 355q-7 34-41 20L448 126 103 451q-32 13-41-22z',SNOW,INK,10)
    b+=path('M109 425L443 111q6-7 13 0l339 316','none',ICE,7)
    b+=oval(448,293,59,64,INK)+oval(448,293,46,50,GOLD)
    b+=path('M447 246v94m-42-48h86','none','#93604d',8)
    b+=roundrect(doorx,556,130,209,26,'#835047',INK,8)
    b+=roundrect(doorx+12,574,105,139,18,'#a76b55')
    b+=oval(doorx+94,706,8,8,GOLD)
    b+=oval(doorx+65,626,32,32,PINE,INK,3)+oval(doorx+65,626,17,17,'#a76b55')+oval(doorx+68,650,7,6,RED)
    for x in ([223,547] if doorx>325 else [409,584]):
        b+=roundrect(x,546,108,129,17,INK)+roundrect(x+8,554,92,111,12,GOLD)
        b+=path(f'M{x+54} 557v105 M{x+9} 606h88','none','#a04d48',6)
        b+=roundrect(x-12,660,131,21,7,SNOW,INK,4)
    b+=path('M138 763q45-19 102-2t101-3q39-11 82 3t85-3t124 4q66-23 131 1v20H138z',SNOW)
    return b

def present():
    return (path('M28 119l123-35 132 37-11 165-112 35L34 282Z',RED,INK,8)+
            path('M152 142l131-21-11 165-112 35Z','#852d45',INK,7)+
            path('M22 116l129-38 137 39-4 48-125 39-135-39Z','#c94a56',INK,8)+
            path('M124 91l133 43-4 41-29 10 4-44-135-42Z',GOLD)+
            path('M206 92L81 136l5 160 25 8-6-158 127-46Z',GOLD)+
            path('M160 203l-34-12 3 118 31 11Z','#f7b561')+
            path('M151 84C72 93 57 43 83 31c28-14 53 20 68 53Zm1 0c13-39 54-62 73-42 23 25-17 46-73 42Z',GOLD,INK,7)+
            oval(152,84,17,12,'#ffe0a0',INK,5)+gleam(62,220,10,'#ffd6a0')+gleam(195,245,11,'#ffd6a0'))

def label_placard(x,y,w,label):
    return roundrect(x,y,w,54,10,DARK,INK,5)+roundrect(x+8,y+8,w-16,38,5,'none','#ad8159',2)+text(x+w/2,y+36,label,22,GOLD,700,spacing=2.6)

def wreath(x,y,r):
    b=oval(x,y,r,r,PINE,INK,3)+oval(x,y,r*.57,r*.59,'#a57559')
    for dx,dy in [(0,-.73),(.72,-.14),(-.69,-.30),(.43,.53),(-.42,.55)]:
        b+=oval(x+dx*r,y+dy*r,r*.11,r*.14,GOLD)
    b+=path(f'M{x} {y+r*.62}q{-r*.7} {-r*.45} {-r*.63} {r*.18}q{r*.26} {r*.13} {r*.63} {-r*.18}q{r*.62} {r*.52} {r*.68} 0q{-r*.23} {-r*.34} {-r*.68} 0Z',RED)
    return b

def lantern(x,y,sc=1):
    return f'<g transform="translate({x} {y}) scale({sc})">'+(
        path('M-24 0q0-22 24-22t24 22','none','#a87956',5)+
        path('M-29 3l29-14L29 3 22 10h-44z',INK)+
        roundrect(-22,10,44,54,7,GOLD,INK,5)+
        path('M0 11v53m-25 0h50','none',INK,4)+
        roundrect(-26,64,52,9,3,'#855d4b',INK,3))+'</g>'

def shelf(x,y,label,colors):
    b=roundrect(x,y,158,142,11,INK)+roundrect(x+7,y+7,144,126,7,'#f6cc85')
    b+=roundrect(x+16,y+70,126,45,5,'#ac7454')
    for idx,c in enumerate(colors):
        fx=x+28+idx*40
        b+=roundrect(fx,y+55,24,31,5,c,INK,2)+path(f'M{fx+12} {y+56}v29','none','#eaca83',3)
    b+=path(f'M{x+79} {y+8}v47 M{x+6} {y+57}h146','none','#77513f',5)
    return b

def village_house(style):
    # Decorative variation on the same measured 909×844 roof and chimney footprint.
    base,roof={
        'bakery':('#dab086','#9d3a4b'),
        'post':('#a3bcb4','#344f69'),
        'clock':('#d6b58c','#506149'),
        'candy':('#d99b8a','#9d4460')
    }[style]
    b=house(base,roof,670,385)
    if style=='bakery':
        b+=label_placard(300,427,285,'PINE BAKERY')
        b+=shelf(174,562,'bakes',['#ae6249','#874841','#f2d5a0'])
        b+=shelf(594,562,'bread',['#97463e','#d49a5c','#754c41'])
        for x in (158,577):
            b+=roundrect(x,517,186,55,11,SNOW,INK,4)
            for j in range(4): b+=roundrect(x+12+j*44,519,23,53,4,RED)
            for j in range(6): b+=oval(x+17+j*30,566,14,6,RED if j%2 else SNOW)
        b+=lantern(361,602,.43)+lantern(544,602,.43)
    elif style=='post':
        b+=label_placard(276,426,350,'NORTH POLE POST')
        b+=wreath(448,294,53)
        b+=roundrect(592,595,100,79,16,RED,INK,6)+path('M600 613l42 24 41-24','none',GOLD,5)
        b+=roundrect(630,675,23,85,6,'#795545',INK,4)
        for x in (226,568,740): b+=path(f'M{x} 485v37','none','#617f79',4)
        b+=lantern(345,600,.55)+lantern(549,600,.55)
    elif style=='clock':
        b+=label_placard(288,425,324,'CLOCKMAKER')
        b+=oval(448,293,63,67,INK)+oval(448,293,50,54,SNOW)
        for x,y in [(448,255),(485,293),(448,332),(411,293)]: b+=oval(x,y,3,3,'#8a5748')
        b+=path('M448 271v23l21 15','none',INK,6)+oval(448,293,4,4,GOLD)
        for x in (166,727):b+=path(f'M{x} 423v333','none','#8f624c',17)
        b+=path('M167 490H732m-558 8l70 47m485-49-71 50','none','#8f624c',13)
        b+=lantern(354,573,.55)+lantern(541,573,.55)
    else:
        b+=label_placard(270,428,360,'PEPPERMINT HOUSE')
        for x in [169,721]:
            b+=roundrect(x,508,24,226,9,SNOW,INK,4)
            for y in range(522,730,34):b+=path(f'M{x+3} {y}l18-10v13l-18 10Z',RED)
        for x in (235,610):
            b+=oval(x+29,623,30,32,GOLD,INK,4)
            b+=path(f'M{x+29} 598q23 10 13 25t-24 13 M{x+5} 625q15-19 25-5t5 25','none',RED,5)
        b+=wreath(447,295,55)+lantern(356,597,.5)+lantern(544,597,.5)
    return b

def sleigh_silhouette():
    inner = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', (HERE/'santa-sleigh.svg').read_text(), flags=re.S)
    return '<g transform="translate(318 243) scale(-.265 .265)">'+inner+'</g>'

def menu_details():
    b=''
    for x,y,z in [(112,493,.20),(978,491,.21),(1181,434,.24)]:
        b+=f'<g transform="translate({x} {y}) scale({z})">'+pine(False)+'</g>'
    b+='<g transform="translate(919 466) scale(.225)">'+village_house('post')+'</g>'
    b+='<g transform="translate(1161 502) scale(.20)">'+village_house('bakery')+'</g>'
    b+=sleigh_silhouette()
    b+=path('M0 34q115 55 262 15M1020 49q119 37 260-17','none','#47635d',2)
    for x,y,c in [(28,47,GOLD),(60,59,'#d88175'),(92,64,'#d5d8ab'),(121,68,GOLD),(152,68,'#b86d73'),(183,64,GOLD),(216,58,'#c7d5ad'),
                  (1043,57,GOLD),(1073,64,'#b86d73'),(1105,67,GOLD),(1136,64,'#d5d8ab'),(1168,57,'#d88175'),(1200,48,GOLD),(1234,39,'#d5d8ab')]:
        b+=roundrect(x-2,y-2,4,7,1,'#646b51')+oval(x,y+8,4,6,c)
    b+=lantern(117,543,.68)+lantern(891,593,.68)+lantern(1172,648,.65)
    for x,y in [(288,651),(345,681),(805,653),(872,623),(1006,681),(1120,692)]:
        b+=path(f'M{x-12} {y}q12-4 27 0m-20 6q6-3 14 0','none','#6b908d',1.7)
    return b

def skyline(mode):
    s=roundrect(0,0,1280,720,0,DARK)
    s+=path('M0 480Q199 396 433 452t440-2t407-32v302H0z','#1b333c')
    rnd=Random(91)
    for i in range(43):
        x=rnd.randint(24,1256);y=rnd.randint(25,514)
        if mode=='menu' and 295<x<985 and 72<y<560: continue
        r=rnd.choice([1.4,2,2.4,3.1])
        s+=oval(x,y,r,r,rnd.choice(['#7f9f9d','#9eb9b1','#e7dfc2']))
    moonx,moony=(1046,136) if mode!='menu' else (205,147)
    s+=oval(moonx,moony,40,40,'#e7d2a8')+oval(moonx+15,moony-12,37,37,DARK)
    for x,y,r in [(84,156,5),(311,83,5),(980,225,7),(1144,240,5),(1190,71,6),(866,125,4),(103,354,4)]:
        s+=gleam(x,y,r,'#b9c6b0')
    s+=path('M0 553l104-67 81 31 131-87 151 111 96-61 113 67 174-95 102 80 89-43 239 96v135H0Z','#294751')
    s+=path('M0 617l159-66 127 55 157-43 202 36 127-43 110 35 170-52 228 67v114H0Z','#37565d')
    for x,y,sz in [(55,608,36),(108,606,29),(184,625,23),(1130,606,30),(1180,595,45),(1240,620,29)]:
        s+=path(f'M{x} {y-sz*1.6}l{-sz} {sz*1.6}h{sz*2}Z','#223f44')
    s+=path('M0 672q169-22 293 3t288 4t281 3t418-33v71H0Z','#9dbab6')
    s+=path('M0 691q114-17 251 7t314 1t306-3t409-17v41H0Z','#d0dfd3')
    if mode=='menu':
        s+=menu_details()
        s+= '<g transform="translate(-68 449) scale(.34)">'+house('#b88565',RED,669,361)+'</g>'
        s+= '<g transform="translate(1069 474) scale(.27)">'+pine()+'</g>'
        s+= '<g transform="translate(913 593) scale(.23)">'+present()+'</g>'
        s+=text(640,89,'NORTH STAR EXPRESS',17,GOLD,700,spacing=6)
        s+=text(640,166,'Merry Christmas',74,SNOW,700,'DejaVu Serif')
        s+=path('M500 187h106m68 0h106','none','#9e795a',2)+gleam(640,187,9)
    return s

def panel():
    s=roundrect(14,13,972,681,45,DARK,INK,13)
    s+=roundrect(34,33,932,641,33,'#213e46','#b08462',3)
    for x in (69,931):
        for y in (64,638):s+=gleam(x,y,9)
    return s

def button(label,kind='primary'):
    bg,c=(RED,SNOW) if kind=='primary' else ('#244a4b',SNOW)
    b=roundrect(5,6,550,144,35,INK)+roundrect(8,6,542,134,31,bg,GOLD,4)
    b+=roundrect(17,15,523,115,23,bg,'#b48668',2)
    b+=text(280,88,label,42,c,700,spacing=1.5)
    return b

def cloud(storm=False):
    c='#465360' if storm else '#a9c5c2'; ste='#5f737d' if storm else '#d7e6dc'
    s=path('M34 132c-21-39 22-68 63-59 12-46 76-66 112-28 35-56 124-44 147 12 68-28 119 29 100 70-22 45-78 42-109 40H94q-48 1-60-35z',c,INK if storm else '#55767a',7 if storm else 4)
    s+=path('M106 101q28-26 61-11 18-33 56-23m56 18q46-19 75 9','none',ste,7)
    return s

art['house3.png']=((900,840),(979,910),house('#d7a178','#30594e',701,219))
art['house4.png']=((900,840),(909,844),house('#cea07e',RED,670,384))
art['Gift.png']=((311,333),(311,333),present())
for style in ('bakery','post','clock','candy'):
    art['NorthStarHouse'+style.title()+'.png']=((900,840),(909,844),village_house(style))
art['NorthStarPine.png']=((560,768),(564,768),pine())
art['NorthStarSky.png']=((1280,720),(1280,720),skyline('game'))
art['NorthStarLevelSelect.png']=((1280,720),(1280,720),skyline('select'))
art['NorthStarMenu.png']=((1280,720),(1536,864),skyline('menu'))
art['NorthStarPanel.png']=((1000,710),(900,639),panel())
art['NorthStarOver.png']=((760,494),(760,494),gleam(380,53,18)+text(380,198,'Flight',108,SNOW,700,'DejaVu Serif')+text(380,318,'ended',99,GOLD,700,'DejaVu Serif')+path('M205 384h350','none','#b88764',4))
for filename,label,kind in [('Start_btn.png','PLAY','primary'),('NorthStarSettings.png','SETTINGS','secondary'),('NorthStarQuit.png','QUIT','secondary'),
                            ('NorthStarRetry.png','TRY AGAIN','primary'),('NorthStarHome.png','MAIN MENU','secondary'),('NorthStarResume.png','RESUME','primary'),
                            ('NorthStarContinue.png','WATCH AD','secondary')]:
    art[filename]=((560,156),(560,156),button(label,kind))
for i in range(3):
    a=[.82,.92,1.0][i]
    art[f'NorthStarCloud{i+1}.png']=((480,240),[(1536,1024),(1536,1024),(862,558)][i],f'<g transform="translate(0 {10*i}) scale(1 {a})">'+cloud()+'</g>')
for i in range(3):
    bolt=path('M259 155l-53 77 39-9-33 73 91-102-47 10 29-49z',GOLD,INK,7)
    if i==1: bolt+=gleam(174,203,12)+gleam(320,225,11)
    if i==2: bolt+=gleam(161,196,21,SNOW)+gleam(332,222,16,SNOW)
    art['NorthStarStorm'+(str(i+1) if i else '')+'.png']=((480,310),(862,558),cloud(True)+bolt)
art['NorthStarPause.png']=((240,240),(240,240),roundrect(8,8,224,224,50,DARK,GOLD,8)+roundrect(75,63,29,114,8,SNOW)+roundrect(136,63,29,114,8,SNOW))
art['NorthStarJoystick.png']=((240,240),(240,240),oval(120,120,112,112,'#203e46',GOLD,7)+oval(120,120,82,82,'none','#71948d',3))
art['NorthStarJoystickThumb.png']=((240,240),(240,240),oval(120,120,103,103,'#d6c39b',INK,8)+oval(120,120,75,75,'#f5e7c9',GOLD,4)+gleam(120,120,31,'#9e7256'))

if __name__=='__main__':
    for filename, (view, size, body) in art.items():
        if len(sys.argv)>1 and filename not in sys.argv[1:]:continue
        v,w=view; export_w,export_h=size
        svg=SRC/(Path(filename).stem+'.svg')
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {v} {w}" width="{export_w}" height="{export_h}">{body}</svg>\n')
        subprocess.run(['inkscape',str(svg),'--export-area-page',f'--export-filename={ART/filename}'],check=True)
