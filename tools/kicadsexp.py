#!/usr/bin/env python3
"""Net/layer report: which copper is on which layer, per net.

    python3 /tmp/net_layers.py <board.kicad_pcb> [net ...]
"""
import math
import sys
from collections import defaultdict

SRC = None


def tokenize(text):
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c in "()":
            out.append(c); i += 1
        elif c == '"':
            j = i + 1; buf = []
            while j < n:
                if text[j] == "\\":
                    buf.append(text[j + 1]); j += 2
                elif text[j] == '"':
                    break
                else:
                    buf.append(text[j]); j += 1
            out.append(("str", "".join(buf))); i = j + 1
        elif c.isspace():
            i += 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            out.append(("atom", text[i:j])); i = j
    return out


def parse(tokens):
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            top = stack.pop(); stack[-1].append(top)
        else:
            stack[-1].append(t[1] if isinstance(t, tuple) else t)
    return stack[0]


def kids(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def one(node, key, default=None):
    k = kids(node, key)
    return k[0] if k else default


def netname(node, key="net"):
    k = one(node, key)
    if not k:
        return None
    return k[1] if len(k) > 1 else None


