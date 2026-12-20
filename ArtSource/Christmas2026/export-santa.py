#!/usr/bin/env python3
"""Export flat vector frames to Unity's existing 2D sprite pipeline."""
from copy import deepcopy
from math import hypot, pi, sin
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'Assets' / 'Art'
ET.register_namespace('', 'http://www.w3.org/2000/svg')
SOURCE = ET.parse(HERE / 'santa-sleigh.svg').getroot()

# Coordinates are hand-keyed relative to the shoulder/hip, in a left-facing view.
# The six principal poses are reach, catch, push, fold, recover and reach again.
FRONT = (
    ((-13,20),(-27,44)), ((-5,24),(-9,52)), ((8,24),(16,51)),
    ((15,17),(33,31)), ((2,21),(20,25)), ((-13,18),(-20,39)),
)
HIND = (
    ((-18,15),(-5,31),(-19,48)), ((-9,17),(9,31),(7,51)),
    ((5,14),(24,28),(37,44)), ((10,11),(29,23),(46,33)),
    ((-8,17),(10,30),(-1,42)), ((-23,12),(-14,29),(-34,38)),
)
NS = '{http://www.w3.org/2000/svg}'
FLIGHT_FRAMES = 8

def track(keys, t):
    position = (t % 1) * len(keys)
    i = int(position)
    u = position - i
    return [(x+(nx-x)*u, y+(ny-y)*u)
            for (x,y),(nx,ny) in zip(keys[i],keys[(i+1)%len(keys)])]

def outline(centers, widths):
    left, right = [], []
    for i, ((x,y), w) in enumerate(zip(centers,widths)):
        x0,y0 = centers[max(i-1,0)]
        x1,y1 = centers[min(i+1,len(centers)-1)]
        d = max(hypot(x1-x0,y1-y0),1)
        nx,ny = (y0-y1)/d, (x1-x0)/d
        left.append((x+nx*w,y+ny*w))
        right.append((x-nx*w,y-ny*w))
    return left, right[::-1]

def polygon(points):
    return ' '.join(f'{x:.2f},{y:.2f}' for x,y in points)

def draw_leg(group, hip, pose, near, hind):
    hx,hy = hip
    centers = [(hx,hy)] + [(hx+x,hy+y) for x,y in pose]
    lx,ly = centers[-1]
    px,py = centers[-2]
    d = max(hypot(lx-px,ly-py),1)
    # A small sloped hoof, not a horizontal end cap or rounded paw.
    swing = (lx-px)/d
    edge_a, edge_b = outline(centers,
        ([11,8,4.1,3.5] if hind else [8,5.3,3.4]) if near else
        ([9,6.6,3.8,3.0] if hind else [7,4.6,3.0]))
    fur = '#b97a51' if near else '#936044'
    ink = '#392832' if near else '#513735'
    ET.SubElement(group,NS+'polygon',points=polygon(edge_a+edge_b),fill=fur,stroke='none')
    # Keep the root open: no dark seam across the attachment to the body.
    for edge in (edge_a,edge_b):
        ET.SubElement(group,NS+'polyline',points=polygon(edge),fill='none',stroke=ink,**{'stroke-width':'2.8'})
    toe = -2.7 + 2.8*swing
    hoof=[(lx-4,ly-3),(lx+4,ly-2),(lx+4+toe,ly+5),(lx-5+toe,ly+5)]
    ET.SubElement(group,NS+'polygon',points=polygon(hoof),fill='#402c30' if near else '#523c37',
                  stroke=ink,**{'stroke-width':'2.2'})
    if near:
        ET.SubElement(group,NS+'path',d=f'M{lx-3+toe:.2f},{ly+3:.2f}l3 .2',stroke='#895748',
                      **{'stroke-width':'1.5'})

def animate_deer(g,state,level):
    for key, base, offset in [('reindeerFront','translate(40 64) scale(1.33 1.12)',0),
                              ('reindeerRear','translate(335 82) scale(1.23 1.08)',.15)]:
        deer = deepcopy(g['deer'])
        deer.attrib.pop('id', None)
        phase = (level+offset) if state == 'fly' else (.68+offset if state == 'shock' else .10+offset)
        for legs in list(deer.iter()):
            leg_id = legs.attrib.pop('id', None)
            if leg_id not in ('farLegs','nearLegs'):
                continue
            near = leg_id == 'nearLegs'
            legs[:] = []
            stride = phase+(0 if near else .22)
            draw_leg(legs,(179,210) if near else (163,207),track(HIND,stride+.13),near,True)
            draw_leg(legs,(105,212) if near else (94,208),track(FRONT,stride),near,False)
        container = g[key]
        container[:] = [deer]
        bob = sin(2*pi*phase) if state == 'fly' else 0
        container.set('transform',f'{base} translate(0 {bob*3:.2f}) rotate({bob*2:.2f} 120 195)')

def pose(state, level):
    root = deepcopy(SOURCE)
    g = {element.get('id'): element for element in root.iter() if element.get('id')}
    a = sin(level * pi / 2)
    animate_deer(g,state,level)
    if state == 'fly':
        angle = 2*pi*level
        g['head'].set('transform', f'rotate({-2*sin(angle):.2f} 758 214)')
        g['sack'].set('transform', f'rotate({3*sin(angle):.2f} 877 269)')
        g['arm'].set('transform', f'rotate({-4*sin(angle):.2f} 701 241)')
    elif state == 'drop':
        g['arm'].set('transform', f'rotate({-80*a:.2f} 706 236)')
        g['head'].set('transform', f'rotate({5*a:.2f} 758 214)')
        g['sack'].set('transform', f'rotate({-6*a:.2f} 877 269)')
    elif state == 'shock':
        g['head'].set('transform', f'rotate({-12*a:.2f} 758 214) translate(0 {-8*a:.2f})')
        g['arm'].set('transform', f'rotate({28*a:.2f} 706 236)')
        g['sack'].set('transform', f'rotate({8*a:.2f} 877 269)')
        g['impact'].set('display','inline')
        g['impact'].set('opacity', str(.35 + .65*a))
        g['eyes'].set('d', 'M702 148l9 10m0-10-9 10m40-11 9 10m0-10-9 10')
        g['mouth'].set('d','M734 180c-8 0-8 14 0 14s8-14 0-14z')
    return root

frames = [('fly', f'sa{i+1}', i/FLIGHT_FRAMES, 1283, 541) for i in range(FLIGHT_FRAMES)]
frames += [('shock', f'shock{i+1 if i else ""}', i/4, 1299, 626) for i in range(5)]
frames += [('drop', f'SantaGiftDrop{i+1}', i/4, 1283, 541) for i in range(5)]
with TemporaryDirectory() as tmp:
    svg = Path(tmp) / 'frame.svg'
    for state, name, level, width, height in frames:
        frame = pose(state, level)
        if state == 'shock':
            # Retain the same pixel scale and center on the taller original shock canvas.
            extra = (height * 960 / width - 405) / 2
            frame.set('viewBox', f'0 {-extra:.4f} 960 {405 + extra*2:.4f}')
        ET.ElementTree(frame).write(svg, encoding='utf-8', xml_declaration=True)
        subprocess.run(['inkscape', str(svg), '--export-area-page',
                        f'--export-width={width}', f'--export-height={height}',
                        f'--export-filename={ART / (name + ".png")}'], check=True)
