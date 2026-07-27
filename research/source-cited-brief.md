# Decision brief: CSV or JSON for a bounded data export?

**Scope.** A small team needs a human-reviewable export format for flat records.
The decision excludes streaming protocols, binary formats, and nested analytics
data. Sources were retrieved on 2026-07-28.

## Recommendation

Use CSV when the record shape is flat, column order matters to reviewers, and
spreadsheet compatibility is the main requirement. Use JSON when values are
nested or typed structure must survive round trips. If both audiences matter,
define one canonical schema and produce both formats from the same normalized
records rather than maintaining two independent transforms.

## Claim-to-source matrix

| Claim | Evidence | Confidence |
| --- | --- | --- |
| JSON defines objects, arrays, numbers, strings, booleans, and null. | [RFC 8259, §1 and §3](https://www.rfc-editor.org/rfc/rfc8259) | High |
| The common CSV format is line-oriented, with a header field count matching data records. | [RFC 4180, §2](https://www.rfc-editor.org/rfc/rfc4180) | High |
| Python's `csv` module supports dialect-specific reading and writing rather than assuming every producer uses identical formatting. | [Python `csv` documentation](https://docs.python.org/3/library/csv.html) | High |
| JSON object member ordering should not be used as the only interoperability contract. | [RFC 8259, §4](https://www.rfc-editor.org/rfc/rfc8259) | High |

## Trade-offs

| Dimension | CSV | JSON |
| --- | --- | --- |
| Flat table review | Strong | Adequate |
| Nested values | Awkward; requires encoding rules | Native arrays and objects |
| Missing value semantics | Must be declared explicitly | Can distinguish absent keys from `null` |
| Human editing | Familiar in spreadsheets | Familiar to developers |
| Contract clarity | Requires dialect, header, and null rules | Requires a schema for field constraints |

## Acceptance checks

1. Publish the exact header or JSON Schema.
2. State encoding, timestamp format, null policy, and duplicate-key policy.
3. Validate record counts before and after transformation.
4. Round-trip one fixture containing commas, quotes, Unicode, blank fields, and
   nested content where applicable.
5. Keep a transform log so reviewers can distinguish cleanup from invention.

## Limits

This brief compares interchange behavior, not storage performance. File size,
compression ratio, and parser throughput depend on the real dataset and should
be benchmarked with representative fixtures.
