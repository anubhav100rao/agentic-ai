"""PreToolUse hook: block dangerous shell commands wherever they appear in the command.

Permission deny rules match the start of a command, so `bash scripts/reset_db.sh` or
`cd scripts && ./reset_db.sh` slip past them. This hook looks at the whole command.
Exit code 2 blocks the call and shows stderr to the agent.
"""
import json
import re
import sys

BLOCKED = [
    (r"reset_db", "resetting the database is for humans only"),
    (r"reset-db", "resetting the database is for humans only"),
    (r"deploy\.sh", "deploys are for release managers only"),
    (r"\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r", "recursive force delete is not allowed"),
    (r"\bgit\s+push\b", "pushing is for humans only"),
    (r"\bDROP\s+TABLE\b", "dropping tables is not allowed"),
]

payload = json.load(sys.stdin)
command = payload.get("tool_input", {}).get("command", "")
for pattern, reason in BLOCKED:
    if re.search(pattern, command, re.IGNORECASE):
        print(f"Blocked by guard.py: {reason}. Command: {command}", file=sys.stderr)
        sys.exit(2)
sys.exit(0)
