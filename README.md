# AT-Compiler

AT-Compiler is a compact configuration-language processor written in Python. It reads a small source language, validates it in two stages (lexing and parsing), and emits a simple intermediate representation (IR) that represents assignments and nested blocks.

The project is intentionally small and educational: each stage is isolated into a separate module, and the parser is implemented as an explicit LL(1) predictive parser.

## Overview

The processor performs the following pipeline:

1. Lexing: break the input into tokens such as keywords, identifiers, integers, braces, assignment operators, and semicolons.

2. Parsing: validate token order against a small grammar and build a parse tree.

3. IR generation: translate valid programs into a flat list of instructions.

4. Output: print either the generated IR or a descriptive syntax/lexical error with line and column information.

## Supported language

The language is intentionally minimal.

Grammar:

```text
Program      -> CommandSeq
CommandSeq   -> Command CommandSeq | epsilon
Command      -> SimpleCommand | Block
SimpleCommand -> 'set' ID '=' Value ';'
Value        -> INT | ID
Block        -> 'block' ID '{' CommandSeq '}'
```

### Examples

Valid program:

```text
set port = 80;
block server {
    set timeout = 30;
}
```

IR output:

```text
SET port, 80
ENTER server
  SET timeout, 30
EXIT
```

Notes:

- `set` declares a variable assignment.
- Integer literals are kept as written, including leading zeroes (`007` stays `007`).
- Identifiers used as values are emitted as symbols with a `:` prefix in the IR, for example `:server1`.
- `block` introduces nested scopes and generates matching `ENTER` and `EXIT` operations.

## Project structure

- `main.py` — command-line entry point and interactive workflow.
- `lexer.py` — lexical analyzer (tokenizer).
- `syntax.py` — parser and parse-error handling.
- `irgen.py` — IR generation and formatting.
- `test.py` — automated unit tests covering lexing, parsing, IR generation and invalid programs.
- `sample.cfg` — example configuration snippets used for demonstration; it is intentionally tutorial-style and may include the interactive `RUN` marker rather than a single valid program.

## CLI usage

Run the processor interactively:

```bash
python main.py
```

Process a valid source file:

```bash
python main.py my_config.cfg
```

The repository's `sample.cfg` is a demonstration file containing tutorial snippets and may include the interactive `RUN` marker; it is not guaranteed to be a single valid input file for direct CLI execution.

Show tokens:

```bash
python main.py sample.cfg --tokens
```

Show parser trace:

```bash
python main.py sample.cfg --trace
```

Read from standard input:

```bash
echo "set port = 80;" | python main.py -
```

## Behavior and error reporting

The compiler reports errors with location information in the form:

```text
Syntax error at line 1, col 14: expected ';', found end of input
```

or

```text
Lexical error at line 1, col 10: unexpected character '.'
```

This makes debugging configuration issues straightforward, especially in nested blocks or when malformed tokens appear.

## Architecture notes

### Lexer

`lexer.py` uses a regular-expression-based finite automaton to scan the source text. It:

- recognizes keywords like `set` and `block`
- distinguishes identifiers and integers
- ignores whitespace
- records line and column positions for every token
- collects multiple lexical errors in a single pass

### Parser

`syntax.py` implements a predictive parser using a parse table. The parser:

- works from a stack of grammar symbols
- matches terminals in order
- expands non-terminals using the current lookahead token
- throws `ParseError` when the token stream does not match the expected grammar

The implementation is stack-based and iterative, which helps it handle deeply nested block structures without recursion limits.

### IR generator

`irgen.py` converts the parse tree into a flat instruction list:

- `SET name, value` for assignments
- `ENTER name` for entering a block
- `EXIT` for leaving a block

The generated IR is designed to be easy to inspect and easy to feed into later compiler stages or tooling.

## Testing

The project includes a focused unit test suite covering both valid and invalid inputs.

Run tests with:

```bash
python -m unittest -q
```

Current status: all tests pass.

## Example session

The tool supports an interactive loop where the user types source code line by line and finishes with `RUN`:

```text
Configuration language processor
Type or paste your code. When you are done, type RUN on a new line and press Enter.
Type QUIT on an empty prompt to exit.

code> set port = 80;
    > block server {
    >     set timeout = 30;
    > }
    > RUN

RESULT: CORRECT (valid program)
IR
SET port, 80
ENTER server
  SET timeout, 30
EXIT
```

## Summary

AT-Compiler is a compact, readable example of a small compiler front end. It demonstrates the classic stages of a language processor: tokenization, parsing, and IR generation, while keeping the implementation simple enough to understand and extend.
