"""Configuration language processor: lexer -> parser -> IR generator.

Usage:
    python main.py                  type or paste code, then RUN: CORRECT or INCORRECT
    python main.py sample.cfg       translate a file
    python main.py sample.cfg --tokens --trace
    echo "set port = 80;" | python main.py -
"""

import argparse
import sys
from dataclasses import dataclass, field

from irgen import format_ir, generate
from lexer import tokenize
from syntax import ParseError, parse


@dataclass
class Result:
    tokens: list
    errors: list = field(default_factory=list)  # error messages as strings
    ir: list = None                              # None unless fully valid
    trace: list = None

    @property
    def ok(self):
        return not self.errors


def process(source, want_trace=False):
    """Run all stages. IR is produced only if lexing and parsing both succeed."""
    tokens, lex_errors = tokenize(source)
    if lex_errors:
        return Result(tokens, [str(e) for e in lex_errors])

    trace = [] if want_trace else None
    try:
        tree = parse(tokens, trace)
    except ParseError as error:
        return Result(tokens, [str(error)], trace=trace)

    return Result(tokens, [], generate(tree), trace)


def show(result, tokens=False, trace=False):
    """Print a Result; returns the exit status."""
    if tokens:
        print("TOKENS")
        for t in result.tokens:
            print(f"  {t.line}:{t.col}\t{t.type}\t{t.text!r}")
    if trace and result.trace is not None:
        print("PARSER TRACE (stack top first | lookahead | action)")
        for stack, look, action in result.trace:
            print(f"  [{' '.join(stack)}] | {look} | {action}")
    if not result.ok:
        print("RESULT: INCORRECT")
        for message in result.errors:
            print("  " + message)
        return 1
    print("RESULT: CORRECT (valid program)")
    print("IR")
    print(format_ir(result.ir))
    return 0


def interactive(tokens=False, trace=False):
    """Type or paste code, then RUN: the processor says CORRECT or INCORRECT."""
    print("Configuration language processor")
    print("Type or paste your code. When you are done, type RUN on a new line and press Enter.")
    print("Type QUIT on an empty prompt to exit.\n")
    while True:
        lines = []
        while True:
            try:
                line = input("code> " if not lines else "    > ")
            except EOFError:
                print()
                if not lines:
                    return 0
                break
            word = line.strip().upper()
            if word == "RUN":
                break
            if word == "QUIT" and not lines:
                return 0
            lines.append(line)
        print()
        show(process("\n".join(lines), want_trace=trace), tokens, trace)
        print()


def main(argv=None):
    cli = argparse.ArgumentParser(description="Configuration language processor")
    cli.add_argument("file", nargs="?", help="source file, or - for standard input "
                                             "(omit to type code interactively)")
    cli.add_argument("--tokens", action="store_true", help="print the token stream")
    cli.add_argument("--trace", action="store_true", help="print the parser's stack trace")
    args = cli.parse_args(argv)

    if args.file is None:
        try:
            return interactive(args.tokens, args.trace)
        except KeyboardInterrupt:
            print()
            return 0

    source = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    return show(process(source, want_trace=args.trace), args.tokens, args.trace)


if __name__ == "__main__":
    sys.exit(main())
