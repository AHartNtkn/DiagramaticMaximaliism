# Native brief: four affine congruences

The subject is affine linear algebra over the field
\(\mathbb F_2=\{0,1\}\), with addition modulo two. Choose variables
\(x_0,x_1,x_2,x_3\in\mathbb F_2\).

The primary instance has these four named predicates:

| ID | Native predicate |
|---|---|
| C0 | \(x_0+x_1=0\) in \(\mathbb F_2\) |
| C1 | \(x_1+x_2=0\) in \(\mathbb F_2\) |
| C2 | \(x_2+x_3=0\) in \(\mathbb F_2\) |
| C3 | \(x_3+x_0=1\) in \(\mathbb F_2\) |

For any selected nonempty set of IDs, the requested native inference is
whether a single assignment to the four variables satisfies every selected
predicate. The principal question selects all four IDs. The domain has
sixteen assignments; it is not an approximate or sampled domain.

The changed instance uses the same variables, domains, predicate IDs, and
question. It changes only the right-hand side of C3 from one to zero:
\(x_3+x_0=0\). All other equations remain the same.

The JSON files express each field equation by adding the two integer bits,
taking the remainder modulo two, and comparing that remainder with the
specified right-hand side. They supply the equations themselves rather than
their evaluated answer tables. No additional native oracle is required:
all requested native queries can be decided by enumerating the sixteen
assignments.
