#!/usr/bin/env python3
"""Export flat vector frames to Unity's existing 2D sprite pipeline."""
from copy import deepcopy
from math import cos, pi, sin
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'Assets' / 'Art'
ET.register_namespace('', 'http://www.w3.org/2000/svg')
SOURCE = ET.parse(HERE / 'santa-sleigh.svg').getroot()

def pose(state, level):
    root = deepcopy(SOURCE)
    g = {element.get('id'): element for element in root.iter() if element.get('id')}
    a = sin(level * pi / 2)
    if state == 'fly':
        angle = 2 * pi * level
        # Both pairs articulate at the knees, with offset strides for the two deer.
        ns = '{http://www.w3.org/2000/svg}'
        for key, base, phase in [('reindeerFront', 'translate(40 64) scale(1.33 1.12)', angle),
                                 ('reindeerRear', 'translate(335 82) scale(1.23 1.08)', angle + .8)]:
            deer = deepcopy(g['deer'])
            deer.attrib.pop('id', None)
            for legs in list(deer.iter()):
                leg_id = legs.attrib.pop('id', None)
                if leg_id not in ('farLegs', 'nearLegs'):
                    continue
                is_near = leg_id == 'nearLegs'
                legs[:] = []
                fur = '#bc7649' if is_near else '#885238'
                for hip, delay, hind in [((102,216),0,False),((176,219),2.15,True)]:
                    phase_limb = phase + delay + (0 if is_near else 1.25)
                    reach = sin(phase_limb)
                    tuck = (1+cos(phase_limb))/2
                    hx,hy=hip
                    kx=hx + (11 if hind else -9) + 13*reach
                    ky=hy+22+5*(1-tuck)
                    fx=hx + (24 if hind else -18) + 29*reach
                    fy=hy+54-26*tuck
                    limb=f'M{hx} {hy} Q{kx:.2f} {ky:.2f} {fx:.2f} {fy:.2f}'
                    ET.SubElement(legs,ns+'path',d=limb,fill='none',stroke='#302431',**{'stroke-width':'16'})
                    ET.SubElement(legs,ns+'path',d=limb,fill='none',stroke=fur,**{'stroke-width':'10'})
                    ET.SubElement(legs,ns+'path',d=f'M{fx-4:.2f} {fy-1:.2f}h9',fill='none',stroke='#3b2932',**{'stroke-width':'10'})
            container=g[key]
            container[:] = [deer]
            bob=sin(phase)
            container.set('transform',f'{base} translate(0 {bob*4:.2f}) rotate({bob*3:.2f} 120 195)')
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

frames = [('fly', f'sa{i+1}', i/6, 1283, 541) for i in range(6)]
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
