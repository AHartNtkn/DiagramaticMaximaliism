#!/usr/bin/env python3
"""Build the complete standalone reader packet as PDF and self-contained SVGs.

Requires ReportLab and PyMuPDF. The PDF and SVGs use the same drawing primitives.
Run verify_designer.py first to regenerate exact polygon vertices if needed.
"""
from __future__ import annotations

from pathlib import Path
from fractions import Fraction
from itertools import combinations
from xml.sax.saxutils import escape
from hashlib import sha256
import base64
import json
import math

import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

HERE = Path(__file__).resolve().parent
MM = 72 / 25.4
WIDTH, HEIGHT = 297 * MM, 210 * MM
FONT_REG = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
FONT_BOLD = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
pdfmetrics.registerFont(TTFont('DV', str(FONT_REG)))
pdfmetrics.registerFont(TTFont('DV-Bold', str(FONT_BOLD)))
INK = '#17222C'
MUTED = '#4D5B66'
BLUE = '#164D73'
FILL = '#E2EFF7'
GRID = '#D9E0E5'
ORANGE = '#83501B'
TEAL = '#37766C'
PALE = '#F3F5F7'
WHITE = '#FFFFFF'


def fmt(v):
    return f'{v:.6f}'.rstrip('0').rstrip('.')


def xml_attrs(**attrs):
    return ' '.join(f'{k.replace("_", "-")}="{escape(str(v))}"' for k,v in attrs.items() if v is not None)


