from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
r=json.loads(Path('verified_results.json').read_text())
h=r['holdout']
W,H=1200,1500
bg='#F6F4EE'; ink='#141F29'; muted='#53616C'; teal='#007C73'; coral='#B94836'; gray='#637888'; light='#DDDCD5'; white='#FFFFFF'
im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
base='/usr/share/fonts/truetype/artifacts/'
def font(size,bold=False,display=False):
    return ImageFont.truetype(base+('space-grotesk/SpaceGrotesk_' if display else 'inter/Inter_')+('700Bold.ttf' if bold else '400Regular.ttf'),size)
def text(x,y,s,size=28,color=ink,bold=False,display=False,anchor=None):
    d.text((x,y),s,font=font(size,bold,display),fill=color,anchor=anchor)
def line(x1,y1,x2,y2,fill=light,width=2):d.line((x1,y1,x2,y2),fill=fill,width=width)
def bar(x,y,w,maxv,v,color):
    d.rectangle((x,y,x+w,y+22),fill='#E4E3DC')
    if v>0:d.rectangle((x,y,x+w*v/maxv,y+22),fill=color)
# Header
d.rectangle((0,0,W,18),fill=teal)
text(65,58,'OPERATIONS LAB  /  RETAIL CHECKOUT',25,teal,True)
text(1135,58,'02',25,muted,True,anchor='ra')
text(65,115,'The Boxing Day',76,ink,True,True)
text(65,199,'queue problem.',76,ink,True,True)
text(65,309,'Five available tills. Three permanently staffed.',31,muted)
text(65,351,'When should two employees switch to checkout?',31,muted)
# One outcome hero
d.rectangle((65,425,1135,583),fill='#DCEEEA')
text(90,448,'47.0%',63,ink,True,True)
text(346,464,'→',47,teal,True)
text(433,448,'2.6%',63,teal,True,True)
text(93,525,'Average share waiting >5 minutes',27,ink,True)
line(797,448,797,558,'#AACBC4')
text(823,451,'79%',56,teal,True,True)
text(823,516,'less extra till time',24,ink)
text(823,545,'vs fixed five',24,ink)
# Comparison table with bars, separate axes
text(65,631,'Which staffing rule works best?',42,ink,True,True)
text(65,690,'500 unseen simulated days • average outcomes per day',25,muted)
text(65,750,'Staffing rule',25,muted,True)
text(405,750,'Waiting >5 min',25,muted,True)
text(793,750,'Extra till staff time',25,muted,True)
text(405,786,'0–50%',22,muted)
text(793,786,'0–500 min',22,muted)
rows=[('Fixed 3','3 staffed at all times','fixed3',coral),
      ('Reactive 3–5','Redeploy as queues build','adaptive',teal),
      ('Fixed 5','5 staffed at all times','fixed5',gray)]
for idx,(title,subtitle,key,c) in enumerate(rows):
    y=839+idx*119
    v=h[key]
    if key=='adaptive':d.rectangle((53,y-14,1147,y+96),fill='#E7F0EC')
    text(65,y,title,33,ink,True)
    text(65,y+44,subtitle,22,muted)
    bar(405,y+15,262,50,v['mean_late_pct'],c)
    text(405,y+48,f"{v['mean_late_pct']:.1f}%",29,c,True)
    bar(793,y+15,262,500,v['mean_extra_min'],c)
    text(793,y+48,f"{v['mean_extra_min']:.0f} min",29,c,True)
    if idx!=2: line(65,y+103,1135,y+103)
# Bottom limit 
line(65,1195,1135,1195,teal,3)
text(65,1216,'The target: 95% wait five minutes or less',30,ink,True,True)
text(65,1262,'416 / 500',43,teal,True,True)
text(350,1269,'days met the target with reactive staffing.',28,ink)
text(65,1322,'At 150 arrivals/hour, even five staffed tills averaged',25,muted)
text(65,1355,'8.6% of customers waiting over five minutes in stress tests.',25,muted)
line(65,1409,1135,1409)
text(65,1429,'Synthetic discrete-event simulation • NOT observed Boxing Day data',23,ink,True)
text(65,1463,'120/hr peak, mean service 2 min, 2 min setup, min. 15 min deployment.',21,muted)
im.save('Boxing_Day_Queue_Analysis.png',optimize=True)
