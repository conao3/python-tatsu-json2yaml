# Independent disproof

Auditor commit `28f2ffb81e0370fa9423a6e75ae7fa1deff6b685`

Two of four audit findings survived. One was disproved and one vetoed.

CPython 3.12.14 with the baseline dependency versions passed all 86 tests in 5.69 s using PYTHONPATH=src. Call counts establish deterministic work reductions only. No suite speedup is claimed. No victim sleeps were found. Preserve the CLI subprocess timeout of 15 seconds and CI timeout of 15 minutes.

## F1 Identity wrapper (vetoed)

`src/tatsu_json2yaml/lib/main.py:14-15,24`

lib/__init__.py exposes main. Both CLI modes reach main.rep through _convert. Replacing main.EVAL in memory with a hook returning READ("2") made rep("1") return "2" and invoked the hook once. Deletion breaks imports and bypassing it changes dispatch. Keep the symbol and call.

## F2 Repeated YAML load (survived)

`tests/test_conversion.py:73-74`

Wrapping yaml.safe_load while executing all 22 mapping key cases recorded 44 calls with identical arguments within every pair. Each case converts once and neither assertion mutates the decoded list. Bind parsed = yaml.safe_load(result) locally and check both equality and key types on parsed and parsed[0]. This removes exactly 22 decodes.

## F3 Repeated JSON reads (survived)

`tests/test_conversion.py:154-159`

Wrapping test_conversion.READ recorded six calls in three identical pairs for the integer, float and escaped string. The test checks node type and value, with no comparison between parses. Bind one node per literal and retain all six assertions plus both rep checks. This removes three parses and checks each value on the same node whose type was verified.

## F4 Integer conversion limit (disproved)

`src/tatsu_json2yaml/lib/parser.py:19-20`

The grammar allows unbounded digits, but JsonSemantics.jsonint constructs a Python int. With the default limit of 4300, rep round-tripped 4300 nines and raised ValueError for 4301. File mode with -i - returned 1 with empty stdout and a prefixed diagnostic. The REPL also catches ValueError. Neither README nor the 30-digit precision case promises unlimited integers. This is a reproduced runtime limit without evidence of a contract violation. Preserve the safeguard and JsonInt.value type.

## Supplementary leads outside the four audit findings

### 10wh.md

Veto the proposed parser replacement. Recomputing the 12 logged pairs gives 1.765780x geometric mean and 1.584397x lower endpoint using the stated t formula. These are Stage 1 timings. Generating JSONParser in memory from grammar.ebnf confirmed a compatibility break. len(main.parser_.model.rules) is 17 today, while the generated instance raises AttributeError on rules and lacks pretty(). The two parsers also produce different FailedParse text for [1,], observable through cli._error. The timing result cannot justify changing the exposed model.

### ci-wins.md

Reject pip caching on this evidence. The three cold/warm ratios are about 1.48x, 1.53x and 1.24x. The median falls below 1.5x even before restore and save costs. The VM used Python 3.12 and CI runs one install on 3.14. No hosted net benefit was established. Both action tags match actions.lock.