class Drawing:
    def __init__(self):
        self.pdf = canvas.Canvas(str(HERE/'reader-packet.pdf'), pagesize=(WIDTH, HEIGHT), pageCompression=1)
        self.pdf.setTitle('Steady heat and electricity service: native request maps')
        self.pdf.setAuthor('Independent applying designer')
        self.pages = []
        self.current = None
        self.font_css = ''.join(
            '@font-face{font-family:DVSVG;font-weight:'+weight+';src:url(data:font/ttf;base64,'+
            base64.b64encode(path.read_bytes()).decode() + ') format("truetype");}'
            for weight,path in [('400',FONT_REG),('700',FONT_BOLD)]
        )

    def new_page(self, name, role):
        if self.current is not None:
            self.finish_page()
        self.current = {'name':name,'role':role,'elements':[],'texts':[],'shapes':[],'ports':[],'boundaries':[]}

    def finish_page(self):
        p = self.current
        svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" '
               f'viewBox="0 0 {fmt(WIDTH)} {fmt(HEIGHT)}">\n'
               '<defs><style>'+self.font_css+'</style></defs>\n'
               '<rect width="100%" height="100%" fill="#FFFFFF"/>\n' +
               '\n'.join(p['elements'])+'\n</svg>\n')
        (HERE/(p['name']+'.svg')).write_text(svg)
        self.pages.append({k:v for k,v in p.items() if k!='elements'})
        self.pdf.showPage()
        self.current = None

    def line(self,x1,y1,x2,y2,color=INK,width=0.3,dash=None,kind='line'):
        self.pdf.setStrokeColor(HexColor(color))
        self.pdf.setLineWidth(width*MM)
        self.pdf.setDash([v*MM for v in dash] if dash else [])
        self.pdf.line(x1*MM,y1*MM,x2*MM,y2*MM)
        attrs = {'x1':fmt(x1*MM),'y1':fmt(HEIGHT-y1*MM),'x2':fmt(x2*MM),'y2':fmt(HEIGHT-y2*MM),
                 'stroke':color,'stroke_width':fmt(width*MM),'stroke_dasharray':' '.join(fmt(v*MM) for v in dash) if dash else None}
        self.current['elements'].append('<line '+xml_attrs(**attrs)+'/>')
        self.current['shapes'].append({'type':kind,'points_mm':[[x1,y1],[x2,y2]],'stroke_mm':width})

    def polygon(self, points, fill=None, stroke=None, width=0.3, dash=None, kind='polygon'):
        path=self.pdf.beginPath()
        path.moveTo(points[0][0]*MM,points[0][1]*MM)
        for x,y in points[1:]: path.lineTo(x*MM,y*MM)
        path.close()
        if fill: self.pdf.setFillColor(HexColor(fill))
        if stroke: self.pdf.setStrokeColor(HexColor(stroke))
        self.pdf.setLineWidth(width*MM)
        self.pdf.setDash([v*MM for v in dash] if dash else [])
        self.pdf.drawPath(path, fill=int(fill is not None), stroke=int(stroke is not None))
        attrs={'points':' '.join(f'{fmt(x*MM)},{fmt(HEIGHT-y*MM)}' for x,y in points),
               'fill':fill or 'none','stroke':stroke or 'none','stroke_width':fmt(width*MM),
               'stroke_dasharray':' '.join(fmt(v*MM) for v in dash) if dash else None,
               'stroke_linejoin':'round'}
        self.current['elements'].append('<polygon '+xml_attrs(**attrs)+'/>')
        self.current['shapes'].append({'type':kind,'points_mm':points,'stroke_mm':width})

    def rect(self,x,y,w,h,fill=None,stroke=None,width=0.3,dash=None,kind='rectangle'):
        self.polygon([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill,stroke,width,dash,kind)

    def circle(self,x,y,r,fill=WHITE,stroke=INK,width=0.3):
        self.pdf.setFillColor(HexColor(fill))
        self.pdf.setStrokeColor(HexColor(stroke))
        self.pdf.setLineWidth(width*MM)
        self.pdf.setDash([])
        self.pdf.circle(x*MM,y*MM,r*MM,fill=1,stroke=1)
        self.current['elements'].append('<circle '+xml_attrs(cx=fmt(x*MM),cy=fmt(HEIGHT-y*MM),r=fmt(r*MM),fill=fill,stroke=stroke,stroke_width=fmt(width*MM))+'/>')
        self.current['shapes'].append({'type':'circle','center_mm':[x,y],'radius_mm':r,'stroke_mm':width})

    def text(self,x,y,value,size=11,bold=False,color=INK,align='left'):
        font='DV-Bold' if bold else 'DV'
        width=pdfmetrics.stringWidth(value,font,size)
        xx=x*MM-({'left':0,'center':width/2,'right':width}[align])
        self.pdf.setFillColor(HexColor(color))
        self.pdf.setFont(font,size)
        self.pdf.drawString(xx,y*MM,value)
        self.current['elements'].append('<text '+xml_attrs(x=fmt(xx),y=fmt(HEIGHT-y*MM),fill=color,font_family='DVSVG',font_size=fmt(size),font_weight='700' if bold else '400')+'>'+escape(value)+'</text>')
        ascent,descent=pdfmetrics.getAscentDescent(font,size)
        bounds=[xx/MM,(y*MM+descent)/MM,(xx+width)/MM,(y*MM+ascent)/MM]
        self.current['texts'].append({'text':value,'size_pt':size,'font':font,'bounds_mm':bounds})
        assert size>=10, value
        assert bounds[0]>=8 and bounds[2]<=289 and bounds[1]>=5 and bounds[3]<=204, (value,bounds)

    def wrap(self,value,width,size=11,bold=False):
        font='DV-Bold' if bold else 'DV'
        lines=[]
        for paragraph in value.split('\n'):
            words=paragraph.split()
            if not words:
                lines.append('')
                continue
            line=words[0]
            for word in words[1:]:
                trial=line+' '+word
                if pdfmetrics.stringWidth(trial,font,size)<=width*MM:
                    line=trial
                else:
                    lines.append(line)
                    line=word
            lines.append(line)
        return lines

    def block(self,x,y,width,value,size=11,bold=False,color=INK,leading=5.0,after=2.5):
        for line in self.wrap(value,width,size,bold):
            self.text(x,y,line,size,bold,color)
            y-=leading
        return y-after

    def heading(self,x,y,value,width=132):
        return self.block(x,y,width,value,13,True,leading=5.5,after=2)

    def table(self,x,y,widths,headers,rows,size=10.5):
        total=sum(widths)
        fontleading=4.6
        header_height=9
        self.rect(x,y-header_height,total,header_height,fill=PALE)
        offset=x
        for w,t in zip(widths,headers):
            self.text(offset+2,y-6,t,size,True)
            offset+=w
        y-=header_height
        for row in rows:
            texts=[self.wrap(str(t),w-4,size) for t,w in zip(row,widths)]
            height=max(len(t) for t in texts)*fontleading+4
            offset=x
            for w,lines in zip(widths,texts):
                yy=y-5.3
                for line in lines:
                    self.text(offset+2,yy,line,size)
                    yy-=fontleading
                offset+=w
            y-=height
            self.line(x,y,x+total,y,GRID,0.2)
        return y-5

    def title(self,headline,subtitle,index,role):
        self.text(12,194,headline,21,True)
        self.text(12,183,subtitle,10.8,color=MUTED)
        self.line(12,179,285,179,GRID,0.35)
        self.text(12,8,'Steady heat and electricity service | '+role,10,color=MUTED)
        self.text(285,8,str(index)+' / 5',10,color=MUTED,align='right')

    def save(self):
        if self.current is not None: self.finish_page()
        self.pdf.save()


def native_page(d):
    d.new_page('reader-01-native-task','main')
    d.title('Steady heat and electricity service','Native specification and fixed questions',1,'main 1')
    y=d.heading(12,170,'Plant and timing')
    y=d.block(12,y,127,'Each request specifies delivered heat power H and delivered electric power E, both measured in megawatts. All five quantities are real. Rates are continuously adjustable.')
    y=d.block(12,y,127,'The boiler supplies B MW of heat. The independent generator supplies T MW of electricity. The cogenerator supplies C MW of electricity together with 2C MW of heat.')
    y=d.block(12,y,127,'All generated heat and electricity must be delivered. The complete steady operating laws are:')
    y=d.block(16,y,123,'H = B + 2C; E = T + C',12.5,True,leading=6)
    y=d.block(16,y,123,'0 ≤ B ≤ 6; 0 ≤ T ≤ 3; 0 ≤ C ≤ 3',11.5,True,leading=6)
    y=d.block(16,y,123,'B + 3T + 4C ≤ 12',12.5,True,leading=6)
    y=d.block(12,y,127,'The last inequality limits total fuel power to 12 MW. Its coefficients give the fuel power required by the respective equipment rates.')
    y=d.block(12,y,127,'The customer chooses a request first. The plant may then choose its three equipment rates. Rates may differ between requests; each request is a separate steady operating condition.')
    y=d.block(12,y,127,'Question 3 changes only the fuel limit from 12 MW to 11 MW. Pages 2 and 3 use the same request coordinates and scales.',10.8,color=MUTED)
    assert y>17, y
    y=d.heading(153,170,'1. Full service promise')
    y=d.block(153,y,132,'The customer may choose any heat request from 2 through 6 MW and, independently, any electricity request from 1 through 3 MW, including all endpoints. Can the plant meet every simultaneous request? Give a reason covering the entire promise and equipment rates establishing feasibility where claimed.')
    y=d.heading(153,y-1,'2. Simultaneous and separate attainability')
    y=d.block(153,y,132,'Can the plant meet H = 5, E = 10/3? Also determine whether it can deliver H = 5 with some nonnegative electricity delivery, and E = 10/3 with some nonnegative heat delivery. Give equipment rates for each feasible claim and a reason for each infeasible claim.')
    y=d.heading(153,y-1,'3. Reduced fuel supply')
    y=d.block(153,y,132,'Replace only the fuel law by B + 3T + 4C ≤ 11. Can the original promise still be made? Give a reason and a failed request if there is one.')
    y=d.block(153,y,132,'With this reduced supply, keep heat requests from 2 through 6 MW and the lower electricity endpoint at 1 MW. What is the largest upper electricity endpoint for which every permitted simultaneous request can be met? Establish that the endpoint works and that any larger endpoint fails.')
    y=d.block(153,y,132,'Use the map for the relevant fuel supply and the exact dictionary and reconstruction rules on pages 4 and 5.',10.8,color=MUTED)
    assert y>17, y


def plot_page(d,fuel,index):
    d.new_page(f'reader-0{index}-fuel-{fuel}','main')
    subtitle='Dotted P: original service promise. '
    subtitle+= 'Open Q: the fixed request in Question 2.' if fuel==12 else 'Keep the heat interval when assessing Question 3.'
    d.title(f'Request map with {fuel} MW of fuel',subtitle,index,f'main {index}')
    ox,oy,sx,sy=28,35,23,35
    xy=lambda h,e:(ox+sx*float(h),oy+sy*float(e))
    data=json.loads((HERE/'figure-geometry-data.json').read_text())[str(fuel)]
    native_vertices=[(Fraction(v['H']),Fraction(v['E'])) for v in data['vertices']]
    vertices=[xy(h,e) for h,e in native_vertices]
    d.polygon(vertices,fill=FILL,kind='admitted-region-fill')
    for h in range(11):
        x,_=xy(h,0)
        d.line(x,oy,x,oy+4*sy,GRID,0.15,kind='coordinate-grid')
        d.line(x,oy-1.4,x,oy,INK,0.25,kind='axis-tick')
        d.text(x,oy-6,str(h),10.5,align='center')
    for k in range(9):
        e=k/2
        _,y=xy(0,e)
        d.line(ox,y,ox+10*sx,y,GRID,0.15,kind='coordinate-grid')
        d.line(ox-1.4,y,ox,y,INK,0.25,kind='axis-tick')
        label=str(k//2) if k%2==0 else str(k//2)+'.5'
        d.text(ox-3,y-1.2,label,10.5,align='right')
    d.line(ox,oy,ox+10*sx,oy,INK,0.3,kind='axis')
    d.line(ox,oy,ox,oy+4*sy,INK,0.3,kind='axis')
    # Only the feasible part of the dispatch seam is drawn.
    d.line(*xy(0,0),*xy(Fraction(fuel,2),Fraction(fuel,4)),TEAL,0.35,[2.2,1.5],kind='dispatch-seam')
    d.text(*xy(3.1,1.25),'H = 2E',11,color=TEAL)
    d.polygon(vertices,stroke=BLUE,width=0.45,kind='admissibility-boundary')
    for i,(a,b) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
        d.current['boundaries'].append({'id':f'feasible-edge-{i+1}','a_mm':a,'b_mm':b,'half_stroke_mm':0.225})
    for i,((h,e),(x,y)) in enumerate(zip(native_vertices,vertices)):
        d.circle(x,y,0.5,fill=BLUE,stroke=BLUE,width=0.15)
        d.current['ports'].append({'id':f'feasible-vertex-{i+1}','native':[str(h),str(e)],'center_mm':[x,y],'outer_radius_mm':0.575})
    promise=[(Fraction(2),Fraction(1)),(Fraction(6),Fraction(1)),(Fraction(6),Fraction(3)),(Fraction(2),Fraction(3))]
    promise_xy=[xy(h,e) for h,e in promise]
    d.polygon(promise_xy,stroke=ORANGE,width=0.3,dash=[0.6,1.8],kind='promise-boundary')
    for i,(a,b) in enumerate(zip(promise_xy,promise_xy[1:]+promise_xy[:1])):
        d.current['boundaries'].append({'id':f'promise-edge-{i+1}','a_mm':a,'b_mm':b,'half_stroke_mm':0.15})
    for i,((h,e),(x,y)) in enumerate(zip(promise,promise_xy)):
        d.rect(x-.65,y-.65,1.3,1.3,fill=WHITE,stroke=ORANGE,width=.25,kind='promise-corner')
        # Circumscribed painted-radius bound is conservative for square ports.
        d.current['ports'].append({'id':f'promise-corner-{i+1}','native':[str(h),str(e)],'center_mm':[x,y],'outer_radius_mm':math.sqrt(2)*(.65+.125)})
    d.text(*xy(2.25,2.7),'P',12,True,color=ORANGE)
    if fuel==12:
        h,e=Fraction(5),Fraction(10,3)
        x,y=xy(h,e)
        d.circle(x,y,.7,WHITE,INK,.35)
        d.text(x+4.5,y+2,'Q',11.5,True)
        d.current['ports'].append({'id':'fixed-query-Q','native':[str(h),str(e)],'center_mm':[x,y],'outer_radius_mm':.875})
    # Codes identify the complete exact formulas on page 4.
    d.text(14,97,'R1',11,True,color=BLUE)
    d.text(*xy(3.8,.16),'R2',11,True,color=BLUE)
    d.text(*xy(7.1,.32),'R3',11,True,color=BLUE)
    d.text(*xy(.15,3.62),'R4',11,True,color=BLUE)
    d.text(*xy(8.4,2.18),'R5',11,True,color=BLUE)
    d.text(*xy(3.05,3.81),'R6',11,True,color=BLUE)
    d.text(14,175,'E',11.5,True)
    d.text(262,174,'MW',10.5,color=MUTED)
    d.text(258,19,'H (MW heat)',11,align='right')
    d.text(28,19,'E in MW electricity. Solid boundary is included.',10.5,color=MUTED)
    d.current['axis_geometry']={'origin_mm':[ox,oy],'heat_mm_per_MW':sx,'electricity_mm_per_MW':sy,'viewport':{'H':['0','10'],'E':['0','4']},'fuel_MW':fuel}


def dictionary_page(d):
    d.new_page('reader-04-dictionary','dictionary')
    d.title('Dictionary and native reconstruction','Use F = 12 on page 2 and F = 11 on page 3.',4,'dictionary 1')
    y=d.heading(12,170,'Marks and reading acts')
    y=d.table(12,y,[31,96],['Mark','Native reading'],[
        ('Position','Horizontal H is requested heat; vertical E is requested electricity.'),
        ('Solid / fill','All six exact tests pass. Boundary equality is included.'),
        ('Dotted P','2 ≤ H ≤ 6 and 1 ≤ E ≤ 3, varied independently.'),
        ('Open Q','The original-supply request (5, 10/3).'),
        ('Dashed seam','H = 2E. Canonical witness formulas meet here; this is not another constraint.'),
    ])
    y=d.block(12,y,127,'Locate the request, then inspect the certified sides. For a negative residual, use its native obstruction on page 5. For an accepted point, construct rates using the rule at right.',10.8,leading=4.8)
    y=d.block(12,y,127,'For a rectangle, test all four corners against all six rows, or minimize each affine residual at the interval endpoints. These tests cover every request in the rectangle. Rates may change between requests.',10.8,leading=4.8)
    y=d.block(12,y,127,'For a marginal question, seek an accepted point on the vertical or horizontal slice fixing that delivery. For an endpoint, move the rectangle edge and identify its limiting certified side.',10.8,leading=4.8)
    y=d.block(12,y,127,'Near a boundary, evaluate its printed expression exactly. Finite pixels cannot decide arbitrarily close real values. Axis scales are unequal; unlabelled angles and distances carry no native meaning.',10.3,leading=4.6,color=MUTED)
    assert y>14,y
    y=d.heading(153,170,'Six exact inspections')
    y=d.table(153,y,[14,118],['ID','Residual required to be nonnegative'],[
        ('R1','H'),('R2','E'),('R3','6 - H + 2E'),('R4','6 + H - 2E'),('R5','F - H - 2E'),('R6','2F - H - 6E'),
    ],11)
    y=d.heading(153,y,'Native equipment rates for an accepted point')
    y=d.block(157,y,128,'C = min(H/2, E)\nB = H - 2C\nT = E - C',12,True,leading=6,after=3)
    y=d.block(153,y,132,'This uses as much cogeneration as the requested outputs can accept. All rates use their native MW units.',10.8,leading=4.8)
    y=d.block(153,y,132,'If H ≥ 2E: C = E, B = H - 2E, T = 0.\nIf H ≤ 2E: C = H/2, B = 0, T = E - H/2.',10.8,leading=5.0)
    y=d.block(153,y,132,'Fuel for this choice is\nmax(H + 2E, H/2 + 3E).',11.2,True,leading=5.3)
    y=d.block(153,y,132,'R3 and R4 compare residual rates in heat units. R5 and R6 compare fuel power. Coefficients convert the native MW values as proved on page 5.',10.3,leading=4.6,color=MUTED)
    assert y>14,y


def proof_page(d):
    d.new_page('reader-05-native-proof','proof')
    d.title('Why the marks decide native feasibility','Exact native certificates and a construction of the equipment rates',5,'dictionary 2 / proof')
    y=d.heading(12,170,'Necessary: add native laws')
    y=d.block(12,y,127,'Write f = B + 3T + 4C for actual fuel power. This is an abbreviation for the native expression, not an extra chosen quantity.',11,leading=5)
    y=d.table(12,y,[14,113],['ID','Exact identity and native bound'],[
        ('R1','H = B + 2C ≥ 0'),
        ('R2','E = T + C ≥ 0'),
        ('R3','H - 2E = B - 2T ≤ 6'),
        ('R4','2E - H = 2T - B ≤ 6'),
        ('R5','H + 2E = f - T ≤ F'),
        ('R6','H + 6E = 2f - B ≤ 2F'),
    ],11)
    y=d.block(12,y,127,'The bounds use B,T,C ≥ 0, B ≤ 6, T ≤ 3 and f ≤ F. Either direction of each balance equality may be used. Inequality weights in these additions are nonnegative.',11,leading=4.8)
    y=d.block(12,y,127,'A request violating a row contradicts that native identity and bound for every equipment choice. Thus its negative residual supplies a native obstruction.',11,leading=4.8)
    y=d.heading(12,y,'What a rectangle check proves')
    y=d.block(12,y,127,'Each affine residual has its rectangle minimum at a corner. Passing all six rows at all four corners proves the whole rectangle. Apply the native lift separately at each request.',10.8,leading=4.8)
    assert y>16,y
    y=d.heading(153,170,'Sufficient: recover every native rate')
    y=d.block(153,y,132,'Suppose all six residuals are nonnegative, and F is either 11 or 12. Choose the rates on page 4. Since H and E are nonnegative, C, B and T are nonnegative.',11,leading=5)
    y=d.block(153,y,132,'B = max(H - 2E, 0) ≤ 6 by R3.\nT = max(E - H/2, 0) ≤ 3 by R4.',11.3,True,leading=5.5)
    y=d.block(153,y,132,'C = min(H/2, E)\n   ≤ (H + 2E)/4 ≤ F/4 ≤ 3.',11.3,True,leading=5.5)
    y=d.block(153,y,132,'The first C bound follows because a minimum is no greater than the mean. R5 gives the next bound; the stated fuel supplies give the last. Hence all equipment caps hold.',11,leading=5)
    y=d.block(153,y,132,'The definitions give H = B + 2C and E = T + C exactly. Their fuel power is',11,leading=5)
    y=d.block(157,y,128,'H + 3E - min(H/2, E)\n= max(H + 2E, H/2 + 3E)\n≤ F by R5 and R6.',11.3,True,leading=5.5)
    y=d.block(153,y,132,'Therefore the six tests are equivalent to existence of a native equipment triple. Their permitted half-planes intersect in the complete native feasible set for these two supplies.',11,leading=5)
    y=d.block(153,y,132,'The maps show the complete bounded regions. Grids, page borders and viewport edges add no operating laws. Exact labels and this proof establish the all-real statement; finite ink supplies coordinate guidance.',10.5,leading=4.8,color=MUTED)
    assert y>16,y


def distance_to_segment(p,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]
    wx,wy=p[0]-a[0],p[1]-a[1]
    t=max(0,min(1,(wx*vx+wy*vy)/(vx*vx+vy*vy)))
    return math.hypot(p[0]-a[0]-t*vx,p[1]-a[1]-t*vy)


def measure(d):
    pages=[]
    nonincident_port_gaps=[]
    nonincident_boundary_gaps=[]
    incidents=[]
    for page in d.pages:
        minimum_font=min(t['size_pt'] for t in page['texts'])
        for a,b in combinations(page['ports'],2):
            distance=math.dist(a['center_mm'],b['center_mm'])
            if a['native']==b['native']:
                incidents.append({'page':page['name'],'ports':[a['id'],b['id']],'reason':'identical native request coordinates'})
                continue
            gap=distance-a['outer_radius_mm']-b['outer_radius_mm']
            assert gap>=4,(page['name'],a['id'],b['id'],gap)
            nonincident_port_gaps.append({'page':page['name'],'ports':[a['id'],b['id']],'painted_boundary_gap_mm_lower_bound':gap})
        for port in page['ports']:
            for boundary in page['boundaries']:
                distance=distance_to_segment(port['center_mm'],boundary['a_mm'],boundary['b_mm'])
                if distance<1e-8:
                    incidents.append({'page':page['name'],'port':port['id'],'boundary':boundary['id'],'reason':'native request lies on drawn segment'})
                    continue
                gap=distance-port['outer_radius_mm']-boundary['half_stroke_mm']
                # This stronger extra check excludes grid and dispatch guides.
                assert gap>=4,(page['name'],port['id'],boundary['id'],gap)
                nonincident_boundary_gaps.append({'page':page['name'],'port':port['id'],'boundary':boundary['id'],'painted_boundary_gap_mm_lower_bound':gap})
        pages.append({'name':page['name'],'role':page['role'],'minimum_font_pt':minimum_font,'text_lines':len(page['texts']),'drawn_primitives':len(page['shapes']),'semantic_point_ports':len(page['ports']), 'axis_geometry':page.get('axis_geometry')})
    doc=fitz.open(HERE/'reader-packet.pdf')
    actual_fonts=[]
    for page in doc:
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                for span in line.get('spans',[]):
                    if span['text'].strip(): actual_fonts.append(span['size'])
        assert abs(page.rect.width-WIDTH)<.01 and abs(page.rect.height-HEIGHT)<.01
    assert len(doc)==5
    assert min(actual_fonts)>=9.999
    main=sum(p['role']=='main' for p in pages)
    proof=sum(p['role']!='main' for p in pages)
    assert main<=4 and proof<=2
    metrics={'status':'passed','page_size_mm':[297,210],'main_pages':main,'dictionary_proof_pages':proof,
             'minimum_font_pt_drawn':min(p['minimum_font_pt'] for p in pages),
             'minimum_font_pt_extracted_from_pdf':min(actual_fonts),
             'minimum_nonincident_port_gap_mm_lower_bound':min(x['painted_boundary_gap_mm_lower_bound'] for x in nonincident_port_gaps),
             'minimum_point_port_to_nonincident_admissibility_or_promise_boundary_mm_lower_bound':min(x['painted_boundary_gap_mm_lower_bound'] for x in nonincident_boundary_gaps),
             'port_scope':'Explicit feasible-vertex circles, promise-corner squares and fixed-query circle. Square bounding radii are conservative. Equal native coordinate pairs and segment incidence are recorded separately. Grid ticks and text labels are not request ports.',
             'pages':pages,'all_nonincident_port_pairs':nonincident_port_gaps,
             'all_nonincident_port_boundary_pairs':nonincident_boundary_gaps,'intentional_incidence':incidents,
             'all_text_geometry':{p['name']:p['texts'] for p in d.pages}}
    (HERE/'reader-geometry.json').write_text(json.dumps(metrics,indent=2)+'\n')
    out=HERE/'rendered'
    out.mkdir(exist_ok=True)
    for i,page in enumerate(doc,1):
        page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False).save(out/f'reader-page-{i}.png')
    doc.close()
    print(json.dumps({k:v for k,v in metrics.items() if k not in ['all_nonincident_port_pairs','all_nonincident_port_boundary_pairs','intentional_incidence','all_text_geometry']},indent=2))


def main():
    d=Drawing()
    native_page(d)
    plot_page(d,12,2)
    plot_page(d,11,3)
    dictionary_page(d)
    proof_page(d)
    d.save()
    measure(d)


if __name__=='__main__':
    main()
