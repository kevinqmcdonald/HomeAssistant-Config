"""PostToolUse hook: lint YAML files changed by Claude Code.

Exit 2 blocks the tool call and feeds stderr back to Claude.
"""
import sys;
import json;
import subprocess;


def main() -> int:
  data = json.load(sys.stdin)
  tool_input = data.get("tool_input") or {}
  path = tool_input.get('file_path','')

  # Ignore YAML files in the blueprints folder since they are community-owned
  if not path.endswith('.yaml') or 'blueprints' in path:
    return 0

  result = subprocess.run(
    ['yamllint', '-f', 'parsable', path], 
    capture_output=True, 
    text=True
  )
  print(result.stdout + result.stderr, file=sys.stderr)
  if result.returncode:
    return 2
  else:
    return 0


if __name__ == "__main__":
    sys.exit(main())