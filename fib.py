#!/usr/bin/env python3
"""Alfred Script Filter for Fibonacci calculations.

Modes:
  fib <n>        Nth Fibonacci number (0-indexed, max 1000)
  fib seq <n>    First N Fibonacci numbers
  fib check <n>  Test if N is a Fibonacci number
  fib near <n>   Nearest Fibonacci number to N
  fib ratio      Golden ratio and convergence
"""

import json
import math
import sys

MAX_N = 1000
MAX_INDIVIDUAL_ITEMS = 20


# ---------------------------------------------------------------------------
# Core algorithms (iterative)
# ---------------------------------------------------------------------------

def fibonacci(n):
    """Return the nth Fibonacci number. F(0)=0, F(1)=1, ..."""
    if n <= 0:
        return 0
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fibonacci_sequence(n):
    """Return the first *n* Fibonacci numbers as a list."""
    if n <= 0:
        return []
    seq = [0]
    if n == 1:
        return seq
    seq.append(1)
    for _ in range(2, n):
        seq.append(seq[-1] + seq[-2])
    return seq


def is_fibonacci(num):
    """Return (True, index) if *num* is F(index), else (False, None)."""
    if num < 0:
        return False, None
    if num == 0:
        return True, 0
    a, b, idx = 0, 1, 1
    while b < num:
        a, b = b, a + b
        idx += 1
    return (True, idx) if b == num else (False, None)


def nearest_fibonacci(num):
    """Return (fib_value, index) of the Fibonacci number closest to *num*."""
    if num <= 0:
        return 0, 0
    a, b, idx = 0, 1, 1
    while b < num:
        a, b = b, a + b
        idx += 1
    if b == num:
        return b, idx
    if abs(num - a) <= abs(b - num):
        return a, idx - 1
    return b, idx


def surrounding_fibs(num):
    """Return (lower_val, lower_idx, upper_val, upper_idx) around *num*."""
    a, b, idx = 0, 1, 1
    while b < num:
        a, b = b, a + b
        idx += 1
    return a, idx - 1, b, idx


# Upper bound for check/near modes — F(1000) has 209 digits
MAX_VALUE = fibonacci(MAX_N)


# ---------------------------------------------------------------------------
# Alfred JSON helpers
# ---------------------------------------------------------------------------

def item(title, subtitle, arg=None, copy=None, largetype=None,
         autocomplete=None, valid=True):
    """Build a single Alfred result item dict."""
    entry = {"title": str(title), "subtitle": subtitle, "valid": valid}
    if arg is not None:
        entry["arg"] = str(arg)
    if copy or largetype:
        entry["text"] = {}
        if copy:
            entry["text"]["copy"] = str(copy)
        if largetype:
            entry["text"]["largetype"] = str(largetype)
    if autocomplete is not None:
        entry["autocomplete"] = autocomplete
        entry["valid"] = False
    return entry


def error_item(title, subtitle):
    return item(title, subtitle, valid=False)


def emit(items):
    print(json.dumps({"items": items}))


# ---------------------------------------------------------------------------
# Mode handlers
# ---------------------------------------------------------------------------

def parse_int(s):
    try:
        n = int(s)
        return n if n >= 0 else None
    except (ValueError, OverflowError):
        return None


def handle_nth(raw):
    n = parse_int(raw)
    if n is None:
        return [error_item("Enter a number 0-1000", f"'{raw}' is not a valid number")]
    if n > MAX_N:
        return [error_item(f"N must be <= {MAX_N}", f"{n} exceeds the maximum")]
    result = str(fibonacci(n))
    return [item(
        title=result,
        subtitle=f"F({n}) -- {len(result)} digit{'s' if len(result) != 1 else ''}",
        arg=result,
        copy=result,
        largetype=f"F({n}) = {result}",
    )]


def handle_sequence(raw):
    n = parse_int(raw)
    if n is None:
        return [error_item("Enter a number 1-1000", f"'{raw}' is not a valid number")]
    if n > MAX_N:
        return [error_item(f"N must be <= {MAX_N}", f"{n} exceeds the maximum")]
    if n == 0:
        return [error_item("Enter a number >= 1", "Need at least 1 to show a sequence")]

    seq = fibonacci_sequence(n)
    full = ", ".join(str(x) for x in seq)
    preview = full if len(full) <= 100 else full[:97] + "..."

    items = [item(
        title=preview,
        subtitle=f"First {n} Fibonacci numbers -- press Enter to copy all",
        arg=full,
        copy=full,
        largetype=f"First {n} Fibonacci numbers:\n{full}",
    )]

    for i, val in enumerate(seq[:MAX_INDIVIDUAL_ITEMS]):
        items.append(item(
            title=str(val),
            subtitle=f"F({i})",
            arg=str(val),
            copy=str(val),
            largetype=f"F({i}) = {val}",
        ))

    if n > MAX_INDIVIDUAL_ITEMS:
        items.append(error_item(
            f"... and {n - MAX_INDIVIDUAL_ITEMS} more",
            "Select the first item to copy the full sequence",
        ))

    return items


