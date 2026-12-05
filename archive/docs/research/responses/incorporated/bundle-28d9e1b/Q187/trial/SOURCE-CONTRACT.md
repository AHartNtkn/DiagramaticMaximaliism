# Independent native-source contract

This contract is supplied to a source author before the native brief is selected. The author does not receive the discovery guide, algorithms, worked examples or intended intermediate concepts.

Choose one finite, precisely specified mathematical system with 8–32 named states, 2–4 total deterministic operations, and 1–3 finite-valued observations. It must have a meaningful native question about the result of finite sequences of the operations from specified initial states, including a reason someone might want to compare two such sequences or states. Provide complete exact tables and the native semantics of states, operations and observations. A finite native model may generate the tables. Opaque state names are allowed. Do not choose the question after seeing the applying designer's result.

Supply public `native.json` with exactly these fields:

- `states`: distinct state-name strings, in a fixed order;
- `actions`: a dictionary from each action name to its list of destination state names in that order;
- `observations`: a dictionary from each reading name to its list of exact finite values in that order.

Supply public `BRIEF.md` explaining the source and intended capability, asking concrete word/state questions, and stating a possible change to one native rule or requested use. Do not give an explanatory grouping, auxiliary variables, useful coordinates, a factorization, a suggested concept, a graphical legend, a drawing, or a supplied answer to the questions. The raw native tables necessarily determine their answers and must remain complete.

Keep `PRIVATE-SELECTION.md` separate. Record why you selected the source, any intended explanation or observations you anticipated, the answers and how you checked them, and whether the source is newly constructed or taken from a cited native source. A deliberate source is permitted; do not call it random or blinded to your own knowledge. You may know an explanation but must not put it into the public brief or messages to the applying designer.

The first selected source will be retained. Do not ask to replace it after its performance is known. The applying designer will receive the frozen discovery guide and your public files only. Separation is a software-agent procedure, not cryptographic isolation or a human experiment.

Physical resources, set before case selection: A4 landscape, 297×210 mm; semantic ports at least 4 mm apart; text at least 10 points; up to four reader pages and two additional dictionary pages. Native calculations are exact. Do not select or alter these allowances to suit the chosen source.
