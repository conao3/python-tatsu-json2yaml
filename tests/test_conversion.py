import json
import random
from decimal import Decimal

import pytest
import yaml
from tatsu.exceptions import FailedParse

from tatsu_json2yaml.lib.main import READ, rep
from tatsu_json2yaml.lib.types import JsonFloat, JsonInt, JsonString


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("[1, 2, 3]", "- 1\n- 2\n- 3"),
        ("{\n \t\r}", "{}"),
        ("[\n \t\r]", "[]"),
        ('{"empty_object": {}, "empty_array": []}', "empty_object: {}\nempty_array: []"),
        ('{"a": {"b": "c"}, "d": [1, 2]}', 'a:\n  b: "c"\nd:\n  - 1\n  - 2'),
        ("true", "true"),
        ("false", "false"),
        ("null", "null"),
        ('""', '""'),
        (" -12\t\n", "-12"),
    ],
)
def test_yaml_layout(source, expected):
    assert rep(source) == expected
    assert yaml.safe_load(expected) == json.loads(source)


def test_nested_collections_preserve_values_and_order():
    source = '{"z":[[],{},[1,[2,3]],{"b":[4],"a":5}],"a":{"child":{"x":[]}}}'
    result = rep(source)
    parsed = yaml.safe_load(result)
    assert parsed == json.loads(source)
    assert list(parsed) == ["z", "a"]
    assert list(parsed["z"][3]) == ["b", "a"]


@pytest.mark.parametrize(
    "key",
    [
        "",
        "-",
        "---",
        "null",
        "FALSE",
        "y",
        "N",
        "on",
        "Yes",
        "01",
        "2026-12-01",
        "&anchor",
        "*alias",
        "a: b",
        "a # b",
        "[brackets]",
        "new\nline",
        '"quoted"',
        " 日本語 ",
        "x" * 1024,
        "x" * 1025,
        " " * 1023,
    ],
)
def test_mapping_keys_remain_strings(key):
    value = [{"ok": 1}, []]
    source = json.dumps([{key: value}])
    result = rep(source)
    assert yaml.safe_load(result) == [{key: value}]
    assert all(isinstance(k, str) for k in yaml.safe_load(result)[0])


def test_escaped_keys_are_decoded_before_duplicate_resolution():
    assert rep(r'{"first": 0, "\u0066irst": 1}') == "first: 1"


@pytest.mark.parametrize("source", [r'"a\b\f\n\r\t\u0000\/\"\\z"', r'"\ud83e\ude90"'])
def test_string_escapes(source):
    assert yaml.safe_load(rep(source)) == json.loads(source)


def test_yaml_special_unicode_remains_part_of_string():
    value = "\u007f\u0085\u009f\u2028\u2029\ufffe\uffff\ufeff🪐"
    result = rep(json.dumps({value: value}))
    assert yaml.safe_load(result) == {value: value}


@pytest.mark.parametrize("source", [r'"\ud800"', r'{"\udfff": 1}'])
def test_unpaired_surrogates_have_a_clear_error(source):
    with pytest.raises(ValueError, match="unpaired surrogate"):
        rep(source)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("1e2", "1.0e+2"),
        ("2E-7", "2.0e-7"),
        ("-1.25e+3000", "-1.25e+3000"),
        ("-0.0", "-0.0"),
        ("0.001002003004005006007", "0.001002003004005006007"),
        ("123456789012345678901234567890", "123456789012345678901234567890"),
    ],
)
def test_numeric_text_preserves_precision(source, expected):
    result = rep(source)
    assert result == expected
    assert Decimal(result) == Decimal(source)
    assert not isinstance(yaml.safe_load(result), str)


@pytest.mark.parametrize(
    "source",
    [
        " ",
        "+1",
        "01",
        "[-01]",
        ".5",
        "1.",
        "1e",
        "--1",
        "NaN",
        "Infinity",
        "[1,]",
        '{"x": 1,}',
        '{"x" 1}',
        "{x: 1}",
        "[1 2]",
        "{} []",
        "trueish",
        "true\v",
        "\ufeffnull",
        r'"\q"',
        r'"\u12g4"',
        '"unterminated',
        '"""',
        '"a\nb"',
        '"a\tb"',
    ],
)
def test_invalid_json_is_rejected(source):
    with pytest.raises(FailedParse):
        rep(source)


def test_original_api_and_typed_values():
    assert rep(None) is None
    assert rep("") is None
    assert isinstance(READ("1"), JsonInt)
    assert READ("1").value == 1
    assert isinstance(READ("1.5"), JsonFloat)
    assert READ("1.5").value == 1.5
    assert isinstance(READ(r'"\u0061"'), JsonString)
    assert READ(r'"\u0061"').value == "a"


def test_seeded_round_trips():
    rng = random.Random(0)
    strings = ["🪐", "a: b", "false", "", "\r\n", 'say "hi"', "\\", "\u2028"]

    def value(depth):
        choice = rng.randrange(7 if depth else 5)
        if choice < 5:
            return (
                None,
                rng.choice((True, False)),
                rng.randint(-100, 100),
                rng.choice(strings),
                rng.uniform(-5, 5),
            )[choice]
        if choice == 5:
            return [value(depth - 1) for _ in range(rng.randrange(4))]
        return {rng.choice(strings): value(depth - 1) for _ in range(rng.randrange(4))}

    for _ in range(75):
        original = value(3)
        source = json.dumps(original, ensure_ascii=rng.choice((True, False)))
        assert yaml.safe_load(rep(source)) == original
