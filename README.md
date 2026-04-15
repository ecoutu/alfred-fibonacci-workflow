# Alfred Fibonacci Workflow

An [Alfred](https://www.alfredapp.com/) workflow for calculating Fibonacci numbers, sequences, membership checks, nearest values, and exploring the golden ratio.

## Features

| Mode | Input | Output |
|------|-------|--------|
| **Nth number** | `fib 10` | `55` (F(10), 2 digits) |
| **Sequence** | `fib seq 8` | `0, 1, 1, 2, 3, 5, 8, 13` |
| **Membership** | `fib check 21` | Yes -- F(8) = 21 |
| **Nearest** | `fib near 50` | `55` (F(10), distance: 5) |
| **Golden ratio** | `fib ratio` | phi, 1/phi, phi^2, convergence table |

Type `fib` with no argument to see the mode menu. Press **Tab** to autocomplete a mode, then type your number.

### Actions

- **Enter** -- Copy result to clipboard
- **Cmd+C** -- Copy result
- **Cmd+L** -- Show in Large Type

## Installation

### From release

1. Download the latest `Fibonacci-Calculator.alfredworkflow` from [Releases](../../releases)
2. Double-click to import into Alfred

### From source

```sh
git clone https://github.com/ecoutu/alfred-fibonacci-workflow.git
cd alfred-fibonacci-workflow
zip -r Fibonacci-Calculator.alfredworkflow info.plist fib.py
open Fibonacci-Calculator.alfredworkflow
```

## Requirements

- [Alfred](https://www.alfredapp.com/) with Powerpack
- Python 3 (included with macOS)

## Configuration

- **Keyword**: `fib` (configurable in Alfred's workflow editor)
- **Max N**: 1000 (F(1000) is a 209-digit number)
- **Algorithm**: Iterative loop -- O(N) time, O(1) space

## License

[MIT](LICENSE)
