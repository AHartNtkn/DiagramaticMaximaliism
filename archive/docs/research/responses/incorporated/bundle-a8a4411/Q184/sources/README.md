# Public source access

Read `schema.json` for the native identifiers, operation signatures, and declared laws of sources A and B. The exact definitions are the committed native operation tables. The custodian holds these tables and their generation script privately. Before predictions are fixed, investigators access table entries through `query.py` and must not inspect the private files or their construction. These are procedural access restrictions, not operating-system isolation.

Each JSON request asks for one literal operation-table cell:

```json
{"operation":"compose","args":["a00","a01"]}
```

The complete interface is:

```sh
python /workspace/scratch/9c08d122ac26/q184v3/sources/query.py investigator_name A '{"operation":"compose","args":["a00","a01"]}' --out /workspace/scratch/9c08d122ac26/q184v3/sources/first_records.jsonl
```

The third argument accepts one JSON request, a JSON array of requests, or `@` followed by the path of a JSON file. The request keys must be exactly `operation` and `args`. Use the native identifiers and operation names in the schema. The output file is JSON Lines, one literal record for each submitted request. Every record has either a literal `value` or an `error`. There are no aggregate, derived-feature, search, inference, or solver endpoints.

Use a stable role identifier for each investigation. The budget is **128 requested cells per (role, source)**. Each submitted request counts, including invalid requests. Distinct roles have independent budgets; creating aliases to extend one investigation's budget is not permitted. A request beyond the limit receives `cell_budget_exhausted`. Its attempt is still recorded. Batch requests consume one unit per member. No result is disclosed by schema inspection, reading this interface, or an empty batch.

Every request appends a timestamped record to `custodian/ledgers/<role>--<source>.jsonl`, with its ordinal, literal request, literal response, and evaluation time. Do not inspect another role's ledger while access is restricted. The program verifies the private table against its published SHA-256 commitment before serving requests.

With `--out`, stdout reports only the output path, role, source, and number of records written. **For an initial query-and-render program, supply `--out` or capture stdout internally; do not print or inspect the returned native values before the first figure is viewed.** The rendering program may read the literal records directly to render its precommitted figure. Omitting `--out` prints the literal JSONL records to stdout and is appropriate only when the governing procedure permits their direct inspection.

`commitments.json` publishes hashes for the exact native tables, public schema, query program, and private generation script. It also records the source cardinalities, total native table cells, and aggregate generation cost. Detailed native construction and cost counters remain private until the release condition is satisfied.

The source generator uses Python's standard library and accepts `--output-root` for reproduction in a fresh directory. The first selected sources are retained. No requested target property or question is part of the public schema or this interface.
