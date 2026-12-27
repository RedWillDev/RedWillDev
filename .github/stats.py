"""Render the public GitHub calendar and a looping Ultron animation."""
from datetime import date
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

USER = 'RedWillDev'
BG = '#09111e'
ICE = '#78f6ef'
RED = '#ff344c'
COLORS = ['#1b2a3d', '#19616a', '#26a19e', '#53dcbd', '#b6ffdc']


def fetch(url):
    headers = {'User-Agent': 'RedWillDev-profile', 'Accept-Language': 'en-US'}
    if url.startswith('https://api.github.com/') and os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=30) as reply:
        return reply.read().decode()


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a and 'data-level' in a:
            self.days[a['id']] = (date.fromisoformat(a['data-date']), int(a['data-level']))
        if tag == 'tool-tip':
            self.tooltip = a.get('for')

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.tooltip = None

    def handle_data(self, data):
        if self.tooltip and 'contribution' in data:
            count = data.strip().split()[0].replace(',', '')
            self.counts[self.tooltip] = 0 if count == 'No' else int(count)


def data():
    calendar = Calendar()
    calendar.feed(fetch('https://github.com/users/' + USER + '/contributions'))
    days = sorted((day, level, calendar.counts[key]) for key, (day, level) in calendar.days.items())
    if len(days) not in (365, 366) or any(bool(level) != bool(count) for _, level, count in days):
        raise ValueError('Incomplete contribution calendar')
    url = 'https://api.github.com/users/' + USER
    user = json.loads(fetch(url))
    repos = json.loads(fetch(url + '/repos?per_page=100'))
    stars = sum(repo['stargazers_count'] for repo in repos if not repo['fork'])
    return days, user, stars


def robot(draw, y, angle, firing):
    # Mirrored metal plates, dark jaw and a lit core.
    def plate(points, color):
        for side in (-1, 1):
            draw.polygon([(76 + side*x, y + z) for x, z in points], fill=color)

    steel, light, dark = '#8598b1', '#d2e1ed', '#344257'
    plate([(0,41),(17,36),(38,42),(48,57),(31,61),(19,82),(0,86)], dark)
    plate([(0,47),(18,39),(36,46),(23,63),(6,68)], steel)
    plate([(0,53),(17,44),(23,46),(8,62)], light)
    plate([(0,65),(14,65),(23,75),(0,85)], '#121f30')
    plate([(20,42),(39,37),(49,47),(44,61),(29,54)], steel)
    plate([(22,43),(39,37),(47,45),(34,43)], light)
    for r, color in [(10,dark),(7,RED),(3,'#fff5dc')]:
        draw.ellipse((76-r,y+60-r,76+r,y+60+r),fill=color)
    plate([(0,0),(13,2),(22,12),(21,30),(10,46),(0,49)], steel)
    plate([(0,1),(12,2),(20,13),(10,10),(0,16)], light)
    plate([(0,15),(21,10),(18,24),(0,29)], '#111827')
    plate([(2,18),(18,14),(12,21),(3,22)], RED)
    plate([(4,18),(14,16),(9,19),(4,20)], '#fff1cb')
    plate([(20,18),(28,11),(26,26),(16,37),(16,27)], dark)
    plate([(19,19),(26,13),(22,25)], light)
    plate([(0,23),(14,25),(11,34),(0,31)], steel)
    plate([(0,30),(14,29),(8,38),(0,40)], '#101827')
    for offset in range(-8,9,4):
        draw.line((76+offset,y+32,76+offset,y+36),fill=RED,width=2)
    plate([(0,41),(14,36),(8,46),(0,49)], light)
    origin = (113, y+52)
    hand = (round(origin[0]+45*math.cos(angle)),round(origin[1]+45*math.sin(angle)))
    for width,color in [(22,dark),(15,steel),(5,light)]:
        draw.line((origin,hand),fill=color,width=width)
    for radius,color in [(13,dark),(10,steel),(6,RED),(3,'white')]:
        x,z = hand
        draw.ellipse((x-radius,z-radius,x+radius,z+radius),fill=color)
    if firing:
        draw.ellipse((x-8,z-8,x+8,z+8),fill='#fff5ed',outline=RED,width=3)
    return hand


def render(days, user, stars):
    base = Image.new('RGB',(960,220),BG)
    draw = ImageDraw.Draw(base)
    font_path = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    if not font_path.exists():
        font_path = Path('C:/Windows/Fonts/arialbd.ttf')

    def label(x,y,text,size,color=ICE):
        font = ImageFont.truetype(str(font_path),size)
        draw.text((x,y),text,font=font,fill=color,anchor='lm')
        return draw.textlength(text,font=font)

    total = sum(day[2] for day in days)
    stats = [(total,'CONTRIBUTIONS'),(user['public_repos'],'DÉPÔTS PUBLICS'),
             (stars,'ÉTOILES'),(user['followers'],'ABONNÉS')]
    for x,(number,name) in zip((28,312,561,767), stats):
        width = label(x,30,str(number),29,'white')
        label(x+width+12,31,name,15)
    draw.line((24,57,936,57),fill='#31455c')
    months = 'JAN FÉV MAR AVR MAI JUN JUL AOÛ SEP OCT NOV DÉC'.split()
    targets = []
    start = days[0][0]
    for day,level,count in days:
        offset = (day-start).days + (start.weekday()+1)%7
        x,y = 190+14*(offset//7),91+14*(offset%7)
        if day.day == 1 and x < 918:
            label(x,76,months[day.month-1],12,'#9dacbe')
        draw.rounded_rectangle((x,y,x+10,y+10),2,fill=COLORS[level])
        if count:
            targets.append((x+5,y+5))
    label(190,201,'12 MOIS  /  '+days[-1][0].strftime('%d.%m.%Y'),13,'#a9b8cb')
    for i,color in enumerate(COLORS):
        draw.rounded_rectangle((866+14*i,196,876+14*i,206),2,fill=color)
    if not targets:
        targets = [(923,138)]
    shots = [targets[round((len(targets)-1)*i/5)] for i in range(6)]
    frames = []
    for i in range(72):
        phase = i%12
        x,y = shots[i//12]
        frame = base.copy()
        draw = ImageDraw.Draw(frame)
        top = 96+round(6*math.cos(i*math.tau/24))
        angle = math.atan2(y-top-52,x-113)
        hand = robot(draw,top,angle,2<=phase<=6)
        if 2<=phase<=6:
            head = min(1,(phase-1)/3)
            tail = max(0,(phase-3)/3)
            def point(t):
                return (round(hand[0]+(x-hand[0])*t),round(hand[1]+(y-hand[1])*t))
            for width,color in [(7,'#8e173b'),(4,RED),(2,'#fff7c0')]:
                draw.line((point(tail),point(head)),fill=color,width=width)
        if 4<=phase<=10:
            radius = (phase-3)*3
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=RED,width=2)
            if phase<7:
                draw.ellipse((x-6,y-6,x+6,y+6),fill='white')
            for j in range(8):
                theta = j*math.pi/4
                dx,dy = math.cos(theta),math.sin(theta)
                draw.line((x+dx*radius,y+dy*radius,x+dx*(radius+6),y+dy*(radius+6)),fill='#ffac44',width=2)
        frames.append(frame)
    frames[0].save('ultron.gif',save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True)


if __name__ == '__main__':
    render(*data())
