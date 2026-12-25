import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

SRC = Path(__file__).resolve().parents[1] / "src"


def cli(cwd, *args, input_text=""):
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(SRC), env.get("PYTHONPATH"))))
    return subprocess.run(
        [sys.executable, "-m", "tatsu_json2yaml.cli", *args],
        input=input_text,
        capture_output=True,
        encoding="utf-8",
        cwd=cwd,
        env=env,
        timeout=15,
        check=False,
    )


def test_file_input_works_from_another_directory(tmp_path):
    source = tmp_path / "input.json"
    source.write_text('{"language": "日本語"}', encoding="utf-8")
    result = cli(tmp_path, "-i", source.name)
    assert (result.returncode, result.stdout, result.stderr) == (0, 'language: "日本語"\n', "")


def test_stdin_to_stdout(tmp_path):
    result = cli(tmp_path, "--input", "-", "--output", "-", input_text="[\n1,\n2\n]")
    assert (result.returncode, result.stdout, result.stderr) == (0, "- 1\n- 2\n", "")


def test_stdin_to_file(tmp_path):
    result = cli(tmp_path, "-i", "-", "-o", "out.yaml", input_text='["🪐", {}]')
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
    assert (tmp_path / "out.yaml").read_bytes() == '- "🪐"\n- {}\n'.encode()


@pytest.mark.parametrize("source", ["", " \n\t", "[1,]", '"\\ud800"'])
def test_failed_conversion_does_not_overwrite_output(tmp_path, source):
    dest = tmp_path / "out.yaml"
    dest.write_text("existing content", encoding="utf-8")
    result = cli(tmp_path, "-i", "-", "-o", dest.name, input_text=source)
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.startswith("tatsu-json2yaml: ")
    assert "Traceback" not in result.stderr
    assert dest.read_text(encoding="utf-8") == "existing content"


def test_missing_input_file(tmp_path):
    result = cli(tmp_path, "-i", "missing.json")
    assert result.returncode == 1
    assert "missing.json" in result.stderr
    assert "Traceback" not in result.stderr


def test_invalid_utf8_input(tmp_path):
    (tmp_path / "invalid.json").write_bytes(b'"\xff"')
    result = cli(tmp_path, "-i", "invalid.json")
    assert result.returncode == 1
    assert "utf-8" in result.stderr
    assert "Traceback" not in result.stderr


def test_output_requires_input(tmp_path):
    result = cli(tmp_path, "-o", "out.yaml")
    assert result.returncode == 2
    assert "--output requires --input" in result.stderr


def test_interactive_mode_continues_after_invalid_input(tmp_path):
    result = cli(tmp_path, input_text="\n[1,]\n{}\n")
    assert result.returncode == 0
    assert "{}\n" in result.stdout
    assert result.stdout.count("json2yaml> ") == 4
    assert "tatsu-json2yaml:" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("source", ["[" * 100 + "]" * 100, '{"a":' * 100 + "1" + "}" * 100])
def test_deeply_nested_input(tmp_path, source):
    result = cli(tmp_path, "-i", "-", input_text=source)
    assert (result.returncode, result.stderr) == (0, "")
    assert yaml.safe_load(result.stdout) == json.loads(source)


def test_excessive_nesting_has_a_clear_error(tmp_path):
    result = cli(tmp_path, "-i", "-", input_text="[" * 5000 + "]" * 5000)
    assert (result.returncode, result.stdout) == (1, "")
    assert result.stderr == "tatsu-json2yaml: JSON nesting is too deep.\n"
