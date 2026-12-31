"""One set of chart coordinates for the PDF, web articles and small screens."""
from pathlib import Path
from html import escape
import csv
import json

DATA = Path(__file__).resolve().parents[1] / 'statistics/data'
CHARTS = {'employment_trend', 'math_budgets', 'capability_baseline', 'storm_ranges', 'adoption_trend'}
INK, BLUE, COPPER, MUTED, GRID, LIGHT = '#132432', '#1255c7', '#964328', '#445761', '#d5d1c5', '#fff0ca'

def records(name):
    with (DATA/name).open() as f:
        return list(csv.DictReader(f))

def payroll():
    series = json.loads((DATA/'snapshot-2026-10-28.json').read_text())['employment']
    recent = records('2026-12-19/employment.csv')
    for month in sorted({r['observation'] for r in recent}):
        pair = {r['age_group']: r for r in recent if r['observation']==month}
        row = dict(month=month,published=pair['all']['published_on'],source=pair['all']['source'])
        for name,age in [('young','22–25'),('all','all')]:
            row[name+'_high_yoy_pct'] = float(pair[age]['high_exposure_pct'])
            row[name+'_least_yoy_pct'] = float(pair[age]['least_exposed_pct'])
        series.append(row)
    return series

def signed(x):
    return (f'{x:+.1f}%' if x else '0.0%').replace('-','−')

