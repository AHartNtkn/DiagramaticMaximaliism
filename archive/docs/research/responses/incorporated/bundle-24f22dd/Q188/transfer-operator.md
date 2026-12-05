# Matrix figure: operator instructions

Use `transfer.html`. The initial diagram is also supplied as
`transfer-initial.svg`. Read these instructions before the derivation report
if you want to try the task without the producer's solution.

## Your native task

Start with

\[
M=\begin{pmatrix}1&0\\0&2\end{pmatrix}.
\]

Change the off-diagonal entry to **2/5**. Keep the ordered basis fixed. The
matrix must stay symmetric and positive definite, with trace 3 and determinant
2. If more than one matrix meets that request, choose one and explain the
difference between the available choices.

## Read and operate the diagram

The point's horizontal reading is \(u=a-d\). Its vertical reading is
\(v=2b\). The legal track is \(u^2+v^2=1\). The gold horizontal line marks
the requested value of \(2b\).

Before moving, predict which diagonal entry will be larger for your chosen
side of the track, and what happens to the other diagonal when one increases.
Then press near the track, drag the point to a position that meets your
intention, inspect the exact previewed matrix, and release to commit. A click
also selects a position. The request line does not select a branch for you.

The point snaps to a declared finite set of exact rational positions. Check
the status rather than treating a near miss as exact success. The figure
distinguishes an impossible request from one that is mathematically possible
but unavailable at its finite resolution.

With the diagram focused, the left and right arrow keys preview neighboring
positions. Enter commits the preview; Escape cancels it. Undo returns to the
previous committed matrix. Changing the target text alone does not edit the
matrix. Export writes the exact committed matrix and a continuous-path
certificate.

## Recover and check the result

The inverse reading is

\[
a=(3+u)/2,\qquad b=v/2,\qquad d=(3-u)/2.
\]

Read the exact entries in the printed matrix. Check symmetry, \(a+d=3\),
\(ad-b^2=2\), \(a>0\), and your intended value of \(b\). Since the determinant
is positive, the last positivity check proves positive definiteness by
completing the square. You can independently check an exported JSON file:

```sh
python transfer-verify.py Q188-matrix-state.json
```

## Repeat and change the brief

Choose another permitted start using the same track. Predict an effect of
your next movement and make another native change. The same decoding and
checks apply.

Select **Add a ≤ d**. This restarts at the specified initial matrix and changes
the permitted track. Try the original purpose again. Explain why a previously
available choice has disappeared. A request to the forbidden side must leave
the committed matrix unchanged.

Return to the original family and request **b = 3/5**. Determine why the figure
refuses that request without changing the matrix.

## What the physical motion means

Pointer motion previews; release commits. Every committed endpoint has a
proved continuous authorized path from the previous endpoint. The declared
path interpolates the track's rational parameter on a single semicircle, or
joins two such paths at the top point. It does not promise a shortest path or
monotone change of the off-diagonal entry. A straight chord on the screen is
not interpreted as a native matrix path.
