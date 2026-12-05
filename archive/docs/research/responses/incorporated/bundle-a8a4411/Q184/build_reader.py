#!/usr/bin/env python3
"""Build the retrospective evidence reader; do not rerun any investigation.

Only Q184-03-reader.html and review/READER-QA.json are written. Every image is
the exact PNG byte sequence from a sealed designer artifact. No evaluator,
renderer, network service, external package, or private source file is used.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'Q184-03-reader.html'
QA_FILE = ROOT / 'review/READER-QA.json'
TITLE = 'Q184-03 — Later evidence reader'
FIGURES: list[dict] = []
EVIDENCE_LINKS: set[str] = set()
INPUT_HASHES: dict[str, str] = {}
STAGES: list[dict] = []


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def read_source(relative: str) -> bytes:
    path = (ROOT / relative).resolve()
    if ROOT not in path.parents:
        raise ValueError('Source path leaves the evidence directory: ' + relative)
    raw = path.read_bytes()
    previous = INPUT_HASHES.setdefault(relative, sha(raw))
    assert previous == sha(raw), 'Source changed during build: ' + relative
    return raw


def link(relative: str, label: str | None = None) -> str:
    read_source(relative)
    EVIDENCE_LINKS.add(relative)
    return f'<a href="{escape(relative, quote=True)}">{escape(label or relative)}</a>'


def refs(*paths: str) -> str:
    return '<p class="evidence"><strong>Evidence in the ZIP:</strong> ' + ' · '.join(link(p) for p in paths) + '.</p>'


def p(text: str, class_name: str = '') -> str:
    return f'<p{(" class=" + chr(34) + class_name + chr(34)) if class_name else ""}>{text}</p>'


def figure(relative: str, caption: str, alt: str) -> str:
    raw = read_source(relative)
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    width, height = struct.unpack('>II', raw[16:24])
    digest = sha(raw)
    encoded = base64.b64encode(raw).decode('ascii')
    fig_id = 'figure-' + re.sub(r'[^a-zA-Z0-9]+', '-', relative).strip('-')
    FIGURES.append({'path': relative, 'sha256': digest, 'bytes': len(raw),
                    'width': width, 'height': height, 'id': fig_id})
    svg_path = relative.removesuffix('.png') + '.svg'
    links = link(relative, relative) + ' · ' + link(svg_path, svg_path)
    eager = relative in ['designer-a/initial.png', 'designer-b/initial.png']
    return (
        f'<figure id="{fig_id}"><div class="figure-scroll">'
        f'<img src="data:image/png;base64,{encoded}" data-source="{relative}" '
        f'data-sha256="{digest}" width="{width}" height="{height}" '
        f'loading="{"eager" if eager else "lazy"}" alt="{escape(alt, quote=True)}">'
        '</div><figcaption>' + caption +
        f'<p class="fileline"><strong>Original files:</strong> {links}.</p>'
        f'<p class="digest">Embedded PNG SHA-256: <code>{digest}</code></p>'
        '</figcaption></figure>'
    )


def stage(identifier: str, role: str, summary: str, body: str) -> str:
    STAGES.append({'id': identifier, 'role': role, 'summary': summary})
    labels = {'question': 'Question / prediction', 'result': 'Result',
              'revision': 'Documented correction', 'control': 'Changed evidence',
              'evidence': 'Files and verification'}
    return (
        f'<details id="{identifier}" class="stage {role}" data-stage="{identifier}" data-role="{role}">'
        f'<summary><span class="kind">{labels[role]}</span><span>{escape(summary)}</span></summary>'
        f'<div class="stage-body">{body}</div></details>'
    )


def build_document() -> str:
    FIGURES.clear()
    EVIDENCE_LINKS.clear()
    INPUT_HASHES.clear()
    STAGES.clear()
    a_seal = json.loads(read_source('designer-a/final_manifest.json'))['sha256']
    b_seal = json.loads(read_source('designer-b/DELIVERABLES.sha256.json'))
    a_initial = json.loads(read_source('designer-a/prequestion_hashes.json'))['sha256']['initial.png']
    b_initial = json.loads(read_source('designer-b/initial.sha256.json'))['initial.png']
    assert sha(read_source('designer-a/initial.png')) == a_initial
    assert sha(read_source('designer-b/initial.png')) == b_initial

    opening = '''
<header id="top">
  <p class="eyebrow">Q184-03 · Retrospective presentation</p>
  <h1>Later evidence reader</h1>
  <p class="lead">Begin with the two original initial sheets. Open the later historical states only after inspecting those sheets and their native reading rules.</p>
  <p>This page was assembled after the investigations. It is a later presentation of preserved evidence, not the original working instrument and not a new blind trial. The embedded figures retain their exact source bytes.</p>
  <nav aria-label="Reading sections"><a href="#first-sheets">1. Original sheets</a><a href="#history-a">2. Source A history</a><a href="#history-b">3. Source B history</a><a href="#file-guide">4. File guide</a></nav>
</header>
<main>
<section id="first-sheets" aria-labelledby="first-heading">
  <h2 id="first-heading">1. Original initial sheets</h2>
  <ol class="view-order">
    <li>Read the native meanings and inspect both initial sheets below. Repeated names denote the same native element; different names denote distinct elements.</li>
    <li>Record any visible observation or question before opening a later stage. The printed order of identifiers supplies placement, not an algebraic order.</li>
    <li>Open a question or prediction stage before its separately closed result. Keep an earlier sheet available when a later sheet adds or corrects evidence.</li>
  </ol>
  <div class="rules"><h3>Allowed initial working moves</h3>
  <p>Copy or juxtapose a native record while preserving its operation name, every argument in order, and its result. Match repeated printed identifiers, follow labelled incidences, or trace a finite path. Reorder every copy consistently by one written identifier permutation. Mark a suspected equality or difference without erasing names. Request one fully specified native cell and attach its returned record.</p>
  <p>An uninspected cell is unknown. A missing arrow, empty position, or question mark does not assert absence, zero, or falsity. An unlabelled crossing does not identify native elements. New arithmetic, derived features, equivalence relations, or drawing conventions require separate explanation and justification. These were printable-sheet moves; this reader page performs no native queries.</p></div>
'''
    a_native = '''
<article id="initial-a" aria-labelledby="initial-a-heading">
<h3 id="initial-a-heading">Source A — original initial sheet</h3>
<p><strong>Native schema.</strong> Twelve distinct identifiers, <code>a00</code> through <code>a11</code>; a binary operation <code>compose(x,y)</code> and a unary operation <code>inverse(x)</code>. The declared laws are associativity of compose, <code>compose(a00,x)=x=compose(x,a00)</code>, and <code>compose(inverse(x),x)=a00=compose(x,inverse(x))</code>. These are recognized group axioms. That recognition was public mathematical background, not a conclusion from the drawing.</p>
<p><strong>Legend.</strong> The first two panels print the fixed first compose argument in their headings. A top-track name is the second argument; its arrow head names the native result on the lower track. In the inverse panel, the top name is the single argument. A short <code>→ name</code> below an input repeats that record’s literal result so a crossing arrow can be checked. Every track uses identifier order only; slope and distance have no declared meaning.</p>
<p><strong>Initial acquisition.</strong> Before values were viewed, the 24-cell cap allocated six inverse inputs, <code>a00…a05</code>, then the first eighteen lexicographic compose tuples: the full <code>a00</code> first-argument row and <code>compose(a01,a00…a05)</code>. Question marks and the sheet’s omitted-row notice identify the other uninspected cells.</p>
'''
    opening += a_native
    opening += figure('designer-a/initial.png',
        '<p><strong>Exact original pre-question image.</strong> Each solid arrow is one native operation record with its argument and result roles printed. The drawing uses copied identifier labels, not computed scores, ranks, or selected mathematical classes. Inspect it before the subsequent Source A stages.</p>',
        'Original Source A sheet with two literal compose panels, one inverse panel, and explicit unknown cells.')
    opening += refs('designer-a/schema_A.json', 'designer-a/prequestion_reader.md',
                    'designer-a/requests_initial.json', 'designer-a/records_initial.jsonl',
                    'designer-a/prequestion_hashes.json') + '</article>'
    opening += '''
<article id="initial-b" aria-labelledby="initial-b-heading">
<h3 id="initial-b-heading">Source B — original initial sheet</h3>
<p><strong>Native schema.</strong> Sixteen distinct identifiers, <code>b00</code> through <code>b15</code>; two total binary operations <code>meet(x,y)</code> and <code>join(x,y)</code>. Each is commutative, associative, and idempotent. The absorption laws are <code>meet(x,join(x,y))=x</code> and <code>join(x,meet(x,y))=x</code>. These are recognized lattice axioms. No derived order is supplied by the identifier spelling or by the initial drawing.</p>
<p><strong>Legend.</strong> Each panel names its operation. Every displayed row prints the ordered left and right arguments as <code>L</code> and <code>R</code>; the labelled ring prints the native result. The result column follows identifier spelling only. In a coverage grid, rows name left arguments and columns name right arguments: <code>+</code> means that literal input pair was requested and displayed, while <code>?</code> means uninspected.</p>
<p><strong>Initial acquisition.</strong> The first halves of the lexicographic input lists were traversed round-robin in alphabetical operation order, stopping at 24 cells. The batch asks join and meet at <code>(b00,b00)</code> through <code>(b00,b11)</code>. No returned value selected a request or a drawing coordinate.</p>
'''
    opening += figure('designer-b/initial.png',
        '<p><strong>Exact original pre-question image.</strong> The aligned panels repeat the same native argument pairs; each ring is the literal result for its own panel’s operation. Grid entries report acquisition, not a mathematical relation between the arguments. Inspect this sheet before opening the subsequent Source B stages.</p>',
        'Original Source B sheet with aligned join and meet records and native input coverage grids.')
    opening += refs('designer-b/B.schema.json', 'designer-b/READER_PREQUESTION.md',
                    'designer-b/initial.requests.json', 'designer-b/initial.records.jsonl',
                    'designer-b/initial.sha256.json')
    opening += '</article></section><div class="boundary"><strong>End of the initial evidence.</strong> The historical inquiries and outcomes begin below. Every later section is closed by default.</div>'

    a = '<section id="history-a" aria-labelledby="history-a-heading"><h2 id="history-a-heading">2. Source A — subsequent historical states</h2><p class="section-note">Read each question or prediction before its following result. Later mathematical conventions are stated where they enter.</p>'
    a += stage('a-01-question', 'question', 'A1 · First copied-path state and frozen prediction',
        p('The designer matched the printed output and input names to trace <code>a00→a01→a02→a00</code> under <code>compose(a01,−)</code>, and noticed three disjoint fragments <code>a03→a06</code>, <code>a04→a08</code>, and <code>a05→a07</code>. The inverse records joined <code>a04</code> to <code>a06</code> and <code>a05</code> to <code>a09</code>. These labelled comparisons selected a question about completing the paths and locating their inverse partners.') +
        p('The frozen first guess was <code>compose(a01,a06)=a09</code>. It was explicitly a weak creative label guess. Complete lawful continuations H and K agreed on all 24 inspected cells but returned <code>a09</code> and <code>a10</code> for that test; the figure did not logically prefer one label.') +
        figure('designer-a/paths_pretest.png',
            '<p>The actual intermediate move copies native compose records into paths, joining only equal printed names. Every solid arrow has fixed first argument <code>a01</code>; its tail supplies the second argument and its head the result. A dashed arrow to <code>?</code> is the unresolved native cell, not an inferred destination. The inverse cards retain their unary input/result roles. H and K are labelled as proposed continuations, not returned records.</p>',
            'Source A pretest copied paths, unresolved results, inverse record cards, and two labelled candidate continuations.') +
        refs('designer-a/inspection_01.md', 'designer-a/prediction_01.md',
             'designer-a/prediction_01_freeze.json', 'designer-a/continuation_H.json',
             'designer-a/continuation_K.json'))
    a += stage('a-01-result', 'result', 'A1 · Returned test and completed path sheet',
        p('The test returned <code>compose(a01,a06)=a09</code>. Eleven additional requests completed the fixed-left compose paths and the inverse cards, bringing the acquisition total to 36. Confirmation applies to that single predicted cell. Continuation H later failed as a complete description: it gave <code>inverse(a10)=a10</code>, whereas the native record gives <code>a07</code>. Both earlier continuation tables remain preserved.') +
        figure('designer-a/paths_completed.png',
            '<p>Each row now traces three literal <code>compose(a01,−)</code> records and returns to its starting name. The group laws together with the first closed path justify treating these triples as equivalence classes; that proof is additional mathematics. To test a proposed inverse on class identity, compare the inverse cards for two names in one row. The cards for <code>a03</code> and <code>a06</code> have results <code>a03</code> and <code>a04</code>, which occupy different rows. A later audit derives this same inverse failure from the initial 24 cells; completion made it directly readable but was not logically necessary to establish it.</p>',
            'Source A completed literal paths and full inverse cards.') +
        refs('designer-a/records_test01.jsonl', 'designer-a/records_completion.jsonl',
             'designer-a/after_test01.json', 'designer-a/inspection_02.md', 'review/FINAL-AUDIT.md'))
    a += stage('a-02-question', 'question', 'A2 · Revised inquiry and the next native acquisition',
        p('The revised question retains the twelve native identities and uses the four path classes as states: can right composition act on those states, and do the twelve native elements induce distinct actions? The designer recognized the standard action on cosets and derived the needed claim. If <code>x′=a01ᵏ·x</code>, associativity gives <code>x′·y=a01ᵏ·(x·y)</code>, so a fixed right argument sends a whole path class into one class. Right composition by its native inverse reverses the map.') +
        p('The four representatives were <code>a00,a03,a04,a05</code>. The identity-row products were already known. The next batch requested the 36 products whose left argument is <code>a03</code>, <code>a04</code>, or <code>a05</code> and whose right argument is any native identifier. Distinctness of the twelve resulting state maps was not assumed before those records were inspected.') +
        refs('designer-a/inspection_02.md', 'designer-a/action_inquiry_freeze.json',
             'designer-a/requests_action.json'))
    a += stage('a-02-result', 'result', 'A2 · Returned representative products and action cards',
        p('The 36 returned products brought the total to 72 native requests. The exact check found twelve distinct permutations of four states. Thus each native element can be identified by its whole permutation card. This does not identify a native element with the state containing it.') +
        figure('designer-a/action_cards.png',
            '<p><code>C0…C3</code> denote the four proved path classes, not native elements. A whole card is labelled by its fixed native <em>right</em> argument <code>y</code>. Its arrow from <code>Ci</code> ends at the class of <code>compose(representative(Ci),y)</code>; the four supporting native products are printed beneath the arrows. For <code>compose(x,y)</code>, follow the <code>x</code> card first and the <code>y</code> card second. Injectivity of the twelve cards and the proved action law license decoding the result.</p>',
            'Source A twelve four-state right-action cards with their supporting literal representative products.') +
        p('The useful boundary is specific: class identity does not support inherited inverse or binary compose, but the original native elements do act distinctly on the four classes. The complete proof and reconstructed native table are separate evidence files.') +
        p('<strong>Retrospective audit strengthening.</strong> Faithfulness, as well as inverse failure, already follows from the initial 24 native cells and the public laws. This is an additional audit deduction, not a claim about what the designer proved at first view. The 36 representative-product requests determine the exact labelled destinations displayed on these action cards; they do not logically decide faithfulness between live structural alternatives. The historical first label prediction remains narrower than either structural fact.') +
        refs('designer-a/records_action.jsonl', 'designer-a/action_data.json',
             'designer-a/action_verification.json', 'designer-a/reconstructed_A.table.json',
             'designer-a/RESULT.md', 'review/FINAL-AUDIT.md'))
    a += stage('a-03-question', 'question', 'A3 · A performed card calculation and frozen derived prediction',
        p('The designer followed the <code>a06</code> card and then the <code>a07</code> card from each of the four states. Their destinations match the <code>a03</code> card, giving the proof-derived prediction <code>compose(a06,a07)=a03</code>. This input pair had not been requested. Unlike the first hunch, a contrary lawful continuation is excluded by the proved action law and the checked distinctness of the cards.') +
        figure('designer-a/working_composition.png',
            '<p>The upper track is the input state, the middle track follows right composition by <code>a06</code>, and the lower track then follows right composition by <code>a07</code>. Matching a middle result to an identical middle input preserves state identity. The resulting whole permutation is decoded as one native element. The trace was performed on the action-card sheet and recorded before the test. This enlarged trace sheet was saved before the test and visually inspected afterward; it is not a second initial instrument.</p>',
            'Recorded Source A composition of the a06 and a07 state-action cards, with four complete traces.') +
        refs('designer-a/inspection_03.md', 'designer-a/prediction_02.md',
             'designer-a/prediction_02_freeze.json', 'designer-a/requests_calculator_check.json'))
    a += stage('a-03-result', 'result', 'A3 · Native check of the recorded card calculation',
        p('The additional evaluator request returned <code>compose(a06,a07)=a03</code>, matching the card calculation. It is one checked product produced by the working construction. The broader correctness claim uses the action proof and exact distinctness check, rather than extrapolating from this successful example.') +
        refs('designer-a/records_calculator_check.jsonl', 'designer-a/calculator.py',
             'designer-a/verify_action.py'))
    a += stage('a-04-control', 'control', 'A4 · Reduced reader resource and an extra observation',
        p('This control retains only the twelve <code>compose(a01,−)</code> records, <code>inverse(a03)=a03</code>, and the public laws. Other inverse cards and the action acquisition are withheld from the current reader resource. The original designer already knew their historical values, so this is not a fresh blind trial.') +
        figure('designer-a/resource_reduced.png',
            '<p>The path arrows retain their native compose roles. Only one inverse record remains visible. Complete lawful continuation P preserves each path class under inverse and predicts <code>inverse(a06)=a09</code>; continuation Q predicts <code>a04</code>. Both agree on all thirteen retained records. The extra cell <code>inverse(a06)</code> distinguishes them. The known inverse of <code>a03</code> provides the second input needed to finish the class-level counterexample if Q’s value is returned.</p>',
            'Source A reduced-resource sheet with four native paths, one retained inverse card, and alternative predictions.') +
        refs('designer-a/resource_control.md', 'designer-a/resource_control_freeze.json',
             'designer-a/resource_evidence.jsonl', 'designer-a/resource_continuation_P.json',
             'designer-a/resource_continuation_Q.json'))
    a += stage('a-04-result', 'result', 'A4 · Performed observation and later restored-evidence sheet',
        p('The repeated native request returned <code>inverse(a06)=a04</code>. It is charged as request 74, and is the only repeated acquisition in the 74-request, 73-distinct-cell investigation. Together with retained <code>inverse(a03)=a03</code>, it completes the reopened inverse inquiry.') +
        figure('designer-a/resource_restored.png',
            '<p><strong>Explicitly later replay.</strong> The two argument identifiers are different native elements in the same class <code>C1</code>. Their inverse results belong to <code>C1</code> and <code>C2</code>. A function of input-class identity alone therefore cannot supply the result class. This after-state sheet was drawn from the retained records and the already performed repeated request; it made no new native query and is not credited as a new discovery.</p>',
            'Later Source A control replay displaying the retained and restored inverse records with their class destinations.') +
        refs('designer-a/records_resource_check.jsonl', 'designer-a/resource_control_result.json',
             'designer-a/render_control_after.py', 'designer-a/accounting.json'))
    a += '</section>'

    b = '<section id="history-b" aria-labelledby="history-b-heading"><h2 id="history-b-heading">3. Source B — subsequent historical states</h2><p class="section-note">The original second sheet and its corrected coverage annotation are separate historical versions. The later control caption correction is also identified.</p>'
    b += stage('b-01-question', 'question', 'B1 · First observation, completion question, and frozen prediction',
        p('The designer observed that the initial meet rings all print <code>b00</code>, while each join ring repeats its row’s right argument. The four still-uninspected right arguments in the <code>b00</code> coverage row selected a limited question: does that behavior extend to all sixteen native identifiers?') +
        p('The frozen predictions were <code>meet(b00,y)=b00</code> for <code>y=b12,b13,b14,b15</code>. Continuation C makes <code>b00</code> least in a complete chain; continuation D places <code>b12</code> below <code>b00</code>. Both are complete lawful native definitions agreeing on the first 24 cells, but they disagree on <code>meet(b00,b12)</code>. The prediction is labelled as pattern-extension judgment, not an inference from identifier order.') +
        refs('designer-b/OBSERVATIONS_01.md', 'designer-b/PREDICTION_01.json',
             'designer-b/PREDICTION_01.sha256', 'designer-b/initial.continuation.C.json',
             'designer-b/initial.continuation.D.json'))
    b += stage('b-01-result', 'result', 'B1 · Returned completion records and their limited scope',
        p('All four requested meet cells returned <code>b00</code>, bringing the native total to 28. Commutativity and absorption then derive <code>join(b00,y)=y</code> for those arguments without querying those four join cells. Together with the first records this establishes the least-element behavior. It does not provide a substantive distinction among the remaining native labels, and the history preserves it as a limited first stage.') +
        refs('designer-b/test01.requests.json', 'designer-b/test01.records.jsonl',
             'designer-b/STEP_02_PLAN.md', 'designer-b/REPORT.md'))
    b += stage('b-02-question', 'question', 'B2 · Change the fixed argument and inspect additional records',
        p('The next exploratory move copied the two-panel native layout and changed the fixed left argument to <code>b01</code>. It requested both operations for right arguments <code>b02…b15</code>, a 28-cell batch. This provides comparisons beyond the completed <code>b00</code> row; it does not yet install the later paired-result definition.') +
        refs('designer-b/STEP_02_PLAN.md', 'designer-b/second.requests.json',
             'designer-b/prepare_second.py'))
    b += stage('b-02-result', 'result', 'B2 · Original second sheet, including its documented coverage defect',
        p('The 28 returned records brought the native total to 56. Their first inspection used the original second PNG shown here. Its native argument/result rows are correct, but its coverage grids incorrectly call earlier queried cells absent from this page uninspected. Preserve that defect as part of the historical state; use the separately closed correction below for an accurate cumulative coverage grid.') +
        figure('designer-b/second.png',
            '<p><strong>Original historical second image, not the corrected version.</strong> Each row fixes <code>L=b01</code>, prints its right argument, and locates the literal result in the panel named join or meet. Equal result labels across selected right arguments prompted a new comparison. The coverage grid is the failed part of this layout: <code>?</code> here is unreliable for cells acquired on an earlier sheet. No native output is changed by the later correction.</p>',
            'Original Source B second literal sheet, with correct operation rows and its preserved coverage annotation defect.') +
        refs('designer-b/second.records.jsonl', 'designer-b/second.sha256.json',
             'designer-b/OBSERVATIONS_02.md', 'designer-b/REVISION_LOG.md'))
    b += stage('b-02-correction', 'revision', 'B2 · Coverage correction, with every native row retained',
        figure('designer-b/second_corrected.png',
            '<p>The corrected grids distinguish <code>+</code> for a record shown on the current page, <code>k</code> for an earlier queried input pair, and <code>?</code> for an input pair not queried. This describes acquisition history, not values deduced by commutativity or absorption. Every native argument/result row is retained from the original second sheet. The first renderer version was recovered afterward and verified against its recorded hash; that recovery is not represented as a separately retained original file.</p>',
            'Corrected Source B second sheet with separate marks for current-page and earlier queried native cells.') +
        refs('designer-b/REVISION_LOG.md', 'designer-b/renderer_version_recovery.json',
             'designer-b/render_working_v1_recovered.py', 'designer-b/render_working.py'))
    b += stage('b-03-question', 'question', 'B3 · Paired-result construction and frozen context tests',
        p('The two panels give the same meet result and the same join result for distinct labels <code>b02</code> and <code>b03</code>. After inspecting those repetitions, the designer chose the ordered pair <code>s(y)=(meet(b01,y), join(b01,y))</code>. The construction question is whether native labels with equal <code>s</code>-pairs can replace one another in later native meet/join arguments without changing the resulting <code>s</code>-pair. This proposed operation on pairs is not assumed to be coordinatewise meet or join.') +
        p('The frozen prediction puts both <code>meet(b02,b03)</code> and <code>join(b02,b03)</code> in <code>{b02,b03}</code>, without guessing a direction from nominal label order. A complete chain-branch continuation supports representative-independent operations on the pairs; a complete fork-branch continuation does not. Both satisfy all declared laws and all 56 inspected records. Their native test outputs disagree.') +
        figure('designer-b/signature_pretest.png',
            '<p>The top cards copy four literal records with fixed left argument <code>b01</code>. The new ordered-pair convention is explicitly introduced; equal pairs do not identify the native labels. The lower comparison keeps the second meet argument <code>b02</code> fixed, uses declared idempotence for <code>meet(b02,b02)</code>, replaces only the first argument by <code>b03</code>, and leaves that result unknown. Commutativity relates the displayed context to the requested <code>meet(b02,b03)</code> cell. The additional join test also remains blank.</p>',
            'Source B pretest paired-result working sheet with explicit native contexts and unknown cross-label test results.') +
        refs('designer-b/OBSERVATIONS_02.md', 'designer-b/PREDICTION_02.json',
             'designer-b/PREDICTION_02.sha256', 'designer-b/signature_pretest.sha256.json',
             'designer-b/signature.continuation.chains.json',
             'designer-b/signature.continuation.forks.json'))
    b += stage('b-03-result', 'result', 'B3 · Returned context tests and the later proved witness',
        p('The native results are <code>meet(b02,b03)=b00</code> and <code>join(b02,b03)=b04</code>. Both set-valued predictions failed. The acquisition total is now 58 distinct cells. Applying <code>s</code> to these native results gives pairs different from the unchanged idempotent contexts, so the attempted substitution fails for both operations.') +
        figure('designer-b/signature_posttest.png',
            '<p>The result labels now occupy the same formerly blank native argument contexts. The printed “Before test” prediction is retained as the historical failed prediction, not as a claim about the filled results. The meet output <code>b00</code> has pair <code>(b00,b01)</code>; the join output <code>b04</code> has pair <code>(b01,b04)</code>. Each differs from <code>s(b02)=(b00,b04)</code>.</p>',
            'Source B context sheet after the native meet and join test results are inserted, with the earlier prediction retained.') +
        figure('designer-b/final_witness.png',
            '<p><strong>Final depiction after proof.</strong> The five named native elements are proved closed under both operations. The new upward convention is <code>x≤y</code> exactly when <code>meet(x,y)=x</code>; it was not part of the initial renderer. The displayed distributivity calculation has results <code>b01</code> and <code>b00</code>, which are distinct identifiers. This five-label picture does not assert that these are every element below <code>b04</code>.</p><p>The designer had already recognized during model construction that a collision of the ordered-pair function rules out distributivity. These probes are credited with deciding representative substitution and supplying this explicit witness, not with first establishing existential nondistributivity. The final figure’s 59-request footer includes the later repeated control query shown next.</p>',
            'Source B final proved substitution counterexamples, five-label closed structure, and explicit distributivity witness.') +
        refs('designer-b/test02.records.jsonl', 'designer-b/TEST_02_RESULT.md',
             'designer-b/proof.json', 'designer-b/derived_cells_with_provenance.json',
             'designer-b/verify_all.py', 'designer-b/REPORT.md'))
    b += stage('b-04-control', 'control', 'B4 · Remove the cross-label probes from the reader resource',
        p('The reduced reader keeps the 56 fixed-anchor records and the public laws but loses both cross-label probe records. Complete chain-branch and fork-branch definitions still agree on that exact retained evidence and disagree on whether the proposed operations on <code>s</code>-pairs are well-defined. The designer already knows the historical probe values; this is an evidence-removal control.') +
        figure('designer-b/control_before.png',
            '<p>The retained equal pairs are printed beside two complete lawful alternatives. The extra native observation is <code>meet(b02,b03)</code>: chain branches predict <code>b02</code>, fork branches <code>b00</code>. The restored-result field is still <code>?</code> in this before-state. Its footer names the eventual 59-request total; the unknown field records what is absent from the reduced reader evidence.</p>',
            'Source B reduced-resource control before restoring the cross-label meet observation.') +
        refs('designer-b/CONTROL_FROZEN.json', 'designer-b/CONTROL_FROZEN.sha256',
             'designer-b/control.requests.json'))
    b += stage('b-04-result', 'result', 'B4 · Repeated observation and the corrected after-state caption',
        p('The same-role repeated query returned <code>meet(b02,b03)=b00</code>. It is request 59, leaving 58 distinct acquired cells. Retained idempotence and the two equal input pairs now combine with the restored cell to complete the failed-meet-substitution proof again.') +
        figure('designer-b/control_after.png',
            '<p><strong>Current corrected after-state image.</strong> Its caption now distinguishes removal of the original two probe cards from restoration of one observation. The native result <code>b00</code> gives output pair <code>(b00,b01)</code>, whereas the retained unchanged context gives <code>(b00,b04)</code>. The latter coordinates differ, so the reopened inquiry is finished.</p><p>This is the documented post-seal caption correction. Only that caption changed in the SVG; the PNG was then rerendered. Prediction evidence and the native ledger were not changed. The prior after-state image, renderer, and seal remain available in the correction-history directory. This page embeds the corrected top-level image, not the stale earlier replay.</p>',
            'Corrected Source B control after-state showing the restored meet result and completed counterexample.') +
        refs('designer-b/control.records.jsonl', 'designer-b/CONTROL_RESULT.md',
             'designer-b/POST_SEAL_CORRECTION_2026-12-05.md',
             'designer-b/POST_SEAL_CORRECTION_2026-12-05.json',
             'designer-b/post_seal_corrections/2026-12-05_control_after_caption/prior_control_after.png',
             'designer-b/SEAL_02.json', 'designer-b/ACCOUNTING.json'))
    b += '</section>'

    files = '<section id="file-guide" aria-labelledby="file-heading"><h2 id="file-heading">4. File guide</h2>'
    files += stage('evidence-files', 'evidence', 'Original records, guides, commitments, and offline verification',
        p('Every displayed PNG is embedded directly as a data URI, so the images, native rules, captions, and staged reading remain available when this HTML file is opened alone without a network. Filename links are optional links to the surrounding ZIP directory: unpack the archive while retaining its directory structure to use them. SVG links provide the original scalable drawings. This page neither submits native queries nor provides an editable working interface.') +
        p('The opening images are checked against their initial manifests; all fifteen images are checked against the designers’ current seals. The historical before/after versions remain separate, including both second-sheet coverage versions for B and its corrected control caption. Default-closed sections implement a reading order; they are not an access-control boundary or a fresh experimental blinding procedure.') +
        refs('METHOD.md', 'designer-a/WORKING_GUIDE.md', 'designer-a/RESULT.md',
             'designer-a/final_manifest.json', 'designer-a/audit.json', 'designer-a/replay_report.json',
             'designer-a/native_ledger.jsonl', 'designer-b/WORKING_MOVES.md',
             'designer-b/REPORT.md', 'designer-b/DELIVERABLES.sha256.json',
             'designer-b/verification.json', 'designer-b/native_ledger.jsonl') +
        p('The builder uses Python’s standard library and verifies embedded-byte hashes, figure order, closed stages, internal anchors, relative evidence links, and the absence of external display dependencies. It writes only this HTML and its reader QA record; the designer and custodian files remain unchanged. Run <code>python build_reader.py --check-only</code> to check an existing page.'))
    files += '</section></main><footer><p>Later evidence presentation · 15 exact embedded figures · No external fonts, scripts, stylesheets, libraries, or image requests.</p><p><a href="#top">Return to the view order</a></p></footer>'

    css = '''
:root{color-scheme:light;--ink:#1d2a37;--muted:#536171;--paper:#fffdf8;--line:#cbd3da;--accent:#215a78;--tint:#eff4f7}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header,main,footer{max-width:1180px;margin:auto;padding:0 30px}header{padding-top:42px}h1{font-size:clamp(2.2rem,5vw,3.4rem);line-height:1.14;margin:10px 0 18px;font-weight:730;letter-spacing:-.025em}h2{font-size:1.7rem;line-height:1.3;margin:58px 0 20px}h3{font-size:1.27rem;line-height:1.4;margin:30px 0 12px}p{margin:14px 0}.eyebrow{font-size:.8rem;text-transform:uppercase;letter-spacing:.12em;color:var(--muted)}.lead{font-size:1.24rem;max-width:850px}.section-note,.fileline,.evidence{color:var(--muted)}a{color:#155879;text-decoration-thickness:1px;text-underline-offset:3px;overflow-wrap:anywhere}a:hover{text-decoration-thickness:2px}nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin:26px 0 34px;font-size:.95rem}code{font: .91em/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;background:#edf1f4;padding:.12em .27em;border-radius:3px;overflow-wrap:anywhere}li{margin:10px 0}.view-order{padding-left:24px}.rules{border-left:4px solid var(--accent);background:var(--tint);padding:1px 22px 14px;margin:28px 0 38px}.rules h3{margin-top:18px}article{margin:42px 0 54px}figure{margin:26px 0 30px;border:1px solid var(--line);border-radius:9px;overflow:hidden;background:white}.figure-scroll{overflow:auto;background:#fffdf8}figure img{display:block;max-width:100%;height:auto;margin:auto}figcaption{padding:6px 20px 13px;border-top:1px solid var(--line);font-size:.96rem}figcaption p{margin:12px 0}.fileline,.evidence{font-size:.88rem}.digest{font-size:.73rem;color:var(--muted);overflow-wrap:anywhere}.digest code{background:none;padding:0}.boundary{border-top:2px solid var(--accent);border-bottom:1px solid var(--line);padding:20px 0;margin:48px 0 0}.stage{margin:16px 0;border:1px solid var(--line);border-radius:8px;background:#fff}.stage summary{cursor:pointer;padding:18px 22px;font-size:1.03rem;line-height:1.45;font-weight:650;list-style-position:outside;margin-left:17px}.stage summary:hover{background:#f5f8fa}.stage summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px}.kind{display:inline-block;font-size:.71rem;text-transform:uppercase;letter-spacing:.06em;font-weight:650;color:var(--accent);margin-right:14px}.result .kind{color:#6a4f2d}.revision .kind{color:#654b72}.stage-body{padding:0 22px 18px;border-top:1px solid var(--line)}.stage-body>p:first-child{margin-top:20px}.stage-body figure{margin-left:0;margin-right:0}.stage-body figure img{max-width:100%}footer{margin-top:54px;border-top:1px solid var(--line);padding-top:18px;padding-bottom:34px;color:var(--muted);font-size:.87rem}section,article,details{scroll-margin-top:22px}
@media(max-width:650px){body{font-size:16px}header,main,footer{padding-left:16px;padding-right:16px}header{padding-top:24px}h2{font-size:1.45rem}.stage summary{padding:15px 12px;margin-left:15px}.kind{display:block;margin-bottom:4px}.stage-body{padding-left:12px;padding-right:12px}figcaption{padding-left:12px;padding-right:12px}.rules{padding-left:15px;padding-right:14px}nav{gap:8px 18px}}
@media print{body{font-size:10pt}header,main,footer{max-width:none;padding-left:0;padding-right:0}nav{display:none}figure{break-inside:avoid}details:not([open])>.stage-body{display:none}a{color:inherit}.digest{font-size:7pt}h2{break-after:avoid}}
'''
    document = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' +
        f'<title>{escape(TITLE)}</title><meta name="description" content="A later, staged presentation of preserved initial sheets and subsequent historical evidence.">' +
        '<style>' + css + '</style></head><body>' + opening + a + b + files + '</body></html>\n')
    for item in FIGURES:
        directory, name = item['path'].split('/', 1)
        seal = a_seal if directory == 'designer-a' else b_seal
        assert item['sha256'] == seal[name], 'Image differs from designer seal: ' + item['path']
    return document


class ReaderParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images=[]
        self.details=[]
        self.ids=[]
        self.anchors=[]
        self.external_display=[]
        self.in_title=False
        self.title=''
        self.detail_depth=0
        self.events=[]
        self.scripts=0

    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if tag=='title':self.in_title=True
        if tag=='details':
            self.details.append({'attributes':d,'depth_before':self.detail_depth})
            self.events.append(('details',d.get('data-stage')))
            self.detail_depth+=1
        if tag=='img':
            self.images.append(d)
            self.events.append(('image',d.get('data-source')))
            if not d.get('src','').startswith('data:image/png;base64,'):
                self.external_display.append(('img',d.get('src')))
        if tag=='a':self.anchors.append(d.get('href',''))
        if tag in ['iframe','embed','object','audio','video','link']:
            self.external_display.append((tag,d))
        if tag=='script':self.scripts+=1

    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
        if tag=='details':self.detail_depth-=1

    def handle_data(self,data):
        if self.in_title:self.title+=data


def verify_document(document: str) -> dict:
    parsed=ReaderParser()
    parsed.feed(document)
    assert parsed.title==TITLE
    assert len(parsed.images)==15
    assert len(parsed.details)==18
    assert parsed.detail_depth==0
    assert len(parsed.ids)==len(set(parsed.ids))
    assert all('open' not in d['attributes'] for d in parsed.details)
    assert all(d['depth_before']==0 for d in parsed.details), 'History/result details must be independent siblings.'
    assert parsed.events[:2]==[('image','designer-a/initial.png'),('image','designer-b/initial.png')]
    assert parsed.events[2]==('details','a-01-question')
    opening=document[:document.index('<details id="a-01-question"')]
    assert opening.count('<strong>Native schema.</strong>')==2
    assert opening.count('<strong>Legend.</strong>')==2
    assert 'Allowed initial working moves' in opening
    assert 'compose(a00,x)=x=compose(x,a00)' in opening
    assert 'meet(x,join(x,y))=x' in opening
    assert 'join(x,meet(x,y))=x' in opening
    assert not parsed.external_display
    assert parsed.scripts==0
    assert '@import' not in document and 'url(' not in document
    expected_images=[
        'designer-a/initial.png','designer-b/initial.png',
        'designer-a/paths_pretest.png','designer-a/paths_completed.png',
        'designer-a/action_cards.png','designer-a/working_composition.png',
        'designer-a/resource_reduced.png','designer-a/resource_restored.png',
        'designer-b/second.png','designer-b/second_corrected.png',
        'designer-b/signature_pretest.png','designer-b/signature_posttest.png',
        'designer-b/final_witness.png','designer-b/control_before.png','designer-b/control_after.png']
    assert [d['data-source'] for d in parsed.images]==expected_images
    a_seal=json.loads(read_source('designer-a/final_manifest.json'))['sha256']
    b_seal=json.loads(read_source('designer-b/DELIVERABLES.sha256.json'))
    image_checks=[]
    for attributes in parsed.images:
        relative=attributes['data-source']
        decoded=base64.b64decode(attributes['src'].split(',',1)[1],validate=True)
        actual=read_source(relative)
        assert decoded==actual
        assert sha(decoded)==attributes['data-sha256']
        directory,name=relative.split('/',1)
        assert sha(decoded)==(a_seal if directory=='designer-a' else b_seal)[name]
        dimensions=struct.unpack('>II',decoded[16:24])
        assert dimensions==(int(attributes['width']),int(attributes['height']))
        image_checks.append({'path':relative,'sha256':sha(decoded),'bytes':len(decoded),
                             'dimensions':list(dimensions),'exact_source_bytes':True})
    checked_relative=set()
    for href in parsed.anchors:
        if href.startswith('#'):
            assert href[1:] in parsed.ids, 'Missing internal anchor: '+href
        else:
            assert '://' not in href and not href.startswith('//')
            read_source(href)
            checked_relative.add(href)
    expected_b_after=json.loads(read_source('designer-b/POST_SEAL_CORRECTION_2026-12-05.json'))['changed_existing_artifacts']['control_after.png']['after_sha256']
    assert next(i['sha256'] for i in image_checks if i['path']=='designer-b/control_after.png')==expected_b_after
    assert image_checks[0]['sha256']==json.loads(read_source('designer-a/prequestion_hashes.json'))['sha256']['initial.png']
    assert image_checks[1]['sha256']==json.loads(read_source('designer-b/initial.sha256.json'))['initial.png']
    positions={d['attributes']['data-stage']:i for i,d in enumerate(parsed.details)}
    for prefix in ['a-01','a-02','a-03','b-01','b-02','b-03']:
        assert positions[prefix+'-question']<positions[prefix+'-result']
    for prefix in ['a-04','b-04']:
        assert positions[prefix+'-control']<positions[prefix+'-result']
    assert positions['b-02-result']<positions['b-02-correction']<positions['b-03-question']
    for relative,digest in INPUT_HASHES.items():
        assert sha((ROOT/relative).read_bytes())==digest,'Input changed during the reader build: '+relative
    return {'retrospective_presentation_not_original_instrument':True,
            'title_contains_no_discovered_question_or_result':parsed.title,
            'embedded_figures':len(parsed.images),'embedded_image_checks':image_checks,
            'both_original_initial_figures_precede_every_history_section':True,
            'opening_has_native_schema_legends_and_allowed_moves':True,
            'default_closed_details':len(parsed.details),
            'historical_sections':len(parsed.details)-1,
            'independent_sibling_details_without_nested_result_reveals':True,
            'detail_roles':[d['attributes'].get('data-role') for d in parsed.details],
            'inline_scripts':parsed.scripts,'external_display_dependencies':len(parsed.external_display),
            'relative_zip_evidence_links_checked':len(checked_relative),
            'all_internal_anchors_resolve':True,
            'b_original_second_and_corrected_second_both_embedded':True,
            'b_current_corrected_control_after_hash_confirmed':True,
            'read_input_files_unchanged':len(INPUT_HASHES),
            'native_queries':0,
            'standalone_scope':'All figures, native rules, captions and native disclosure controls work from this HTML alone. Optional evidence-file links require the unpacked ZIP directory.',
            'limitations':['The page is retrospective and is not a new blind trial.',
                           'Closed details are presentation controls, not information access controls.',
                           'Source PNGs retain their original raster resolution; original SVG links require the surrounding ZIP.',
                           'No editing, native evaluator or discovery mechanism is implemented here.']}


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true',help='Validate the existing HTML without writing any file.')
    args=parser.parse_args()
    if args.check_only:
        document=OUTPUT.read_text(encoding='utf-8')
        report=verify_document(document)
    else:
        document=build_document()
        report=verify_document(document)
        OUTPUT.write_text(document,encoding='utf-8')
        report.update({'built_utc':datetime.now(timezone.utc).isoformat(),
                       'html_sha256':sha(OUTPUT.read_bytes()),'html_bytes':OUTPUT.stat().st_size,
                       'builder_sha256':sha(Path(__file__).read_bytes()),
                       'write_targets':['Q184-03-reader.html','review/READER-QA.json'],
                       'read_input_sha256':dict(sorted(INPUT_HASHES.items()))})
        QA_FILE.parent.mkdir(parents=True,exist_ok=True)
        QA_FILE.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'mode':'check-only' if args.check_only else 'built',
                      'html':str(OUTPUT),'embedded_figures':report['embedded_figures'],
                      'closed_details':report['default_closed_details'],
                      'relative_links_checked':report['relative_zip_evidence_links_checked'],
                      'native_queries':0,'external_display_dependencies':0},indent=2))


if __name__=='__main__':
    main()
