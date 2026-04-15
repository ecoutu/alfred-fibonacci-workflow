#!/usr/bin/env python3
"""Build script for python-semantic-release.

Called via build_command during `semantic-release version`.
Uses only stdlib modules so it runs inside the PSR Docker container.
"""

import os
import re
import subprocess
import zipfile

version = os.environ["NEW_VERSION"]

# --- Update version in info.plist -------------------------------------------

with open("info.plist") as f:
    content = f.read()

content = re.sub(
    r"(<key>version</key>\s*<string>)[^<]*(</string>)",
    rf"\g<1>{version}\g<2>",
    content,
)

with open("info.plist", "w") as f:
    f.write(content)

# Stage info.plist so PSR includes it in the release commit
subprocess.run(["git", "add", "info.plist"], check=True)

# --- Build Alfred workflow bundle --------------------------------------------

os.makedirs("dist", exist_ok=True)

with zipfile.ZipFile(
    "dist/Fibonacci-Calculator.alfredworkflow", "w", zipfile.ZIP_DEFLATED
) as zf:
    for name in ("info.plist", "fib.py", "icon.png"):
        zf.write(name)

print(f"Built dist/Fibonacci-Calculator.alfredworkflow v{version}")