def drawing(kind,edition,narrow=False,age='young'):
    # Coordinates start at top left. Lay out narrow figures separately to keep type legible.
    w = 310 if narrow else (348 if kind=='storm_ranges' else 504)
    ops=[]
    def text(x,y,s,size=10,color=INK,font='Sans',align='start'):
        ops.append(('text',x,y,str(s),size,color,font,align))
    def line(x,y,u,v,tone=GRID,weight=.6):
        ops.append(('line',x,y,u,v,tone,weight))
    def rect(x,y,a,b,tone):
        ops.append(('rect',x,y,a,b,tone))
    def dot(x,y,r,tone):
        ops.append(('dot',x,y,r,tone))
    def interval(x,y,lo,hi,score,tone):
        line(x(lo),y,x(hi),y,tone,1.8)
        for v in [lo,hi]:line(x(v),y-3.4,x(v),y+3.4,tone,1.3)
        dot(x(score),y,3.8,tone)
    labels=[]
    if kind=='storm_ranges':
        h=92
        rows=[r for r in records(edition['forecastbench_download']) if r['use']=='issue snapshot']
        assert len(rows)==2 and rows[0]['Team']=='NeuroFusion' and 'median' in rows[1]['Model']
        text(10,18,'Overall score and 95% uncertainty range',10.6,INK,'Sans-Bold')
        left=114 if narrow else 112
        right=w-79
        x=lambda n:left+(right-left)*(n-65)/5
        for n in range(65,71):
            line(x(n),25,x(n),67)
            text(x(n),80,n,9,MUTED,'Sans','middle')
        for j,(r,title,tone) in enumerate(zip(rows,['NeuroFusion','Expert median'],[BLUE,COPPER])):
            y=36+j*23
            lo,hi=json.loads(r['Overall 95% CI'])
            value=float(r['Overall'])
            assert 65<=lo<=value<=hi<=70
            text(10,y+3,title,9.5,INK,'Sans-Bold')
            text(left-5,y+3,f'{value:.1f}',9.7,tone,'Sans-Bold','end')
            interval(x,y,lo,hi,value,tone)
            text(w-10,y+3,f'{lo:.1f}–{hi:.1f}',10,INK,'Sans','end')
            labels.append(f'{title}, {value:.1f} on {r["N"]} questions, 95% range {lo} to {hi}')
        desc='ForecastBench, '+rows[0]['table_date']+'. Higher scores are better. '+'. '.join(labels)+'.'
    elif kind=='employment_trend':
        h=236 if narrow else 237
        rows=payroll()
        heading=('Ages 22–25' if age=='young' else 'All ages')+'  /  U.S. payrolls vs a year earlier'
        text(13,23,heading,11.3,INK,'Sans-Bold')
        start,end=53,w-(36 if narrow else 112)
        x=lambda i:start+i*(end-start)/5
        y=lambda value:74-value*(19 if narrow else 21)
        rect(x(3.5),36,x(5.45)-x(3.5),y(-5)-36,LIGHT)
        text(x(4.5),44,'Q4 so far',9.3,COPPER,'Sans-Bold','middle')
        for n in [1,0,-1,-2,-3,-4,-5]:
            line(36,y(n),x(5.4),y(n),GRID if n else MUTED,.45 if n else 1.1)
            text(30,y(n)+3,str(n).replace('-','−')+'%',9,MUTED,'Sans','end')
        for i,month in enumerate(['Jun','Jul','Aug','Sep','Oct','Nov']):
            text(x(i),y(-5)+17,month,10,INK,'Sans-Bold','middle')
        for j,(series,label,tone) in enumerate([('least','Least exposed',BLUE),('high','Most exposed',COPPER)]):
            values=[r[age+'_'+series+'_yoy_pct'] for r in rows]
            for i,v in enumerate(values):
                if i:line(x(i-1),y(values[i-1]),x(i),y(v),tone,1.8)
            for i,v in enumerate(values):
                if j:rect(x(i)-3,y(v)-3,6,6,tone)
                else:dot(x(i),y(v),3.4,tone)
                ty=y(v)+(14 if j else -8)
                rect(x(i)-15,ty-8,30,9.5,LIGHT if i>=4 else '#fffdf7')
                text(x(i),ty,signed(v),9.3 if narrow else 10,tone,'Sans-Bold','middle')
            if narrow:
                a=24+137*j
                if j:rect(a-3,199,6,6,tone)
                else:dot(a,202,3.4,tone)
                text(a+9,206,label,10,tone,'Sans-Bold')
            else:text(end+30,y(values[-1])+3,label,10.3,tone,'Sans-Bold')
            labels.append(label+' '+', '.join(map(signed,values)))
        text(13,h-16,'ADP Research   /   June–November 2026   [79, 87–89, 174]',9,MUTED)
        desc=heading+'. June to November 2026. '+'. '.join(labels)+'.'
    elif kind=='adoption_trend':
        h=234
        rows=json.loads((DATA/'snapshot-2026-10-28.json').read_text())['adoption']
        text(13,23,'U.S. employers  /  October 22, 2026 release',11.4,INK,'Sans-Bold')
        text(13,41,'Used in past two weeks',10,BLUE,'Sans-Bold')
        text(148,41,'Expect within six months',10,COPPER,'Sans-Bold')
        x=lambda j:37+j*(w-117)/(len(rows)-1)
        y=lambda v:183-3.7*v
        for n in [0,10,20,30]:
            line(37,y(n),w-80,y(n))
            text(31,y(n)+3,str(n)+'%',9,MUTED,'Sans','end')
        for n,label in [(0,'Nov ’25'),(4,'Jan ’26'),(11,'Apr'),(17,'Jul'),(23,'Oct')]:
            text(x(n) - (8 if narrow and n == 0 else 0),202,label,9,MUTED,'Sans','middle')
        for key,name,tone,offset in [('expected','expect',COPPER,-1),('recent','used',BLUE,6)]:
            for j,row in enumerate(rows):
                v=row[key+'_pct']
                se=row[key+'_se_pp']
                if j:
                    line(x(j-1),y(prev),x(j),y(v),tone,1.5)
                prev=v
                line(x(j),y(v-se),x(j),y(v+se),tone,1)
                if key=='expected':rect(x(j)-1.5,y(v)-1.5,3,3,tone)
                else:dot(x(j),y(v),1.6,tone)
            text(w-73,y(v)+offset,f'{v:.1f}% {name}',9.7,tone,'Sans-Bold')
            labels.append(f'{v:.1f}% {name}')
        text(13,221,'U.S. Census Bureau [86]   /   Whiskers show one standard error',8.8,MUTED)
        desc='U.S. employer businesses, 24 survey windows from November 2025 to October 2026. September 21 to October 4, '+', '.join(labels)+'.'
    elif kind=='math_budgets':
        h=192
        methods={r['measure']:int(r['value']) for r in records('2026-12-21/field-readings.csv') if r['reference']=='252'}
        rows=[(label,methods[key]) for label,key in [('One attempt','One attempt'),('Separate attempts','Independent attempts'),
              ('One long attempt','Long attempt'),('Team of 32 agents','32-agent team')]]
        text(14,24,'Share of 68 problems solved  /  GPT-6.2 Astra',11.5,INK,'Sans-Bold')
        start=117 if narrow else 153
        x=lambda n:start+(w-start-23)*n/30
        for y,caption in [(44,'$300 per problem'),(94,'About $6,300 per problem at release prices')]:
            text(14,y,caption,10.2,MUTED,'Sans-Bold')
            line(14,y+5,w-14,y+5)
        for n in [0,10,20,30]:
            for y,z in [(50,73),(100,162)]:line(x(n),y,x(n),z)
            text(x(n),178,str(n)+'%',9,MUTED,'Sans','middle')
        for j,((title,value),y) in enumerate(zip(rows,[61,111,132,153])):
            text(14,y+3.5,title,10.5,INK,'Sans')
            rect(start,y-5,x(value)-start,10,BLUE if j else COPPER)
            text(x(value)+5,y+3.5,str(value)+'%',10.7,INK,'Sans-Bold')
            labels.append(title+' '+str(value)+'%')
        desc='GPT-6.2 Astra on 68 FrontierMath Erdős problems. $300 per problem, '+labels[0]+'. About $6,300 per problem, '+', '.join(labels[1:])+'.'
    elif kind=='capability_baseline':
        h=296 if narrow else 277
        rows=json.loads((DATA/'snapshot-2026-10-28.json').read_text())['capability']
        text(14,23,'FrontierMath Erdős  /  October 28, 2026',11.3,INK,'Sans-Bold')
        text(14,39,'Solved out of 68   •   Lines show one standard error',9.8,MUTED)
        left,right=(21,w-20) if narrow else (176,w-105)
        x=lambda n:left+(right-left)*n/8
        for n in range(0,9,2):
            if not narrow:line(x(n),52,x(n),212)
            text(x(n),250 if narrow else 228,f'{n}%',9.4,MUTED,'Sans','middle')
        for i,r in enumerate(r for r in rows if r['score_pct']>0):
            y=78+39*i if narrow else 68+33*i
            offset=-12 if narrow else 3
            score=r['score_pct']
            se=r['se_pp']
            count=round(68*score/100)
            display=f'{count}/68    {score:.1f}%'
            text(14,y+offset,r['model'],10 if narrow else 11,INK)
            text(w-14,y+offset,display,10.6,INK,'Sans-Bold','end')
            if narrow:line(left,y,right,y)
            interval(x,y,max(0,score-se),score+se,score,BLUE)
            labels.append(f'{r["model"]}, {count} of 68, {score:.1f}%, standard error {se:.1f} points')
        text(14,h-30,'Eight other configurations solved none of the 68.',9.5,MUTED)
        text(14,h-16,'Epoch AI  [90–91]  /  CC BY 4.0  /  adapted by AIEVOQ',9,MUTED)
        desc='October 28, 2026. '+'. '.join(labels)+'. Eight other configurations scored zero.'
    else:raise KeyError(kind)
    return w,h,ops,desc

def diagram(kind,edition,age='young'):
    parts=[]
    for small in (False,True):
        w,h,ops,desc=drawing(kind,edition,small,age)
        size='narrow' if small else 'wide'
        parts.append(f'<svg class="{size}" viewBox="0 0 {w} {h}" aria-hidden="true">')
        for shape,*a in ops:
            if shape=='text':
                x,y,label,pt,color,font,align=a
                weight=700 if font=='Sans-Bold' else 400
                parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{pt}" font-family="Arial, sans-serif" font-weight="{weight}" text-anchor="{align}">{escape(label)}</text>')
            elif shape=='rect':
                x,y,dx,dy,tone=a
                parts.append(f'<rect x="{x}" y="{y}" width="{dx}" height="{dy}" fill="{tone}"/>')
            elif shape=='dot':
                x,y,r,tone=a
                parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{tone}"/>')
            else:
                x,y,u,v,tone,lw=a
                parts.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{tone}" stroke-width="{lw}"/>')
        parts.append('</svg>')
    return f'<figure class="reading-plot {kind}" role="img" aria-label="{escape(desc,quote=True)}">'+''.join(parts)+'</figure>'
