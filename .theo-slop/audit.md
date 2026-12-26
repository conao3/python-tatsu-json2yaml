# Stage 1 audit

All tracked source, grammar and test files are reviewed in full. The inventory is in audit.json. Findings require independent verification before edits. No test is proposed for deletion.

All 86 cases pass in each of ten fresh pytest processes. Median wall time is 14.307 s, range 12.253 to 16.394 s, with no observed flakes. Some runs overlap the CLI and install benchmarks. See baseline.json for individual measurements and api-surface.before.txt for public definitions.

## F1 Identity wrapper

`src/tatsu_json2yaml/lib/main.py:14-15,24`

EVAL returns its argument unchanged. rep invokes it between READ and PRINT. Check callers and compatibility before changing this public hook.

## F2 Repeated YAML load

`tests/test_conversion.py:73-74`

Each of 22 mapping key cases decodes identical YAML twice. Reuse the parsed object for the equality and key type checks. Preserve both checks.

## F3 Repeated JSON reads

`tests/test_conversion.py:154-159`

Each of three literals goes through READ twice for separate type and value checks. Bind each result once so both assertions examine the same node.

## F4 Integer conversion limit

`src/tatsu_json2yaml/lib/parser.py:19-20`

The grammar accepts a 4301-digit integer. On this VM rep("9" * 4301) raises ValueError at int(ast) with the default 4300-digit limit. Treat this as an input limitation pending a supported range decision. Keep the interpreter safeguard enabled.

## Negative checks

No unconditional passes, redundant explanatory comments, dead legacy paths or fixed sleeps found. The CLI helper's 15-second timeout bounds subprocess execution. The layout test checks actual output against a fixture before validating the fixture's meaning. The seeded round trips use a deterministic generator.
