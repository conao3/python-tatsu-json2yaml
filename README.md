<p align="center"><img src="docs/assets/banner.png" alt="tatsu-json2yaml: Convert JSON to YAML using a custom parser built with TatSu" width="880"></p>
<p align="center"><strong>Convert JSON to YAML using a custom parser built with TatSu</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-tatsu-json2yaml" alt="License"></a> <a href="https://github.com/conao3/python-tatsu-json2yaml/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-tatsu-json2yaml?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#features">Features</a> | <a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>
<h1>tatsu-json2yaml</h1>

A JSON to YAML converter built with [TatSu](https://github.com/neogeny/TatSu), a Python library for parsing grammars.

## Features

- Interactive REPL for quick conversions
- Convert from a UTF-8 file or standard input, and write to a file or standard output
- Custom JSON parser using TatSu grammar

## Installation

```bash
pip install tatsu-json2yaml
```

### Development Setup

```bash
git clone https://github.com/conao3/python-tatsu-json2yaml.git
cd python-tatsu-json2yaml
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Usage

### Interactive Mode

Run the command without arguments to enter the interactive REPL:

```bash
tatsu-json2yaml
```

```
json2yaml> [1, 2, 3]
- 1
- 2
- 3

json2yaml> {"a": {"b": "c"}, "d": [1, 2, 3]}
a:
  b: "c"
d:
  - 1
  - 2
  - 3
```

### File Mode

Convert a JSON file directly:

```bash
tatsu-json2yaml -i input.json
```

Use `-i -` to read one complete JSON document from standard input, including
multiline documents. Use `-o FILE` to write UTF-8 YAML to a file instead of
standard output (`-o -` explicitly selects standard output).

```bash
tatsu-json2yaml -i input.json -o output.yaml
printf '%s\n' '{"enabled": true, "items": []}' | tatsu-json2yaml -i -
```

Invalid input produces an error on standard error and a nonzero exit status.
A conversion error leaves an existing output file unchanged. Successful
conversion replaces the output file if it already exists. Interactive mode
takes one JSON value per line and exits on EOF.

## Requirements

- Python 3.12 or later

Run the offline test suite after installing the development dependencies:

```bash
python -m pytest
```

## License

See [LICENSE](LICENSE) for details.
