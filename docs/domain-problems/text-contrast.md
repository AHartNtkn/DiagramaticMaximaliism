# Choose foregrounds that pass a contrast requirement

A designer knows the relative luminance of a background and wants every foreground luminance that satisfies the WCAG 2.2 minimum for ordinary text, including exact equality. Which foregrounds still work if the background changes? The subject record accepts rational luminances between 0 and 1. Supply the class of text and the effective luminances where it is rendered. Convert encoded colours to relative luminance separately. The rule has exceptions and a different threshold for large text. [WCAG 2.2 contrast minimum](https://www.w3.org/TR/WCAG22/#contrast-minimum) · [Contrast ratio](https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio) · [Relative luminance](https://www.w3.org/TR/WCAG22/#dfn-relative-luminance)

~~~sh
printf '%s\n' '{"kind":"text_contrast","background":"9/50","foreground":"1"}' > /tmp/contrast-initial.json
python3 tools/dm.py subject open /tmp/contrast-initial.json /tmp/contrast-study --need passing-foregrounds
printf '%s\n' '{"kind":"text_contrast","background":"1/5","foreground":"1"}' > /tmp/contrast-changed.json
python3 tools/dm.py subject refresh /tmp/contrast-study --source /tmp/contrast-changed.json
python3 tools/dm.py subject show /tmp/contrast-study --json
~~~

Open the new record's `index.html` and follow the comparison drawing. It labels each passing and failing interval, including its endpoints. Segment widths are schematic so the dark passing bands stay legible.

| Background relative luminance | All passing foreground luminances | Ratio for a white foreground |
| --- | --- | --- |
| 9/50 | [0, 1/900] and [197/200, 1] | 105/23 to 1 passes |
| 1/5 | [0, 1/180] | 21/5 to 1 fails |

The dark band's upper endpoint moves from 1/900 to 1/180. The entire light band disappears. For a foreground lighter than the changed background, the original ratio requires luminance at least $(9/2)(1/5+1/20)-1/20=43/40$, outside the luminance range. For a darker foreground, equality occurs at $(1/5+1/20)/(9/2)-1/20=1/180$. A white foreground has ratio $(1+1/20)/(1/5+1/20)=21/5$, below the required 9/2.

The WCAG criterion supplies the decision and this adapter supplies its translation to two polynomial inequalities. The root-coordinate engine discovers the boundary points and partitions the entire real interval. The subject reader consumes the checked cells, verifies that all possible ratio thresholds and domain endpoints occur, and checks the original lighter-to-darker ratio on each point or interval. The positive denominator makes the equality threshold unique on each side of the background, so the result covers every real foreground in each reported interval. Each record links to the translated source and the engine's original diagram. Choosing a visual medium and evaluating an entire rendered page involve additional design decisions. [Checked polynomial charts](../../tools/engines/root_coordinate_proofs/README.md)
