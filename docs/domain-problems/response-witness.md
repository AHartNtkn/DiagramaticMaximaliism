# Does one response distinguish two operations?

Suppose a calibration assigns a scalar output to settings $s=(s_1,s_2)$ and $t=(t_1,t_2)$. Besides a constant and arbitrary linear terms, allow two interactions $u s_1t_1$ and $v s_2t_2$. To measure the first interaction, compare the effect of a unit change in $s_1$ before and after a unit change in $t_1$. The four-sample difference is $u$. The corresponding operation on the second pair reads $v$.

Two questions about the same calibration have different answers. **Are the two operations identical on every permitted response?** The operation-probe procedure finds a legal response with different outputs. In this example it returns $f(s,t)=s_1t_1$, whose coefficients are $(u,v)=(1,0)$. The script below passes the coefficients of the response actually returned to the pinned-reading procedure.

**What does a measurement of this specimen establish?** Challenge its signed contrast $u-v$. With no pins one can continuously change the contrast. Lock its squared magnitude at 1 and the compatible settings lie on two parallel lines, $u-v=1$ and $u-v=-1$. Each line permits motion, but no drag remaining on the lines changes the contrast. A setting on the other line refutes the claim that the positive sign is forced. The exact checker returns both a separation and a specimen with the opposite sign.

Now change the *source law* so both interactions share a coefficient. The two four-sample operations agree on the whole response family. The former distinguishing specimen is outside this family. Starting at a legal specimen with equal coefficients, the contrast is forced to zero without pinning anything.

Run from the repository root with a fresh output directory.

```sh
python3 docs/domain-problems/response_witness.py /tmp/response-witness
```

The two comparison records identify equality or a native separating response. Open `free-response.html`, `fixed-magnitude.html` and `shared-response.html` to inspect the three specimen judgments. The author chose the response family, measurement operations, shared-coefficient law and meaning of the pin. The procedures derive the separating response and certify which motions or alternatives remain. Constant and linear terms cancel in both four-sample differences, so taking only the two mixed coefficients into the pinned model preserves the challenged reading and all permitted changes to it. [Replay the calculation](response_witness.py) · [Operation probes](../../tools/engines/operation_probes/README.md) · [Pinned readings](../../tools/engines/pinned_readings/README.md)
