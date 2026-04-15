#!/bin/sh
set -e

# Called by python-semantic-release during `semantic-release version`.
# NEW_VERSION is provided by PSR in the environment (e.g. "1.2.0").

if [ -z "$NEW_VERSION" ]; then
    echo "Error: NEW_VERSION not set" >&2
    exit 1
fi

# Update version in info.plist
python3 -c "
import re, os

version = os.environ['NEW_VERSION']

with open('info.plist') as f:
    content = f.read()

content = re.sub(
    r'(<key>version</key>\s*<string>)[^<]*(</string>)',
    rf'\g<1>{version}\g<2>',
    content,
)

with open('info.plist', 'w') as f:
    f.write(content)
"

# Stage info.plist so PSR includes it in the release commit
git add info.plist

# Build Alfred workflow bundle
mkdir -p dist
zip -r dist/Fibonacci-Calculator.alfredworkflow info.plist fib.py icon.png
