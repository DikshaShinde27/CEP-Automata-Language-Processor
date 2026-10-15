"""Stage 1: lexical analysis (RE/FA).

Every token class below is a regular language, so it is described by a regular
expression and recognised by a finite automaton (Python's `re` compiles the
patterns to an automaton-style matcher). The lexer only recognises individual
tokens; it never judges whether they occur in a valid order.
"""

import re
from dataclasses import dataclass

# Keywords are matched by the ID pattern first, then looked up in this table.
KEYWORDS = {"set": "SET", "block": "BLOCK"}

# Order matters only between overlapping patterns; ID and INT start with
# disjoint character classes, so there is no ambiguity.
TOKEN_SPEC = [
    ("WS", r"[ \t\r\n]+"),
    ("INT", r"[0-9]+"),
    ("ID", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("ASSIGN", r"="),
    ("SEMI", r";"),
]

_MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))


@dataclass(frozen=True)
class Token:
    type: str
    text: str
    line: int
    col: int


@dataclass(frozen=True)
class LexicalError:
    message: str
    line: int
    col: int

    def __str__(self):
        return f"Lexical error at line {self.line}, col {self.col}: {self.message}"


def tokenize(source):
    """Scan `source` left to right.

    Returns (tokens, errors). The token list always ends with an EOF token.
    Characters that belong to no token are reported and skipped, so all
    lexical errors are collected in one pass.
    """
    tokens = []
    errors = []
    pos = 0
    line = 1
    line_start = 0  # index of the first character of the current line

    while pos < len(source):
        col = pos - line_start + 1
        match = _MASTER.match(source, pos)
        if match is None:
            errors.append(LexicalError(f"unexpected character {source[pos]!r}", line, col))
            pos += 1
            continue

        kind = match.lastgroup
        text = match.group()
        if kind == "WS":
            newlines = text.count("\n")
            if newlines:
                line += newlines
                line_start = pos + text.rindex("\n") + 1
        else:
            if kind == "ID":
                kind = KEYWORDS.get(text, "ID")
            tokens.append(Token(kind, text, line, col))
        pos = match.end()

    tokens.append(Token("EOF", "", line, pos - line_start + 1))
    return tokens, errors
