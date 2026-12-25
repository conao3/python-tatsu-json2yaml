import argparse
import sys
from pathlib import Path

from tatsu.exceptions import FailedParse

from . import lib

# The parser uses dozens of Python frames for each level of JSON nesting.
_RECURSION_LIMIT = 10_000


def _convert(source: str) -> str:
    output = lib.main.rep(source) if source.strip(" \t\r\n") else None
    if output is None:
        raise ValueError("Expected one JSON document, but the input was empty.")
    return output


def _error(exc: Exception) -> None:
    detail = "JSON nesting is too deep." if isinstance(exc, RecursionError) else str(exc)
    print(f"tatsu-json2yaml: {detail}", file=sys.stderr)


def repl() -> None:
    while True:
        try:
            line = input("json2yaml> ")
        except EOFError:
            break

        if not line.strip(" \t\r\n"):
            continue

        try:
            print(_convert(line))
        except (FailedParse, ValueError, RecursionError) as exc:
            _error(exc)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert JSON to YAML")
    parser.add_argument("-i", "--input", help="Input JSON file (use - for stdin)")
    parser.add_argument("-o", "--output", help="Output YAML file (default: stdout; requires -i)")
    args = parser.parse_args(argv)
    if args.output is not None and args.input is None:
        parser.error("--output requires --input")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    sys.setrecursionlimit(max(sys.getrecursionlimit(), _RECURSION_LIMIT))
    try:
        if args.input is None:
            repl()
        else:
            source = (
                sys.stdin.read()
                if args.input == "-"
                else Path(args.input).read_text(encoding="utf-8")
            )
            output = _convert(source)
            if args.output is None or args.output == "-":
                print(output)
            else:
                Path(args.output).write_text(f"{output}\n", encoding="utf-8", newline="\n")
    except (FailedParse, ValueError, OSError, RecursionError) as exc:
        _error(exc)
        return 1
    except KeyboardInterrupt:
        print(file=sys.stderr)
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
