# Public native access

## Public information and partial access

`schema.json` lists sources A and B, their exact native element IDs, operation names and arities, and declared laws. Coordinate interpretations, familiar source constructions, and complete native tables are initially private. The complete native tables are fixed before any investigative encounter; `COMMITMENTS.json` commits their bytes, the source-construction records, and the program. `COMMITMENTS.sha256` commits the manifest. This is procedural isolation, not a security boundary.

The array order in the private table is the public element-list order. A binary table uses the first argument as row and the second argument as column. A unary table, if declared, would use its single argument as index. Only exact literal argument lists are accepted.

## Command

From the package directory:

```sh
python sources/query.py ROLE SOURCE @requests.json --out records.jsonl
```

`SOURCE` is `A` or `B`; `ROLE` is the exact assigned role name. `requests.json` must be a UTF-8 JSON list. Each list item must have exactly `operation` and `args` keys. For example, this is a request, not a disclosed value:

```json
[{"operation":"sum","args":["a0","a1"]}]
```

The new output file is JSONL. A successful record has precisely this shape: `{"source":SOURCE,"operation":NAME,"args":[NATIVE_IDS],"value":NATIVE_ID}`. An unsuccessful record has source, operation, args, and an error record with code and message. No source value is disclosed for an error. Repeats return separate records and consume separate requests.

With `--out`, stdout prints only acquisition metadata: role, source, request and output hashes, counts, allowance remaining, the output path, and ledger accounting. No native result value is printed. This allows the output file to feed an instrument before a reader has inspected values. Without `--out`, stdout prints the JSONL result records and stderr prints the metadata. Existing output files are never overwritten. If output creation fails after submission, the attempted cells remain charged, and no values are printed by file-output mode.

## Accounting

Each named role has **256 total charged submissions across A and B combined**. A batch with n list items consumes n slots, including repeated cells and invalid items. An unreadable request file, malformed JSON, non-list JSON, or malformed invocation with a role consumes one slot because no unambiguous list of intended cells is available. An empty list consumes zero slots. Help is non-cell documentation and consumes zero slots.

The first 256 submissions are admitted to validation and charged. Attempts after the limit are still written to the ledger and receive `budget_exhausted`; they disclose no value and do not create further quota slots. Thus the metadata distinguishes total attempts, admitted charged requests, successful records, and allowance remaining. Errors encountered before successful ledger access return no native data and an explicit accounting-unavailable error; such a failed storage transaction must be resolved before retrying.

Initial acquisition that supplies a reader's instrument is charged to **that reader's assigned role**. Comparison roles receive the same public schema, laws, names, initial request list, and initial values, with separate allowances of 256. Replay the same initial request list under each role so the ledgers record equal initial costs. Copying acquired values to a role does not make its initial information free. A role name is assigned by the experiment; inventing additional names to exceed a reader's allowance violates the procedure.

The program serializes access to each role's ledger using a portable exclusive-create lock. A terminated process can leave a lock; resolve that process and lock before retrying. The program never edits prior ledger entries. Each entry records the exact submitted item, source, role, attempt index, charge status, response hash, source-table hash, and previous-entry hash. The native result is omitted from the ledger itself. The ledgers and invocation summaries remain under `custodian/` until released.

Do not make extra cell requests during an audit unless separately requested and charged. Use the original request lists, acquired records, returned metadata, committed files, and existing ledgers for the audit.

## Scope and exit status

The interface has no row request, full-table request, derived-property endpoint, solver, or drawing operation. A list is only transport for individually specified literal cells. The private constructor is not an investigative interface. The script uses only the Python 3 standard library and determines package paths relative to its own location. No environment variable or network service is required.

Exit status 0 means every requested item succeeded, 2 means one or more submitted items failed validation or exceeded the allowance, and 3 means an accounting or output-storage failure. File-output mode still prints metadata for item errors. `python sources/query.py --help` prints the non-cell command documentation.
