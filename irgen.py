"""Stage 3: intermediate representation generation.

Input is a parse tree that has already passed syntax analysis. The IR is a flat
list of instructions:

    SET name, 8080      assign an integer
    SET name, :symbol   assign an identifier value (printed with a ':' prefix)
    ENTER name          open a block
    EXIT                close the innermost block

The translation is an ordinary deterministic, always-terminating algorithm
(a computable function from parse tree to instruction list); it is iterative,
so deeply nested blocks do not hit Python's recursion limit.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instr:
    op: str
    args: tuple = ()
    depth: int = 0

    @property
    def text(self):
        return f"{self.op} {', '.join(self.args)}" if self.args else self.op


_EXIT = object()


def generate(root):
    """Translate a validated parse tree (root symbol 'Program') into IR."""
    ir = []
    work = [(root.children[0], 0)]  # (node, nesting depth); starts at CommandSeq

    while work:
        item, depth = work.pop()

        if item is _EXIT:
            ir.append(Instr("EXIT", (), depth))
            continue

        node = item
        if node.symbol == "CommandSeq":
            if node.children:
                command, rest = node.children
                work.append((rest, depth))
                work.append((command, depth))
        elif node.symbol == "Command":
            work.append((node.children[0], depth))
        elif node.symbol == "SimpleCommand":
            _, name, _, value, _ = node.children
            token = value.children[0].token
            operand = token.text if token.type == "INT" else ":" + token.text
            ir.append(Instr("SET", (name.token.text, operand), depth))
        elif node.symbol == "Block":
            _, name, _, body, _ = node.children
            ir.append(Instr("ENTER", (name.token.text,), depth))
            work.append((_EXIT, depth))   # runs after the body
            work.append((body, depth + 1))

    return ir


def format_ir(ir):
    return "\n".join("  " * i.depth + i.text for i in ir)