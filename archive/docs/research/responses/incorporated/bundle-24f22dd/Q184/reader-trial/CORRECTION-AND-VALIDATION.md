# Correction and validation

## Result and scope

The corrected A1 height reading gives **8, 8, 0** for second factors **1, 2, 3**. Every saved first label-based A1 prediction and every saved A2, B1, and B2 task prediction agrees with `designer/ANSWERS.md` and the relevant existing independent certificate records. The two preserved first literal-height errors are exactly the failures repaired by the new A1 PNG.

**This second reading is not a fresh blind trial.** I retained the first label-based answers and the observed height-rule failure. I reread A1 prose without embedded SVG and viewed only the corrected A1 PNG. I saved `SECOND-A1-READING.md` and its JSON before opening the native answers or certificates. The two first-reading files remain byte-for-byte unchanged.

No additional native evaluation was performed. This stage read existing outputs, compared recorded values, normalized rational numbers for equality, and looked up already recorded action-table entries. It did not execute an evaluator or solver, inspect a native implementation, or regenerate certificates.

## 1. Version identity and exposure

The corrected second reading was recorded at `2026-12-05T15:27:14.141900+00:00`. This comparison was recorded at `2026-12-05T15:30:42.642536+00:00`.

The actual corrected A1 PNG hash is `7c8546743464cb90fd4f6e2b1b978d2e72df309279c838a4952edf041cbd3771`; it matches `PREVIEW-SEAL.json`. The actual `PREVIEW-PROVENANCE.json` hash also matches that seal. The A reader page, corrected PNG, preview seal, and provenance file retained those hashes through this validation.

The designer provenance file reports that the first reader received a stale PNG with centered left endpoints while its aligned SVG and reader HTML had already been sealed. I observed the layout difference directly between the two image exposures. The provenance file reports a reconstructed stale PNG hash of `4a7f75dc654d0c8cd04d75da81f3a23de5c1eb69dd9580fb8164481483f80b50`, but explicitly does not claim byte identity with the first exposure. I did not view the reconstructed draft. I did not capture the original PNG hash or data URL; the initial image remains in this agent’s original tool response.

The first raw-HTML exposure note remains unchanged: portions of embedded visible SVG markup, including coordinates, were displayed during the initial page read. No embedded SVG markup was read in this second stage. Neither stage is a human-perception study.

## 2. Corrected A1 reading, fixed before native access

The corrected PNG places left `p`, `q`, `r` at the top, middle, and bottom heights, respectively. Its right marks use that same order. Its footer now explicitly instructs height comparison.

| Second factor | k(12) versus u(second) | k(second) versus u(5) | k(5) versus u(10) | Second height prediction | Native certificate |
|---:|---|---|---|---:|---:|
| 1 | bottom / middle: unequal | top / bottom: unequal | top / bottom: unequal | 8 | 8 |
| 2 | bottom / middle: unequal | middle / bottom: unequal | top / bottom: unequal | 8 | 8 |
| 3 | bottom / middle: unequal | bottom / bottom: equal | top / bottom: unequal | 0 | 0 |

Where all comparisons differ, the retained first left mark is `p` at the top and the last right mark is `q` in the middle. Their stroke in the `u=p` panel has ID 8. Hence `12·1·5·10 = 8`, and only replacement 3 forces zero. These values and comparisons were recorded in `SECOND-A1-READING.json` before certificate access.

### Exact first failure repaired

| Reading | Replacement 1 | Replacement 2 | Replacement 3 | Zero-forcing choice |
|---|---:|---:|---:|---:|
| First PNG, endpoint-label equality | 8 | 8 | 0 | 3 |
| First PNG, literal page height rule | 8 | 0 | 8 | 2 |
| Corrected PNG, literal height rule | 8 | 8 | 0 | 3 |
| Existing native word certificates | 8 | 8 | 0 | 3 |

The old equal-height left marks caused the second comparison to treat `k(2)=q` and `u(5)=r` as equal, and to treat `k(3)=r` and `u(5)=r` as unequal. Moving left `r` to the bottom repairs both errors. Moving left `p` to the top restores the declared label/height relation throughout all three panels. The original word already read as 8 under either first rule; its value did not change. No first prediction was overwritten.

`consequence-verification.json → A → word_tasks` records partial products `[12,4,4,8]`, `[12,8,4,8]`, and `[12,12,0,0]`. The relevant pair/triple certificate rows agree with those stored word results. I read those rows without evaluating new products.

## 3. Comparison of the other frozen first predictions

