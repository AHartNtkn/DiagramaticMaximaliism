# Held-out native brief: symmetric matrices with fixed trace and determinant

## Native data

A state is a real symmetric 2-by-2 matrix

M = [[a, b], [b, d]]

with trace a+d = 3 and determinant ad-b^2 = 2, such that z^T M z > 0 for every nonzero vector z in R^2. Equality of states means entrywise matrix equality. Matrices related by a basis change are not identified. The ordered basis of R^2 is fixed.

The initial state is M0 = [[1, 0], [0, 2]].

## Authorization

A continuous path of matrices within this family is an authorized change. Any endpoint reachable from the initial matrix by such a path is admissible. The brief supplies no path-length cost, preferred direction, requirement that a matrix entry vary monotonically, or preference among admissible endpoints. The fixed ordered basis must be retained in the readback.

## Human purpose

Make the off-diagonal entry equal to 2/5 while retaining the native family. The person is entitled to understand the effects on both diagonal entries. If the stated purpose does not determine one matrix, the interaction must make that fact operable without silently choosing an outcome.

## Deliberately absent design information

No controls, gesture family, geometric coordinates, angle parameter, renderer, candidate action repertoire, or preferred path is supplied. The native description above is the input to the second designer.

## Blind change A: one additional native inequality

Retain the same initial matrix and purpose, but restrict all states and paths to a <= d.

## Blind change B: a changed purpose

Use the original unrestricted family and initial matrix. Request b = 3/5.

## Selection record

The native-brief author selected this brief before reading any producer design or solving the main spanning-tree interface. Selection was deliberate: the native equations are nonlinear, the state family is continuous, the requested scalar value need not select a unique endpoint, and the instance remains small enough for an exact physical construction or a reproducible browser implementation. No random sampling was performed. The brief is a model-agent holdout, not a human study. The author inherited the overall Q188 task and the producing agent's earlier discussion, which limits independence; no interface design was prescribed in this brief.

The producer was told the path and checksum only until release. This file must not be treated as supplying any winning gesture family.
