# Compile and inspect a live mathematical view

Give a supported declarative finite algebra, order, mechanical, or probability subject. The synthesizer writes a self-contained HTML interface and a JSON certificate with its initial state, observations, analysis and action replay. The [order example](specs/order.json) retains the generating edges as well as the resulting order. Two edit histories can therefore expose different data even when their closures agree.

Open the generated HTML to try the actions. Check the certificate to verify the modeled transitions and observations. The checker also accepts `--require-exposure` to reject an unexposed incidental cue. Its verdict concerns the modeled interaction and assumes the selected subject and gesture language.

Run from the repository root.

```sh
d=tools/engines/live_views
python3 "$d/synthesize.py" "$d/specs/order.json" --out /tmp/dm-live-order
python3 "$d/checker.py" /tmp/dm-live-order/order.certificate.json
```