| Task or recorded claim | Frozen first prediction | Existing answer/certificate evidence | Outcome |
|---|---|---|---|
| A2 `7·11·14` | 6; traces `p→r→p→q`, `q→p→r→p` | `supplement-verification.json/A_words`: result 6; `consequence-verification.json/A/action_rows_p_q_r` agrees with every trace step | Match |
| A2 `12·7·1·14` | 0; traces `p→r→q→r→0`, `q→p→0→0→0` | Supplement word result 0; stored action rows and zero preservation agree with every trace step | Match |
| A2 needs more information than A1 | 7, 11, 14 lack A1’s unique nonzero output and nonzero zero-input | `ANSWERS.md/A2` and stored action rows state/show three distinct nonzero outputs | Match |
| B1 contributing rows | Nine pairs with numerators totaling 240286 | `ANSWERS.md/B1`; `consequence-verification.json/B/cut_certificate/crossing_edges` agrees after unordered-pair comparison and rational normalization | Match |
| B1 selected injection and binary energy | `120143/10437` | Cut certificate records the same injection, crossing sum, and energy; `B-boundary-certificate.json` experiment 21 records the same energy | Match |
| B1 rational tuple q(0) | `31848/3479` | `consequence-verification.json/B/fresh_rational_certificate/injection[0]` | Match |
| B1 weight distinction | 15 boundary-pair weights are distinct from the 18 physical-edge conductances | `ANSWERS.md/B1` makes the same distinction | Match |
| B2 simultaneous zero within unit square | `(38/51,29/51)` | `consequence-verification.json/B/simultaneous_zero` records those coordinates and native currents `[0,0]` | Match |
| B2 Q directions | edge 9 `5→4`, edge 10 `5→6` | `supplement-verification.json/B_Q` records these directions and currents `−1209/4970`, `2577/69580` | Match |
| B2 P directions | edge 9 `5→4`, edge 10 `5→6` | `ANSWERS.md/Detail point P`; local-test certificate signs negative, positive | Match |
| B2 absent detail line | C9 below the rectangle | `ANSWERS.md/Detail point P` | Match |
| B2 original P currents | `−51/284`, `3/3976` | `consequence-verification.json/B/local_test/native_currents_j9_j10` | Match |
| B2 changed P currents | `−3621/20182`, `21/20182`; original magnitudes invalid | `consequence-verification.json/B/changed_law` records both currents and `frozen_coefficients_valid=false` | Match |
| B2 changed-law zero | same controls still give both currents zero | `supplement-verification.json/B_changed_law_zero` records the same boundary values and `[0,0]` | Match |

The B1 nine-pair comparison treats the pair `{1,2}` as identical to the certificate’s ordering `(2,1)`, and similarly for `(1,10)`/`(10,1)` and `(9,10)`/`(10,9)`; these rows denote unordered pairs. Numerators divided by 20874 equal the reduced rational weights in the certificate. The five rational-tuple differences and numerator contributions in the first report also agree with the displayed answer formula.

The first report writes C9’s height at `x=1/2` as `69/211`; the answer writes `483/1477`. These are the same rational number. The first P/C10 gap `7/2244`, overview separation `665/374` pixels, and detail separation `3325/187` pixels agree with the answer’s approximately 1.78 and 17.78 pixels. This is an exact-number comparison, not a new perceptual result.

## 4. Remaining issues and limits

No task-reading inconsistency remains in the corrected A1 image, and this comparison found no further incorrect first prediction outside the two preserved literal-height failures. This does not establish fresh-reader performance: the second A1 reading had prior label and failure knowledge, and no second reading of A2 or the B figures was performed.

The remaining limitations concern provenance and validation scope: the initial PNG cannot be bound to an original byte hash; the initial raw HTML exposed portions of SVG markup; and the existing native certificates were read rather than independently regenerated in this stage. The report makes no claim that this comparison reverified every operation or native equilibrium recorded by those certificates.

## 5. Preservation and source hashes

All hashes below are SHA-256. Both first-reading hashes agree with the hashes captured before second-stage native access. The corrected sources also retained their captured hashes.

| File | SHA-256 |
|---|---|
| `designer/A-READER.html` | `5d76030fc8a845115c57f5eb3b34b45d6495f1f462a9439dcacba52b80893d4e` |
| `designer/rendered/A-pair-worksheet.png` | `7c8546743464cb90fd4f6e2b1b978d2e72df309279c838a4952edf041cbd3771` |
| `designer/PREVIEW-SEAL.json` | `ab9fd75438b9e72628f9316369b5e7d396e5e38ff04cc0c3d31ed68d479c25d1` |
| `designer/PREVIEW-PROVENANCE.json` | `e96b50878618a72e828e5094b73762ecc1307b2503cd5073cd815f10202d1b94` |
| `reader-trial/FIRST-READING.md` | `08ddfa615693e2a59e59e8748ba434dc1eac6b9d877cfb0bde0b40bc0d65ed38` |
| `reader-trial/FIRST-READING-ANSWERS.json` | `6fdfe725bbf2d9ef42e1c993e8b2da7c7c6ddce21774ffa6d1c43324fceee3cf` |
| `reader-trial/SECOND-A1-READING.md` | `bacec740b3dcfa1c476e7ba4f3a6261f9df76b5c6630716ab83c26c742ac78d2` |
| `reader-trial/SECOND-A1-READING.json` | `604f6bfe1a760cd509a05ccb8925b997fff9c72698121bed74c50a6e39be704f` |

Existing answer and certificate files read for comparison:

| File | SHA-256 |
|---|---|
| `designer/ANSWERS.md` | `b2983cdf5d37eb38bda085e57c8f1b46510c59ffa0a66dd16e009e81bb5b398e` |
| `designer/independent/native-verification.json` | `09e31592e10ab521d9921caecdad6f8247cdc1929ea42b2000121abffdb8f7da` |
| `designer/independent/consequence-verification.json` | `de378b37945f1baf699fd72d197eae9601229b60c1b6d97bf00e44dd829789b9` |
| `designer/independent/supplement-verification.json` | `0580a1d21ad699ce14f58ddee9289c512452b203fa6a44e46acdc8a687fcc24f` |
| `designer/independent/A-pair-certificate.json` | `03dbbae1665c13012f5759eb3ca12a7779b1acc934e187aa128b5536f462fdec` |
| `designer/independent/A-triple-certificate.json` | `94a97b0709da6ee9a5b52b550df16f89d3b68872fd519dcb3e7fa534f23f5493` |
| `designer/independent/B-boundary-certificate.json` | `a3b971ebccd7072aaaf57d9579134e861f8b55f25d4dd8be2406eae03a1d7186` |

The JSON companion records individual comparisons, the two expected historical mismatches, per-step certificate lookups for the saved A2 traces, source identities, and the zero additional-native-evaluation count.
