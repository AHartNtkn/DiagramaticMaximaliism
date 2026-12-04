from html.parser import HTMLParser
from itertools import groupby, product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .grapheme_trial import trial
else:
    from grapheme_trial import trial


class ShownGaps(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_summary = False
        self.summaries = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "summary":
            self.in_summary = True
        if tag == "a" and dict(attrs).get("class") == "cluster":
            self.links.append(dict(attrs)["href"])

    def handle_endtag(self, tag):
        if tag == "summary":
            self.in_summary = False

    def handle_data(self, data):
        if self.in_summary:
            self.summaries.append(data)


class GraphemeTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = TemporaryDirectory()
        cls.addClassCleanup(cls.root.cleanup)
        cls.bundle = Path(cls.root.name) / "sample"
        cls.text = "a🇦🇧🇨b"
        trial.build(cls.text, cls.bundle)
        cls.classes = trial.read(cls.bundle / "cad/quotient.json")["classes"]

    def test_original_source_and_official_positions(self):
        self.assertEqual(len(self.classes), 2)
        self.assertEqual(trial.read(self.bundle / "cad/report.json")["output"], ".")
        t = trial.read(self.bundle / "positions.json")
        self.assertEqual(t["gaps"][3]["utf16_unit"], 5)
        self.assertEqual(t["gaps"][3]["utf8_byte"], 9)
        self.assertEqual([c["text"] for c in t["clusters"]], ["a", "🇦🇧", "🇨", "b"])
        rendered = ShownGaps()
        rendered.feed((self.bundle / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(rendered.summaries, [f"Offset {i} · " + ("Joined" if i == 2 else "Boundary")
                                               for i in range(6)])
        self.assertEqual(rendered.links, ["#gap-0", "#gap-1", "#gap-3", "#gap-4"])
        fixture = trial.conformance(self.classes)
        self.assertEqual(fixture["official_cases"], 766)
        self.assertEqual([case["line"] for case in fixture["applicable"]], [307, 756, 757, 760])
        with self.assertRaisesRegex(ValueError, "different source text"):
            trial.check(self.bundle, "ax🇧🇨b")

    def test_clustering_against_batch_partition(self):
        # Independent implementation groups maximal runs first, then splits each RI run into pairs.
        for n in range(8):
            for word in product(("A", "🇦", "🇿"), repeat=n):
                text = "".join(word)
                expected = []
                for is_letter, chars in groupby(text, key=str.isascii):
                    part = "".join(chars)
                    width = 1 if is_letter else 2
                    expected.extend(part[i:i + width] for i in range(0, len(part), width))
                report = trial.trace(text, self.classes)
                self.assertEqual([c["text"] for c in report["clusters"]], expected)
                self.assertEqual(report["costs"]["indexed_positions"], len(text) + 1)

    def test_input_scope_and_empty_source(self):
        for char in [" ", "\n", "é", "𝒜", "\u0301"]:
            with self.subTest(char=char), self.assertRaisesRegex(ValueError, "code-point offset 1"):
                trial.classify("🇦" + char)
        t = trial.trace("", self.classes)
        self.assertEqual(t["clusters"], [])
        self.assertEqual([g["break"] for g in t["gaps"]], [True])

    def test_subject_revision_moves_a_bound_decision(self):
        with TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            before, after = tmp / "before", tmp / "after"
            trial.build_subject(trial.HERE / "example.json", before)
            edited = tmp / "new.json"
            trial.write(edited, {"kind": "regional_indicator_text", "text": "ax🇧🇨b"})
            result = trial.build_subject(edited, after, before)
            self.assertTrue(all((after / f).is_file() for f in result["artifacts"]))
            self.assertTrue(all((after / c["evidence"]).is_file() for c in result["claims"]))
            self.assertEqual(trial.read(after / "graphemes/comparison.json")["changed_shared_offsets"], [2, 3])
            self.assertIn("offset 2", result["claims"][-1]["detail"])


if __name__ == "__main__":
    unittest.main()
