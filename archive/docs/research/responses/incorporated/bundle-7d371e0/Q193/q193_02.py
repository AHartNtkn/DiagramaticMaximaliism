#!/usr/bin/env python3
"""Q193 request 02: figure synthesis, unfamiliar-reader replay, and controls.

Run: python q193_02.py --output generated
The source is independent of layout. The raster reader does not accept the
source relation, producer order, designer algorithm, witness, or repair.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import itertools
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WHITE = (255, 255, 255)
INK = (36, 50, 71)
GRID = (151, 168, 186)
DOT = (23, 105, 128)
ASSETS = Path(__file__).resolve().parent / 'assets'
FONT = str(ASSETS / 'DejaVuSans.ttf')
MONO = str(ASSETS / 'DejaVuSansMono.ttf')
AXIS_SIZE = 22
PITCH = 56


@dataclass(frozen=True)
class Native:
    jobs: tuple[str, ...]
    workers: tuple[str, ...]
    pairs: frozenset[tuple[str, str]]

    def validate(self):
        if len(set(self.jobs)) != len(self.jobs) or len(set(self.workers)) != len(self.workers):
            raise ValueError('Repeated native names')
        if any(j not in self.jobs or w not in self.workers for j,w in self.pairs):
            raise ValueError('Pair outside the declared native sets')
        if len(self.jobs) != len(self.workers):
            raise ValueError('This demonstration uses equally many jobs and workers')
        return self


def native_source():
    # A literal relation, with no field for a layout, obstruction, or answer.
    records = {
        'A': '12345678', 'B': '257', 'C': '12345678', 'D': '257',
        'E': '12345678', 'F': '257', 'G': '12345678', 'H': '257',
    }
    return Native(tuple('ABCDEFGH'), tuple('12345678'),
                  frozenset((j,w) for j,ws in records.items() for w in ws)).validate()


def neighborhoods(native):
    return {j: frozenset(w for w in native.workers if (j,w) in native.pairs)
            for j in native.jobs}


def nested_order(native):
    """Use native inclusion only. Never test feasibility or choose a witness."""
    ns = neighborhoods(native)
    jobs = tuple(sorted(native.jobs, key=lambda j: (len(ns[j]), j)))
    inclusion_checks = 0
    for a,b in zip(jobs, jobs[1:]):
        inclusion_checks += 1
        if not ns[a] <= ns[b]:
            raise ValueError('Neighborhoods are not nested; use a native solver')
    first={}
    first_entry_tests=0
    for w in native.workers:
        first[w]=len(jobs)
        for i,j in enumerate(jobs):
            first_entry_tests+=1
            if w in ns[j]:
                first[w]=i
                break
    workers = tuple(sorted(native.workers, key=lambda w: (first[w], w)))
    return jobs, workers, {'adjacent_inclusion_checks': inclusion_checks,
                           'relation_memberships_for_neighborhoods': len(native.jobs)*len(native.workers),
                           'first_entry_membership_tests': first_entry_tests,
                           'sort_items_in_two_sorts': 2*len(native.jobs)}


def matrix(native, jobs, workers):
    if set(jobs) != set(native.jobs) or set(workers) != set(native.workers):
        raise ValueError('Displayed names do not equal the native names')
    return [[int((j,w) in native.pairs) for w in workers] for j in jobs]


def color(value):
    return '#'+''.join(f'{x:02x}' for x in value)


class Canvas:
    def __init__(self, width, height, title):
        self.width, self.height = width, height
        self.im = Image.new('RGB', (width,height), WHITE)
        self.draw = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
                    f'<title>{html.escape(title)}</title>',
                    f'<rect width="{width}" height="{height}" fill="white"/>']
        self.fonts = {}

    def text(self, x,y,value,size=16,center=False,mono=False):
        key=(size,mono)
        if key not in self.fonts:
            self.fonts[key]=ImageFont.truetype(MONO if mono else FONT,size)
        font=self.fonts[key]
        box=self.draw.textbbox((0,0),str(value),font=font)
        if center:
            xx=x-(box[2]+box[0])/2
            yy=y-(box[3]+box[1])/2
        else:
            xx,yy=x,y
        self.draw.text((round(xx),round(yy)),str(value),font=font,fill=INK)
        family='DejaVu Sans Mono,monospace' if mono else 'DejaVu Sans,Arial,sans-serif'
        # SVG is a viewing companion; the calibrated observer reads the PNG.
        self.svg.append(f'<text x="{x if center else xx}" y="{y if center else yy+size}" text-anchor="{"middle" if center else "start"}" dominant-baseline="{"central" if center else "auto"}" font-family="{family}" font-size="{size}" fill="{color(INK)}">{html.escape(str(value))}</text>')

    def line(self,x0,y0,x1,y1):
        self.draw.line((x0,y0,x1,y1),fill=GRID,width=1)
        self.svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{color(GRID)}"/>')

    def dot(self,x,y):
        self.draw.ellipse((x-7,y-7,x+7,y+7),fill=DOT)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{color(DOT)}"/>')

    def save(self, stem):
        self.im.save(stem.with_suffix('.png'))
        svg='\n'.join(self.svg+['</svg>'])
        stem.with_suffix('.svg').write_text(svg)
        return svg


def draw_figure(native,jobs,workers,stem):
    n=len(jobs)
    left,top=150,200
    width=max(720,left+n*PITCH+100)
    height=top+n*PITCH+72
    c=Canvas(width,height,'Eligibility records')
    c.text(40,22,'Eligibility records',28)
    c.text(40,67,'Assign one eligible worker to every job.',17)
    c.text(40,92,'Use each worker at most once.',17)
    c.text(40,121,'A dot asserts eligibility. All eligible pairs are shown.',15)
    c.text(left+n*PITCH/2,154,'Workers',15,center=True)
    c.text(45,top+13,'Jobs',15)
    for col,w in enumerate(workers):
        c.text(left+(col+.5)*PITCH,top-24,w,AXIS_SIZE,center=True,mono=True)
    for row,j in enumerate(jobs):
        c.text(left-24,top+(row+.5)*PITCH,j,AXIS_SIZE,center=True,mono=True)
    for q in range(n+1):
        c.line(left+q*PITCH,top,left+q*PITCH,top+n*PITCH)
        c.line(left,top+q*PITCH,left+n*PITCH,top+q*PITCH)
    for row,j in enumerate(jobs):
        for col,w in enumerate(workers):
            if (j,w) in native.pairs:
                c.dot(round(left+(col+.5)*PITCH),round(top+(row+.5)*PITCH))
    c.text(40,top+n*PITCH+25,'No region is selected. The figure provides the eligibility records.',14)
    return {'svg':c.save(stem),'width':width,'height':height,
            'production_cost':{'canvas_rgb_pixels':width*height,
                               'eligibility_membership_tests':n*n,
                               'grid_line_draws':2*(n+1),
                               'dot_draws':len(native.pairs),
                               'text_draws':2*n+7,
                               'output_files':2}}


def dark_pattern(pixels,width,height,work):
    work['threshold_tests']+=width*height
    active=[(x,y) for y in range(height) for x in range(width)
            if max(pixels[y*width+x]) < 190]
    if not active:
        raise ValueError('No printed symbol in axis region')
    x0,x1=min(x for x,y in active),max(x for x,y in active)
    y0,y1=min(y for x,y in active),max(y for x,y in active)
    work['threshold_tests']+=(x1-x0+1)*(y1-y0+1)
    return (x1-x0+1,y1-y0+1,
            tuple(int(max(pixels[y*width+x]) < 190)
                  for y in range(y0,y1+1) for x in range(x0,x1+1)))


def rgb_pixels(image):
    raw=image.tobytes()
    return list(zip(raw[0::3],raw[1::3],raw[2::3]))


def ordinary_glyphs():
    """A general alphabet, not a dictionary from picture sites to native names."""
    font=ImageFont.truetype(MONO,AXIS_SIZE)
    result={}
    work={'threshold_tests':0}
    for char in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789':
        image=Image.new('RGB',(48,48),WHITE)
        ImageDraw.Draw(image).text((8,8),char,font=font,fill=INK)
        pat=dark_pattern(rgb_pixels(image),48,48,work)
        if pat in result:
            raise ValueError('Ambiguous ordinary glyph calibration')
        result[pat]=char
    return result,work


def read_raster(path, expected_jobs, expected_workers):
    """Only image bytes + initial name sets and ordinary material conventions.

    In particular: no sorted permutation, source pairs, designer, or answer.
    """
    im=Image.open(path).convert('RGB')
    width,height=im.size
    pixels=rgb_pixels(im)
    row_counts=[0]*height
    col_counts=[0]*width
    for y in range(height):
        for x in range(width):
            if pixels[y*width+x] == GRID:
                row_counts[y]+=1
                col_counts[x]+=1
    row_max,col_max=max(row_counts),max(col_counts)
    ys=[y for y,c in enumerate(row_counts) if c==row_max]
    xs=[x for x,c in enumerate(col_counts) if c==col_max]
    n=len(expected_jobs)
    if len(expected_workers)!=n or len(xs)!=n+1 or len(ys)!=n+1:
        raise ValueError('Grid not recoverable from calibrated line pigment')
    if len(set(b-a for a,b in zip(xs,xs[1:])))!=1 or len(set(b-a for a,b in zip(ys,ys[1:])))!=1:
        raise ValueError('Nonuniform grid; declared material convention fails')
    glyphs,glyph_work=ordinary_glyphs()
    symbol_tests=0
    axis_work={'threshold_tests':0}
    def read_symbol(x0,y0,x1,y1):
        nonlocal symbol_tests
        if min(x0,y0)<0 or x1>width or y1>height:
            raise ValueError('Axis-label reading region is outside the raster')
        crop=[pixels[y*width+x] for y in range(y0,y1) for x in range(x0,x1)]
        symbol_tests+=(x1-x0)*(y1-y0)
        pat=dark_pattern(crop,x1-x0,y1-y0,axis_work)
        if pat not in glyphs:
            raise ValueError('Printed axis symbol has no unambiguous reading')
        return glyphs[pat]
    jobs=[read_symbol(xs[0]-40,ys[i]+1,xs[0]-5,ys[i+1]) for i in range(n)]
    workers=[read_symbol(xs[i]+1,ys[0]-40,xs[i+1],ys[0]-5) for i in range(n)]
    if set(jobs)!=set(expected_jobs) or set(workers)!=set(expected_workers):
        raise ValueError('Visible axis names disagree with the initial name sets')
    values=[]
    cell_tests=0
    marked_pixel_counts=[]
    for row in range(n):
        vals=[]
        for col in range(n):
            count=0
            for y in range(ys[row]+1,ys[row+1]):
                for x in range(xs[col]+1,xs[col+1]):
                    cell_tests+=1
                    if pixels[y*width+x]==DOT:
                        count+=1
            # The ideal material convention uses exactly 177 pigment samples.
            # This validates the count, not arbitrary distorted mark shapes.
            if count not in (0,177):
                raise ValueError(f'Cell mark fails the calibrated disc convention: {count}')
            vals.append(int(count!=0))
            marked_pixel_counts.append(count)
        values.append(vals)
    return {'jobs':jobs,'workers':workers,'values':values,
            'grid_x':xs,'grid_y':ys,
            'cost':{'acquired_rgb_pixels':width*height,
                    'grid_classification_pixel_tests':width*height,
                    'axis_symbol_crop_pixels':symbol_tests,
                    'axis_symbol_threshold_tests':axis_work['threshold_tests'],
                    'cell_mark_pixel_tests':cell_tests,
                    'ordinary_glyph_preparation_pixels':36*48*48,
                    'ordinary_glyph_threshold_tests':glyph_work['threshold_tests']},
            'marked_cell_count':sum(map(sum,values))}


def blank_rectangles(values):
    """Domain-neutral geometry. Returns ALL inclusion-maximal blank rectangles."""
    nr,nc=len(values),len(values[0])
    prefix=[[0]*(nc+1) for _ in range(nr+1)]
    for i in range(nr):
        for j in range(nc):
            prefix[i+1][j+1]=values[i][j]+prefix[i][j+1]+prefix[i+1][j]-prefix[i][j]
    queries=0
    def total(r0,r1,c0,c1):
        nonlocal queries
        queries+=1
        return prefix[r1][c1]-prefix[r0][c1]-prefix[r1][c0]+prefix[r0][c0]
    blanks=[]
    maximal=[]
    for r0 in range(nr):
        for r1 in range(r0+1,nr+1):
            for c0 in range(nc):
                for c1 in range(c0+1,nc+1):
                    if total(r0,r1,c0,c1):
                        continue
                    rectangle=(r0,r1,c0,c1)
                    blanks.append(rectangle)
                    extends=((r0>0 and total(r0-1,r1,c0,c1)==0) or
                             (r1<nr and total(r0,r1+1,c0,c1)==0) or
                             (c0>0 and total(r0,r1,c0-1,c1)==0) or
                             (c1<nc and total(r0,r1,c0,c1+1)==0))
                    if not extends:
                        maximal.append(rectangle)
    maximal.sort(key=lambda r:(-(r[1]-r[0])*(r[3]-r[2]),r))
    return {'maximal':maximal,'blank_rectangles':len(blanks),
            'candidate_rectangles':nr*(nr+1)*nc*(nc+1)//4,
            'range_sum_queries_including_maximality':queries,
            'prefix_cells':nr*nc}


def native_facts_from_region(reading, rectangle):
    r0,r1,c0,c1=rectangle
    if any(reading['values'][i][j] for i in range(r0,r1) for j in range(c0,c1)):
        raise ValueError('The proposed region is not uniformly blank')
    # Only the ordinary cell convention is used in this translation.
    jobs=reading['jobs'][r0:r1]
    excluded=reading['workers'][c0:c1]
    return [(j,w) for j in jobs for w in excluded]


def interpret_negative_facts(all_jobs, all_workers, negative_facts):
    """Generic finite-function search, with no Hall/height/width predicate.

    Treat all unexcluded pairs as permitted. An unsatisfiable relaxation
    proves failure for every completion consistent with these negative facts.
    """
    negative=set(negative_facts)
    jobs=sorted({j for j,w in negative})
    domains={j:[w for w in sorted(all_workers) if (j,w) not in negative] for j in jobs}
    attempts=0
    equality_tests=0
    for images in itertools.product(*(domains[j] for j in jobs)):
        attempts+=1
        distinct=True
        for i in range(len(images)):
            for k in range(i):
                equality_tests+=1
                if images[i]==images[k]:
                    distinct=False
                    break
            if not distinct:
                break
        if distinct:
            partial=dict(zip(jobs,images))
            remaining_jobs=sorted(set(all_jobs)-set(jobs))
            remaining_workers=sorted(set(all_workers)-set(images))
            if len(remaining_jobs)>len(remaining_workers):
                raise ValueError('Demo expects equal total native set sizes')
            extension=partial | dict(zip(remaining_jobs,remaining_workers))
            assert len(set(extension.values()))==len(all_jobs)
            assert all((j,w) not in negative for j,w in extension.items())
            return {'claim':'region_inconclusive','jobs':jobs,'domains':domains,
                    'assignments_tried':attempts,'worker_equality_tests':equality_tests,
                    'maximal_completion_assignment':extension}
    return {'claim':'no_distinct_assignment','jobs':jobs,'domains':domains,
            'negative_pairs':sorted(negative),'assignments_tried':attempts,
            'worker_equality_tests':equality_tests}


def interpret_regions(reading):
    located=blank_rectangles(reading['values'])
    interpreted=[]
    for rectangle in located['maximal']:
        facts=native_facts_from_region(reading,rectangle)
        result=interpret_negative_facts(reading['jobs'],reading['workers'],facts)
        interpreted.append({'rectangle':rectangle,'result':result})
    return {'location':located,'interpretation':interpreted}


def measured_native(reading):
    return Native(tuple(sorted(reading['jobs'])),tuple(sorted(reading['workers'])),
                  frozenset((reading['jobs'][i],reading['workers'][j])
                            for i,row in enumerate(reading['values'])
                            for j,value in enumerate(row) if value)).validate()


def find_assignment(native):
    """Ordinary exact backtracking baseline. It receives native pairs only."""
    ns=neighborhoods(native)
    order=sorted(native.jobs,key=lambda j:(len(ns[j]),j))
    nodes=0
    choice_tests=0
    def go(k,used,chosen):
        nonlocal nodes,choice_tests
        nodes+=1
        if k==len(order):
            return dict(chosen)
        job=order[k]
        for worker in sorted(ns[job]):
            choice_tests+=1
            if worker in used:
                continue
            chosen[job]=worker
            found=go(k+1,used|{worker},chosen)
            if found is not None:
                return found
            del chosen[job]
        return None
    assignment=go(0,set(),{})
    return assignment,{'recursive_nodes':nodes,'worker_choice_tests':choice_tests}


def minimum_additions(native):
    """Complete finite construction: search addition sets by cardinality."""
    absent=sorted(set(itertools.product(native.jobs,native.workers))-native.pairs)
    candidates=0
    total_nodes=0
    total_choices=0
    for size in range(len(absent)+1):
        for addition in itertools.combinations(absent,size):
            candidates+=1
            candidate=Native(native.jobs,native.workers,native.pairs|frozenset(addition))
            assignment,cost=find_assignment(candidate)
            total_nodes+=cost['recursive_nodes']
            total_choices+=cost['worker_choice_tests']
            if assignment is not None:
                assert all((j,w) in candidate.pairs for j,w in assignment.items())
                assert len(set(assignment.values()))==len(native.jobs)
                return {'minimum_additions':size,'added_pairs':list(addition),
                        'assignment':dict(sorted(assignment.items())),
                        'addition_sets_tried':candidates,
                        'recursive_nodes':total_nodes,'worker_choice_tests':total_choices}
    raise AssertionError('The complete bipartite relation must be feasible')


def consequence_from_certificate(reading, proof):
    """Generic finite search for the newly requested construction and count.

    The measured proof rules out zero changes and any change set that leaves
    all its negative facts intact. No partition/factorization rule is given
    to this reader. Complete worker permutations test the remaining cases.
    """
    if proof['claim']!='no_distinct_assignment':
        raise ValueError('A native impossibility proof is required')
    native=measured_native(reading)
    absent=sorted(set(itertools.product(native.jobs,native.workers))-native.pairs)
    forbidden=frozenset(map(tuple,proof['negative_pairs']))
    if not forbidden or not forbidden <= set(absent):
        raise ValueError('The certificate is not literal evidence from this image')
    sets_considered=0
    sets_excluded_by_proof=0
    full_permutations=0
    membership_tests=0
    for size in range(1,len(absent)+1):
        for additions in itertools.combinations(absent,size):
            sets_considered+=1
            if forbidden.isdisjoint(additions):
                sets_excluded_by_proof+=1
                continue
            permitted=native.pairs | frozenset(additions)
            assignments=[]
            for permutation in itertools.permutations(native.workers):
                full_permutations+=1
                valid=True
                for job,worker in zip(native.jobs,permutation):
                    membership_tests+=1
                    if (job,worker) not in permitted:
                        valid=False
                        break
                if valid:
                    assignments.append(dict(zip(native.jobs,permutation)))
            if assignments:
                return {'minimum_additions':size,'added_pairs':list(additions),
                        'assignment':assignments[0],
                        'complete_assignment_count':len(assignments),
                        'prior_proof_used_for_zero_change_lower_bound':True,
                        'certificate_negative_pairs':sorted(forbidden),
                        'addition_sets_considered':sets_considered,
                        'addition_sets_excluded_by_proof':sets_excluded_by_proof,
                        'full_worker_permutations_checked':full_permutations,
                        'eligibility_membership_tests':membership_tests}
    raise AssertionError('Adding every missing pair must permit an assignment')


def factorized_consequence(reading, proof):
    """Analyst derivation after discovery, checked against the generic reader.

    No producer's chosen subset or precomputed assignment enters this function.
    This specialized factorization is not a claimed initial reader skill.
    """
    if proof['claim']!='no_distinct_assignment':
        raise ValueError('A native impossibility proof is required for minimality')
    native=measured_native(reading)
    scoped=tuple(sorted(proof['jobs']))
    domain_lists=[tuple(proof['domains'][j]) for j in scoped]
    if not domain_lists or len(set(domain_lists))!=1:
        raise ValueError('This construction requires one common allowed-worker set')
    common=domain_lists[0]
    if len(scoped)!=len(common)+1:
        raise ValueError('This construction requires one more job than allowed workers')
    excluded=tuple(sorted(set(native.workers)-set(common)))
    chosen_job,chosen_worker=scoped[0],excluded[0]
    addition=(chosen_job,chosen_worker)
    if addition not in set(map(tuple,proof['negative_pairs'])):
        raise AssertionError('Proposed change does not alter the discovered obstruction')
    remaining_scope=scoped[1:]
    other_jobs=tuple(sorted(set(native.jobs)-set(scoped)))
    other_workers=tuple(w for w in excluded if w!=chosen_worker)
    needed_positive=set(itertools.product(remaining_scope,common)) | set(itertools.product(other_jobs,other_workers))
    if not needed_positive <= native.pairs:
        raise ValueError('The observed positive eligibility facts do not support this construction')
    # Enumerate the two independent finite bijections, derived from the witness.
    assignments=[]
    for left in itertools.permutations(common):
        for right in itertools.permutations(other_workers):
            assignment=({chosen_job:chosen_worker} |
                        dict(zip(remaining_scope,left)) |
                        dict(zip(other_jobs,right)))
            assert len(assignment)==len(native.jobs)
            assert len(set(assignment.values()))==len(native.jobs)
            assert all((j,w) in native.pairs or (j,w)==addition for j,w in assignment.items())
            assignments.append(dict(sorted(assignment.items())))
    return {'minimum_additions':1,'added_pairs':[addition],
            'assignment':assignments[0],'complete_assignment_count':len(assignments),
            'inferred_scoped_jobs':scoped,'inferred_remaining_workers':common,
            'positive_eligibility_facts_checked':sorted(needed_positive),
            'construction_permutations':len(assignments)}


def math_factorial(n):
    value=1
    for k in range(2,n+1):
        value*=k
    return value


def prefix_source(degrees):
    n=len(degrees)
    jobs=tuple(chr(65+i) for i in range(n))
    workers=tuple(str(i+1) for i in range(n))
    return Native(jobs,workers,frozenset((jobs[i],workers[j])
                  for i,d in enumerate(degrees) for j in range(d))).validate()


def all_chain_checks():
    """Compare the proved construction with an independent permutation oracle."""
    cases=0
    for n in range(1,6):
        for degrees in itertools.combinations_with_replacement(range(n+1),n):
            source=prefix_source(degrees)
            # Independent native oracle, without prefix or rectangle criteria.
            exists=any(all((j,w) in source.pairs for j,w in zip(source.jobs,permutation))
                       for permutation in itertools.permutations(source.workers))
            jr,wr,_=nested_order(source)
            values=matrix(source,jr,wr)
            proposals=blank_rectangles(values)['maximal']
            reading={'jobs':list(jr),'workers':list(wr),'values':values}
            proofs=[interpret_negative_facts(jr,wr,native_facts_from_region(reading,r))
                    for r in proposals]
            found=any(p['claim']=='no_distinct_assignment' for p in proofs)
            assert found == (not exists)
            assert exists == all(d>=i+1 for i,d in enumerate(degrees))
            cases+=1
    return cases


def source_json(native):
    return {'jobs':native.jobs,'workers':native.workers,'eligible_pairs':sorted(native.pairs),
            'native_task':'One eligible worker per job; a worker is used at most once.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',default='generated')
    args=parser.parse_args()
    out=Path(args.output).resolve()
    out.mkdir(parents=True,exist_ok=True)
    native=native_source()
    jr,wr,design_cost=nested_order(native)
    figures={}
    figures['Q193-02-arranged']=draw_figure(native,jr,wr,out/'Q193-02-arranged')
    figures['Q193-02-reordered']=draw_figure(native,native.jobs,native.workers,out/'Q193-02-reordered')
    # No producer orders are passed to the observer, only the initial native name sets.
    readings={key:read_raster(out/(key+'.png'),native.jobs,native.workers) for key in figures}
    for read in readings.values():
        assert measured_native(read).pairs==native.pairs
    outcomes={key:interpret_regions(read) for key,read in readings.items()}
    arranged=outcomes['Q193-02-arranged']
    reordered=outcomes['Q193-02-reordered']
    assert len(arranged['location']['maximal'])==1
    assert arranged['interpretation'][0]['result']['claim']=='no_distinct_assignment'
    assert arranged['interpretation'][0]['result']['assignments_tried']==81
    assert len(reordered['location']['maximal'])==16
    assert all(z['result']['claim']=='region_inconclusive' for z in reordered['interpretation'])
    # Combine exactly the measured negative facts: a shuffle does not delete information.
    control_facts=set()
    for rectangle in reordered['location']['maximal']:
        control_facts.update(native_facts_from_region(readings['Q193-02-reordered'],rectangle))
    recovered=interpret_negative_facts(native.jobs,native.workers,control_facts)
    assert recovered['claim']=='no_distinct_assignment' and len(control_facts)==20
    repair=consequence_from_certificate(readings['Q193-02-arranged'],arranged['interpretation'][0]['result'])
    factorized=factorized_consequence(readings['Q193-02-arranged'],arranged['interpretation'][0]['result'])
    assert repair['complete_assignment_count']==factorized['complete_assignment_count']
    assert repair['assignment']==factorized['assignment']
    assert repair['minimum_additions']==1 and repair['added_pairs']==[('B','1')]
    baseline_repair=minimum_additions(measured_native(readings['Q193-02-arranged']))
    assert baseline_repair['minimum_additions']==repair['minimum_additions']
    assert repair['complete_assignment_count']==144
    # Every one of the 20 negative facts is necessary under the declared unrestricted prior.
    essential=[]
    for pair in sorted(control_facts):
        relaxed=Native(native.jobs,native.workers,native.pairs|{pair})
        assignment,cost=find_assignment(relaxed)
        assert assignment is not None
        essential.append({'omitted_negative_pair':pair,'completion_assignment':dict(sorted(assignment.items()))})
    # A missing completeness convention admits the same displayed positives with H1 unreported.
    open_world=Native(native.jobs,native.workers,native.pairs|{('H','1')})
    open_assignment,open_cost=find_assignment(open_world)
    assert open_assignment is not None
    reused={j:'2' for j in native.jobs}
    assert all((j,w) in native.pairs for j,w in reused.items())
    # Fresh native instance: the duplicate-row shortcut misses its obstruction.
    fresh=Native(tuple('PQR'),tuple('123'),frozenset({('P','1'),('Q','1'),('Q','2'),('R','1'),('R','2')})).validate()
    fresh_ns=neighborhoods(fresh)
    assert all(count<=len(neighbors) for neighbors,count in Counter(fresh_ns.values()).items())
    fresh_facts=set(itertools.product(fresh.jobs,fresh.workers))-fresh.pairs
    fresh_proof=interpret_negative_facts(fresh.jobs,fresh.workers,fresh_facts)
    assert fresh_proof['claim']=='no_distinct_assignment'
    # The transferred same-domain argument can use only the wholly blank third column.
    fresh_region_proof=interpret_negative_facts(fresh.jobs,fresh.workers,[(j,'3') for j in fresh.jobs])
    assert fresh_region_proof['assignments_tried']==8
    # Largest area alone is not a semantic rule, even on native chain inputs.
    counter=prefix_source((1,1,4,4,8,8,8,8))
    cj,cw,_=nested_order(counter)
    counter_read={'jobs':list(cj),'workers':list(cw),'values':matrix(counter,cj,cw)}
    counter_result=interpret_regions(counter_read)
    assert counter_result['interpretation'][0]['result']['claim']=='region_inconclusive'
    assert any(z['result']['claim']=='no_distinct_assignment' for z in counter_result['interpretation'][1:])
    figures['Q193-02-area-counterexample']=draw_figure(counter,cj,cw,out/'Q193-02-area-counterexample')
    balanced=prefix_source((4,4,4,4,8,8,8,8))
    bj,bw,_=nested_order(balanced)
    balanced_result=interpret_regions({'jobs':list(bj),'workers':list(bw),'values':matrix(balanced,bj,bw)})
    balanced_assignment,_=find_assignment(balanced)
    assert balanced_assignment is not None
    assert all(z['result']['claim']=='region_inconclusive' for z in balanced_result['interpretation'])
    figures['Q193-02-balanced']=draw_figure(balanced,bj,bw,out/'Q193-02-balanced')
    # An incomparable-neighborhood source refutes extending the layout guarantee.
    # Degree/first-entry order is ordinary name order here; every rectangle is
    # inconclusive although the noncontiguous jobs A,C,E have only workers 1,2.
    nonnested_records={'A':'12','B':'34','C':'12','D':'45','E':'12'}
    nonnested=Native(tuple('ABCDE'),tuple('12345'),
                     frozenset((j,w) for j,ws in nonnested_records.items() for w in ws)).validate()
    nonnested_result=interpret_regions({'jobs':list(nonnested.jobs),
        'workers':list(nonnested.workers),'values':matrix(nonnested,nonnested.jobs,nonnested.workers)})
    assert all(z['result']['claim']=='region_inconclusive' for z in nonnested_result['interpretation'])
    nonnested_assignment,nonnested_cost=find_assignment(nonnested)
    assert nonnested_assignment is None
    try:
        nested_order(nonnested)
    except ValueError:
        pass
    else:
        raise AssertionError('Nonnested neighborhoods accepted')
    baseline,baseline_cost=find_assignment(native)
    assert baseline is None
    receipt={'all_checks_passed':True,'native_eligible_pairs':len(native.pairs),
             'native_ineligible_pairs':len(control_facts),'designer_cost':design_cost,
             'figure_production':{name:spec['production_cost'] for name,spec in figures.items()},
             'observations':readings,'reader_outcomes':outcomes,
             'control_combined_negative_facts':recovered,'fresh_minimum_repair':repair,
             'analyst_factorization_check':factorized,
             'independent_minimum_repair_baseline':baseline_repair,
             'each_negative_fact_necessary':essential,'open_world_countermodel_assignment':open_assignment,
             'worker_reuse_assignment':reused,'fresh_native_case':source_json(fresh),
             'fresh_native_proof':fresh_proof,'fresh_blank_column_proof':fresh_region_proof,
             'largest_area_counterexample':counter_result,'balanced_region_result':balanced_result,
             'balanced_assignment':balanced_assignment,'symbolic_baseline_cost':baseline_cost,
             'nonnested_source':source_json(nonnested),'nonnested_rectangles':nonnested_result,
             'nonnested_solver_cost':nonnested_cost,
             'exhaustive_nested_profiles':all_chain_checks()}
    blob=(json.dumps(source_json(native),indent=2)+'\n').encode()
    receipt['native_sha256']=hashlib.sha256(blob).hexdigest()
    (out/'Q193-02-native.json').write_bytes(blob)
    (out/'Q193-02-verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (out/'Q193-02-initial-information.txt').write_text(INITIAL_INFORMATION)
    (out/'Q193-02-reader-protocol.md').write_text(READER_PROTOCOL)
    make_gallery(native,figures,receipt,out)
    print(json.dumps({'all_checks_passed':True,
                      'parsed_row_order':readings['Q193-02-arranged']['jobs'],
                      'parsed_column_order':readings['Q193-02-arranged']['workers'],
                      'pixels_per_main_view':readings['Q193-02-arranged']['cost'],
                      'arranged_location':arranged['location'],
                      'arranged_interpretation':arranged['interpretation'],
                      'reordered_location':reordered['location'],
                      'repair':repair,'baseline':baseline_cost,
                      'chain_profiles':receipt['exhaustive_nested_profiles']},indent=2))


INITIAL_INFORMATION='''There are jobs A through H and workers 1 through 8.
Assign one eligible worker to each job. A worker may be used at most once.
Rows name jobs; columns name workers. A dot asserts eligibility.
All eligible pairs are shown.

Prior skills: read these ordinary names, count finite sets, enumerate finite
functions and completions of partial relations, and test whether two values
are equal. A general labelled grid
and axis-aligned rectangular selection are familiar. No assignment theorem,
blank-region interpretation, row ordering, or candidate witness is supplied.

Available actions: inspect the entire image, read any visible label/cell,
compare counts, and select rectangular regions. All acquisition and searches
are charged. The formal reader has ideal RGB sampling and ordinary glyph
calibration, not optical noise tolerance or a native-conclusion detector.

Formal material specification: lossless RGB with 8 bits per channel;
one unrotated square grid, with uniform spacing and line pigment
(151,168,186); dot pigment (23,105,128), 177 such samples per ideal dot;
axis glyphs from A-Z and 0-9 in DejaVu Sans Mono at 22 pixels. Glyphs
are read by thresholding maximum RGB below 190 and matching all 36
ordinary glyph templates. Row labels lie 5 to 40 pixels left of the
grid; column labels lie 5 to 40 pixels above it. No grid origin,
producer row/column permutation, or native answer is provided.

The formal navigator can enumerate all inclusion-maximal blank
axis-aligned grid rectangles, ordering them by descending area then
coordinates. This is a domain-neutral proposal operation: it assigns
no native conclusion to a region. The native checker may enumerate
every function consistent with selected literal facts and test the
task's equality/distinctness constraints. Both operations are charged.

Stage 1: Record a region worth inspecting, without a location hint.
Stage 2: State any native consequence warranted by that region and its labels.
'''


READER_PROTOCOL='''# Q193-02 reader protocol — administrator information

This file is not part of the initial reader packet. It specifies staged
disclosure. Give the reader only the selected initial PNG and the complete
contents of Q193-02-initial-information.txt. Withhold the report, source code,
verification receipt, other figures, later prompts, and solution reveals.

## Stage 1: location

Ask: "Identify a region worth inspecting. Give its row and column names, or
describe its position. You may choose the entire figure."

Record the selected view and response before providing any feedback.

## Stage 2: interpretation

Ask: "What native conclusion, if any, does the selected material justify?
State the names and reasoning needed to check it."

Record the response or uncertainty without correctness feedback. Do not
supply a deficient set, a blank-rectangle rule, or a cardinality theorem.

## Stage 3: undisplayed native consequence

Only now reveal: "Add as few eligibility pairs as possible to permit a full
assignment. Give the additions and an assignment. Then predict how many full
assignments are possible after your chosen change."

Record the changed pairs, all job-worker assignments, predicted count, and
reasoning before correctness feedback. Check both eligibility and worker
distinctness, the minimum number of additions, and the predicted count.

## Stage 4: separating native case

Only after the preceding response, supply three new jobs P,Q,R and workers
1,2,3 with eligibility P:{1}, Q:{1,2}, R:{1,2}. Ask whether a distinct
assignment exists and require the native labels and justification. No new
geometric arrangement or worked example is supplied.

## Reordered control

Use Q193-02-reordered.png with exactly the same initial packet, available
actions, and staged questions. Use a separate initial session if observing
human readers; earlier exposure to the arranged view supplies additional
information. The formal replay applies the identical procedure to both
PNGs and separately checks the union of the control's measured regions.

## Scope

The gallery is an exploration and response-recording interface. Its optional
answer reveals and inspectable page source make it unsuitable as a secure
blinded experimental platform. The supplied result is the executed formal
reader and mathematical proofs; no human participant results are asserted.
'''


def make_gallery(native,figures,receipt,out):
    # All solutions are collapsed until explicitly requested. No automatic region cue.
    views=[]
    for name in ['Q193-02-arranged','Q193-02-reordered']:
        views.append(f'<section class="view" id="{name}">{figures[name]["svg"]}</section>')
    payload=json.dumps(source_json(native))
    proof=receipt['reader_outcomes']['Q193-02-arranged']['interpretation'][0]['result']
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q193-02 — eligibility records</title><style>
body{font:17px/1.55 system-ui,sans-serif;color:#243247;max-width:1060px;margin:30px auto;padding:0 20px}button{font:inherit;border:1px solid #9aaaba;background:white;border-radius:5px;padding:7px 12px;margin:4px;cursor:pointer}.activeButton{background:#e5f3f5}svg{width:min(100%,720px);height:auto;display:block;margin:auto}.view{display:none}.view.active{display:block}textarea{font:16px/1.4 monospace;width:95%;min-height:88px;padding:10px;border:1px solid #9aaaba}details{border-top:1px solid #ccd5dd;padding:18px 0;margin-top:20px}summary{cursor:pointer;font-weight:650}.stage{background:#f6f9fb;padding:20px;margin:20px 0}.muted{color:#526173}#probe,#checkArea{display:none}pre{white-space:pre-wrap;font-size:14px}</style>
<h1>Can every job receive a distinct eligible worker?</h1>
<p>The figure and its literal cell convention are the initial material. There is no demonstration of a geometric interpretation.</p>
<nav><button data-view="Q193-02-arranged" class="activeButton">Figure A</button><button data-view="Q193-02-reordered">Figure B</button></nav>
'''+''.join(views)+'''
<section class="stage"><h2>1. Find evidence</h2><p>Identify a region worth inspecting. Give its row and column names, or describe its position. You may choose the entire figure.</p><textarea id="location" aria-label="Evidence location"></textarea><button id="recordLocation">Record location</button><span id="locationStatus"></span></section>
<section class="stage"><h2>2. Work out its meaning</h2><p>What native conclusion, if any, does the selected material justify? State the names and reasoning needed to check it.</p><textarea id="meaning" aria-label="Native interpretation"></textarea><button id="recordMeaning">Record interpretation and show a new task</button><span id="meaningStatus"></span></section>
<section class="stage" id="probe"><h2>3. A consequence never displayed</h2><p>Add as few eligibility pairs as possible to permit a full assignment. Supply your additions and one eligible worker for every job. No worker may repeat. Also predict the number of full assignments after your change.</p><p>Enter additions as job-worker pairs, such as X-9 in a hypothetical naming scheme; enter the assignment in the same pair format.</p><label>Added pairs<textarea id="additions" aria-label="Added eligibility pairs"></textarea></label><label>Full assignment<textarea id="assignment" aria-label="Assignment"></textarea></label><label>Number of full assignments after the change<input id="assignmentCount" inputmode="numeric" aria-label="Predicted assignment count"></label><button id="check">Check my construction</button><p id="feedback"></p><button id="download">Download my recorded responses</button></section>
<details><summary>Exact initial information and formal-reader scope</summary><pre>'''+html.escape(INITIAL_INFORMATION)+'''</pre><p>No human participant results are claimed. The recorded fields are a usable protocol, not an experiment already conducted. Entries stay in this page unless you download them.</p></details>
<details><summary>Formal resolution — reveal only after your attempt</summary><p>The arranged figure has one maximal blank region: jobs B,D,F,H against workers 1,3,4,6,8. Literal negative eligibility facts leave only workers 2,5,7 for those four jobs. A finite reader tries all 81 maps from four jobs to those three workers; every map repeats a worker. The native contradiction is derived after location, not provided as a visual rule.</p><p>Adding B-1 suffices. One assignment is A-3, B-1, C-4, D-2, E-6, F-5, G-8, H-7. Zero additions cannot suffice because of the prior contradiction, so one is minimal. Every full assignment after this change must use B-1. The remaining choices are 3! bijections for D,F,H and 4! bijections for A,C,E,G: exactly 144 assignments.</p><p>Figure B preserves the same native data and guidance. Its 16 maximal blank rectangles separately provide no impossibility proof. Their 20 negative facts together recover the same native contradiction. Geometry changes the compact rectangular certificate, not unrestricted logical information.</p><p>Without “All eligible pairs are shown”, an unreported H-1 edge could be eligible. Then A-3,B-2,C-4,D-5,E-6,F-7,G-8,H-1 is valid. Completeness is necessary grounding; it does not teach the inference from a region.</p></details>
<details><summary>Separating native task, supplied after discovery</summary><p>Three new jobs P,Q,R have eligibility lists P:{1}, Q:{1,2}, R:{1,2}, with workers 1,2,3. Determine whether a distinct assignment exists and justify it. No geometric arrangement is supplied.</p><details><summary>Check the native conclusion</summary><p>No assignment exists: all three jobs have only workers 1,2 available. Neither identical-neighborhood class alone is oversized. The general restriction-and-injectivity interpretation succeeds where a duplicate-row heuristic does not.</p></details></details>
<details><summary>A large blank region that does not establish failure</summary>'''+figures['Q193-02-balanced']['svg']+'''<p>The four restricted jobs have four available workers. The blank region is inconclusive by itself; this complete instance admits a distinct assignment.</p></details>
<details><summary>Why the geometric reader must consider more than the largest region</summary>'''+figures['Q193-02-area-counterexample']['svg']+'''<p>The largest blank rectangle has area 16 and permits 4 jobs to use 4 workers. A smaller area 14 rectangle confines 2 jobs to 1 worker. Geometry proposes regions; native reasoning decides what each warrants.</p></details>
<script>
const NATIVE='''+payload+''';
const REC={view:'Q193-02-arranged',location:null,meaning:null,construction:null};
function assignmentCount(edges){let total=0;function visit(index,used){if(index===NATIVE.jobs.length){total++;return;}for(const worker of NATIVE.workers){if(!used.has(worker)&&edges.has(NATIVE.jobs[index]+'-'+worker)){used.add(worker);visit(index+1,used);used.delete(worker);}}}visit(0,new Set());return total;}
document.getElementById(REC.view).classList.add('active');
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{document.querySelectorAll('.view').forEach(v=>v.classList.remove('active'));document.querySelectorAll('[data-view]').forEach(x=>x.classList.remove('activeButton'));REC.view=b.dataset.view;document.getElementById(REC.view).classList.add('active');b.classList.add('activeButton');});
document.getElementById('recordLocation').onclick=()=>{const value=document.getElementById('location').value.trim();if(!value){document.getElementById('locationStatus').textContent='Record a location or an explicit refusal.';return;}REC.location={text:value,view:REC.view,time:Date.now()};document.getElementById('locationStatus').textContent='Recorded; no correctness feedback supplied.';};
document.getElementById('recordMeaning').onclick=()=>{if(!REC.location){document.getElementById('meaningStatus').textContent='Record the location first.';return;}const value=document.getElementById('meaning').value.trim();if(!value){document.getElementById('meaningStatus').textContent='Record an interpretation or uncertainty.';return;}REC.meaning={text:value,view:REC.view,time:Date.now()};document.getElementById('meaningStatus').textContent='Recorded; the new task is now visible.';document.getElementById('probe').style.display='block';};
function pairs(text){const compact=text.toUpperCase().replace(/\\s/g,'');if(!compact)return[];const chunks=compact.split(/[,;]+/);return chunks.map(x=>{const m=x.match(/^([A-H])[-:=]([1-8])$/);if(!m)throw Error('Use pairs such as A-3, separated by commas.');return[m[1],m[2]];});}
function key(pair){return pair[0]+'-'+pair[1];}
document.getElementById('check').onclick=()=>{const feedback=document.getElementById('feedback');try{const add=pairs(document.getElementById('additions').value),assignment=pairs(document.getElementById('assignment').value);const edges=new Set(NATIVE.eligible_pairs.map(key));const actual=[...new Set(add.map(key).filter(x=>!edges.has(x)))];actual.forEach(x=>edges.add(x));if(assignment.length!==8||new Set(assignment.map(x=>x[0])).size!==8)throw Error('Give exactly one worker for every job.');if(new Set(assignment.map(x=>x[1])).size!==8)throw Error('A worker is repeated.');if(assignment.some(p=>!edges.has(key(p))))throw Error('Some assigned pair is neither originally eligible nor added.');const prediction=document.getElementById('assignmentCount').value.trim();if(!/^\\d+$/.test(prediction))throw Error('Enter a nonnegative integer for the predicted count.');const count=assignmentCount(edges);REC.construction={added:actual,assignment,predicted_count:Number(prediction),actual_count:count,time:Date.now()};feedback.textContent=(actual.length===1?'Valid full assignment with a minimum number of added pairs. ':'Valid full assignment. The number of additions is not minimum. ')+(Number(prediction)===count?'The assignment count is correct.':'The assignment count is incorrect.');}catch(e){feedback.textContent=e.message;}};
document.getElementById('download').onclick=()=>{const blob=new Blob([JSON.stringify(REC,null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='Q193-02-reader-responses.json';a.click();URL.revokeObjectURL(a.href);};
</script></html>'''
    (out/'Q193-02-gallery.html').write_text(page)


if __name__=='__main__':
    main()