def handle_check(raw):
    n = parse_int(raw)
    if n is None:
        return [error_item("Enter a non-negative number", f"'{raw}' is not valid")]
    if n > MAX_VALUE:
        return [error_item(f"Value must be <= F({MAX_N})", f"{raw} exceeds the maximum")]

    found, idx = is_fibonacci(n)
    if found:
        text = f"F({idx}) = {n}"
        return [item(
            title=f"Yes -- {n} is a Fibonacci number",
            subtitle=text,
            arg=text,
            copy=text,
            largetype=f"{n} IS a Fibonacci number\n{text}",
        )]

    lo_val, lo_idx, hi_val, hi_idx = surrounding_fibs(n)
    subtitle = f"Between F({lo_idx})={lo_val} and F({hi_idx})={hi_val}"
    return [item(
        title=f"No -- {n} is not a Fibonacci number",
        subtitle=subtitle,
        arg=str(n),
        copy=str(n),
        largetype=f"{n} is NOT a Fibonacci number\n"
                  f"Nearest below: F({lo_idx}) = {lo_val}\n"
                  f"Nearest above: F({hi_idx}) = {hi_val}",
    )]


def handle_nearest(raw):
    n = parse_int(raw)
    if n is None:
        return [error_item("Enter a non-negative number", f"'{raw}' is not valid")]
    if n > MAX_VALUE:
        return [error_item(f"Value must be <= F({MAX_N})", f"{raw} exceeds the maximum")]

    fib_val, idx = nearest_fibonacci(n)
    dist = abs(n - fib_val)
    tag = "exact match!" if dist == 0 else f"distance: {dist}"

    return [item(
        title=str(fib_val),
        subtitle=f"F({idx}) -- nearest Fibonacci to {n} ({tag})",
        arg=str(fib_val),
        copy=str(fib_val),
        largetype=f"Nearest Fibonacci to {n}:\nF({idx}) = {fib_val}\n{tag.capitalize()}",
    )]


def handle_ratio():
    phi = (1 + math.sqrt(5)) / 2
    phi_full = f"{phi:.50f}"
    inv_full = f"{1 / phi:.50f}"

    items = [
        item(
            title=f"phi = {phi_full[:20]}...",
            subtitle="The Golden Ratio  (1 + sqrt(5)) / 2",
            arg=phi_full,
            copy=phi_full,
            largetype=f"phi = {phi_full}",
        ),
        item(
            title=f"1/phi = {inv_full[:20]}...",
            subtitle="Reciprocal of phi (also phi - 1)",
            arg=inv_full,
            copy=inv_full,
            largetype=f"1/phi = {inv_full}",
        ),
        item(
            title="phi^2 = phi + 1",
            subtitle=f"{phi**2:.15f} = {phi:.15f} + 1",
            arg=f"{phi**2:.50f}",
            copy=f"{phi**2:.50f}",
            largetype=f"phi^2 = phi + 1\n{phi**2:.50f}",
        ),
    ]

    # Convergence of consecutive Fibonacci ratios
    a, b = 1, 1
    for i in range(3, 14):
        a, b = b, a + b
        ratio = b / a
        diff = abs(ratio - phi)
        items.append(item(
            title=f"F({i + 1})/F({i}) = {b}/{a} = {ratio:.12f}",
            subtitle=f"Diff from phi: {diff:.2e}",
            arg=f"{ratio:.15f}",
            copy=f"{ratio:.15f}",
            largetype=f"F({i + 1})/F({i}) = {b}/{a}\n= {ratio:.15f}\nDiff from phi: {diff:.2e}",
        ))

    return items


# ---------------------------------------------------------------------------
# Mode menu (Option C: shown when query is empty)
# ---------------------------------------------------------------------------

def mode_menu():
    return [
        item("Nth Fibonacci Number", "Type a number to get F(n) -- e.g. 10 -> 55",
             autocomplete="fib "),
        item("Fibonacci Sequence", "First N numbers -- e.g. seq 8 -> 0, 1, 1, 2, 3, 5, 8, 13",
             autocomplete="fib seq "),
        item("Check Membership", "Is a number Fibonacci? -- e.g. check 21",
             autocomplete="fib check "),
        item("Nearest Fibonacci", "Closest Fibonacci -- e.g. near 50 -> 55",
             autocomplete="fib near "),
        item("Golden Ratio", "phi, 1/phi, and convergence of F(n+1)/F(n)",
             autocomplete="fib ratio"),
    ]


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

MODES = {
    "seq":   ("Type a number", "e.g. seq 8", handle_sequence),
    "check": ("Type a number", "e.g. check 21", handle_check),
    "near":  ("Type a number", "e.g. near 50", handle_nearest),
}


def main():
    query = sys.argv[1].strip() if len(sys.argv) > 1 else ""

    # Alfred may include the keyword in {query} depending on version
    # and autocomplete behavior — strip it defensively
    if query.startswith("fib "):
        query = query[4:].strip()
    elif query == "fib":
        query = ""

    if not query:
        return emit(mode_menu())

    if query.startswith("ratio"):
        return emit(handle_ratio())

    for prefix, (hint_title, hint_sub, handler) in MODES.items():
        if query.startswith(prefix):
            arg = query[len(prefix):].strip()
            if arg:
                return emit(handler(arg))
            return emit([error_item(hint_title, hint_sub)])

    # Default: Nth Fibonacci number
    emit(handle_nth(query))


if __name__ == "__main__":
    main()
