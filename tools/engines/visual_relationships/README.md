# Discover which observations carry a reading

Three binary relay settings control an indicator strip and a chart of dots. An independent phase can change all the heights without changing any relay. The task is to read whether an odd number of relays are active. Which patches or heights should someone inspect, and could a different pattern of settings give the same observations?

The design brief supplies raw depictions, named source and nuisance parameters, the wanted parity and a two-symbol measurement device. No site addresses, alignment to native facts, parity formula on the marks or suggested sites are supplied. The analyzer locates the visible rectangular patches or disk centers, calibrates how their symbols change over the lawful settings, and finds a smallest set whose joint parity recovers the task. A difference between two native assignments can witness ambiguity. [Example source and raw drawings](examples/three-relays.json)

Run from the repository root with a fresh output directory.

```sh
python3 tools/dm.py run visual_relationships examples/three-relays.json --out /tmp/relay-reading
python3 tools/dm.py check visual_relationships examples/three-relays.json /tmp/relay-reading
```

Open `/tmp/relay-reading/diagram.html`. Its diagrams redraw the acquired samples with the selected addresses highlighted. All three strip colors are needed. On the chart the disks at horizontal coordinates 8 and 59 suffice. The two heights encode south plus phase and north plus east plus phase, respectively, with binary addition. Their common phase cancels. For the selected native setting both disks are high and the three-relay parity is zero. Change `query` to `["north"]` and run into another directory. The strip now needs one reading and the chart needs two. Dropping the final disk in every chart sample leaves different answers to the original task compatible with identical remaining heights.

## Give another rendering family

Use the fields of the example.

- `source` and `nuisance` are lists of distinct named binary parameters. Every combination is legal. `query` lists the source bits whose parity the reader wants. `active` names the parameters set to one in the specimen displayed in the report.
- `designs` maps each design name to a medium, two calibration levels and a list of raw drawings as strings. The list contains one drawing per assignment in integer-mask order. Bit zero names the first source variable; nuisance variables follow the source variables. A fresh value of `active` changes the specimen and retains the learned inspection rule.
- For `"patches"`, use ASCII P3 PPMs with maximum 255, a white background and separated solid rectangular foreground components in either supplied RGB color. Addresses are inclusive pixel bounds. For `"disks"`, use plain SVG canvases with integer width and height and plain circles with integer `cx`, `cy` and `r`. Their horizontal slots must be disjoint. Each inspected height must be one of the two calibrated integers. The device only reads that binary value at a registered address.
- The extracted address set must be stable and the response affine in the parameters over the two-element field. The finite-atlas route checks both conditions on **every** supplied assignment. Moving locations or a nonlinear response gives an out-of-scope error. A change of fixed drawing convention can be investigated by supplying a separate design. The original larger-family algorithm can use just the zero and unit assignments when the affine law has already been proved from the renderer. [Construction, bounds and scope](../../../archive/docs/research/addressed/Q151.md)

## What an optimum means

Writing the observed bits as $y=c+Mu$, a requested parity $g^Tu$ can be read exactly when $g$ is a sum of rows of $M$. Those rows identify a set of physical probes. If no such sum exists, some displacement $h$ has $Mh=0$ and $g^Th=1$. The tool gives two assignment masks differing by that change. The checker tests all source answers or both sides of the ambiguity. It also checks whether an opposite-answer case can match the zero input on every cheaper candidate support. This proves the minimum even for a reader that chooses the next probe after seeing previous bits.

The minimum counts unit-cost scalar probes after registration. Building and checking the finite atlas reads all raw files and can cost exponentially in the number of source parameters or candidate sites. The displayed specimen is acquired in full to illustrate the inferred protocol. The result prices the specified reading and can support a task-specific design comparison. Claims about people's attention require reader evidence.
