# Where does the next grapheme cluster begin?

Given a UTF-8 string made of ASCII letters and Regional Indicators (U+1F1E6 through U+1F1FF), group it into Unicode 17.0.0 extended grapheme clusters and explain any gap in the original text. A pair of indicators often renders as a single flag. The workbench labels each code point so the answer remains inspectable whichever glyphs a font supplies. [Unicode Standard Annex #29, revision 47](https://www.unicode.org/reports/tr29/tr29-47.html#Grapheme_Cluster_Boundary_Rules)

Run from the repository root, choosing a fresh output directory.

```sh
python3 tools/grapheme_trial/trial.py build --text 'a🇦🇧🇨b' --out /tmp/indicator-text
python3 tools/grapheme_trial/trial.py check /tmp/indicator-text --text 'a🇦🇧🇨b'
```

Open `/tmp/indicator-text/index.html`. Select the cluster containing indicators A and B. Its source span is [1, 3) in code points. Open offset 2 inside that cluster. The preceding run has one indicator, so B joins A. At offset 3 it has two, so C begins another cluster. Offset 3 is byte 9 in UTF-8 and unit 5 in UTF-16. The separate state diagram shows which possible prefix states can answer the same questions after every sequence of appends.

Use `--file TEXTFILE` instead of `--text` to read exact UTF-8, including any trailing characters. Whitespace, punctuation, combining marks, emoji outside this indicator range and non-ASCII letters are outside the trial. The program reports the first unsupported character and its original code-point offset. For an empty string it reports the sole gap at zero and zero clusters. To keep this source and its diagrams in the common subject workspace, use the same JSON shape as the [example subject](example.json).

```sh
python3 tools/dm.py subject open tools/grapheme_trial/example.json /tmp/grapheme-subject --need cluster-selection
```

Change the text in a copy of the example, then run `python3 tools/dm.py subject refresh /tmp/grapheme-subject --source edited.json`. Open the new subject record to see which positions changed their boundary verdict.

## What the designer supplied and what the CAD derives

The translation uses Unicode rules GB1, GB2, GB12, GB13 and GB999 on this alphabet. Letters each form one cluster. After a letter or the start of input, pair consecutive indicators from left to right. The four supplied descriptions of the final cluster are empty prefix, letter, unpaired indicator, and paired indicators. The two legal operations append a letter or an indicator. The task asks whether a further indicator begins a cluster. This choice of source abstraction, its transitions, and the proposed cluster boxes come from the adapter. [Translation and executable](trial.py)

The existing finite design engine derives the coarsest classes that retain the requested reading after all future appends. Empty, letter and paired indicators agree. An unpaired indicator differs immediately on the next indicator. The public view computes boundaries using the **derived** class transitions. By induction, a letter resets the indicator count, an indicator toggles its parity, and the next indicator joins exactly in the odd state. This proves agreement on every admitted text. The two states are necessary for a deterministic online reader with no prefix rereads. The one- and two-indicator prefixes end in the same code-point class but require opposite answers on the next indicator. Repeated undo of the actual text requires access to that text or an equivalent record. [Finite view construction](../README.md#derive-a-view-or-inspect-a-proof)

For a text of length *n*, both the direct parity reader and the diagram reader do *n* classifications and *n* state updates and need one bit of streaming state after classification. The workbench additionally stores the original text, the cluster spans, and *n* + 1 indexed positions, including run lengths and offsets. Those records let a reader inspect the evidence for a particular source selection. A symbolic reader retaining the same index can offer the same access and cost. The comparison does not measure human reading time.

## Check the external standard and a changed source

The bundled official test file has 766 cases. Four use only this alphabet. Each build runs both readers against the published divide and join markers on all four, with line numbers and original text recorded in `official.json`. The other cases exercise a wider Unicode domain. The independent symbolic reader also checks every gap on the user's own input, including empty text. [Official Unicode 17.0.0 conformance fixture](https://www.unicode.org/Public/17.0.0/ucd/auxiliary/GraphemeBreakTest.txt) · [Local fixture](GraphemeBreakTest-17.0.0.txt) · [Unicode license](UNICODE-LICENSE.txt)

Replace A in the example with an ASCII letter, yielding `ax🇧🇨b`. Now B starts a cluster at offset 2 and C joins it at offset 3. The same two-state diagram applies to both texts. The stored source positions and their boundary judgments must be recalculated. Comparing the texts at the same numeric offset answers a specific question about the edit. Preserving a user's selection through arbitrary text edits would also need a correspondence supplied by the editor. [Example subject](example.json)
