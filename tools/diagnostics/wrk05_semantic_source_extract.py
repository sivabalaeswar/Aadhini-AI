#!/data/data/com.termux/files/usr/bin/python
"""WRK-05.3 narrow semantic source review extractor.
Read-only: extracts only explicitly allowlisted function definitions from six source files.
Never imports/executes project code, reads env files, opens DBs, or prints provider-key/prompt functions.
Review output before sharing; do not run this against a modified or untrusted checkout.
"""
import ast, hashlib
from pathlib import Path
from datetime import datetime

HOME = Path.home().resolve()
FILES = [
    ("CORE_V3", "aadhini_core/app/aadhini_engine_v3.py",
     {"init_db", "current_mode", "switch_mode", "recent_history", "relevant_memories",
      "save_message", "add_memory", "save_memory_if_new", "do_GET", "do_POST"}),
    ("BRIDGE_SERVER", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/server.py",
     {"do_GET", "do_POST", "do_OPTIONS"}),
    ("BRIDGE_INTEGRATION", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/integration_engine.py",
     {"process_chat"}),
    ("BRIDGE_SCHEDULER", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/scheduler.py",
     {"initialize", "create_schedule", "list_scheduled", "run_due_tasks", "resolve_schedule_approval", "start_scheduler"}),
    ("BRIDGE_APPROVAL", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/security/approval_workflow.py",
     {"initialize", "request_approval", "approve_request", "check_approval"}),
    ("BRIDGE_TASK_ENGINE", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/task_engine.py",
     {"initialize", "create_task", "get_task", "list_tasks", "search_tasks", "update_task", "delete_task"}),
]
MAX_FUNCTION_LINES = 180
MAX_TOTAL_LINES = 1400

def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main():
    print("WRK-05.3 NARROW SEMANTIC SOURCE EXTRACT")
    print("Captured:", datetime.now().astimezone().isoformat(timespec="seconds"))
    print("MODE=READ_ONLY; PROJECT_CODE_EXECUTED=NO; DATABASES_OPENED=NO; ENV_READ=NO")
    print("Excluded functions include API-key loading, provider calls, system prompts and chat text.")
    total = 0
    for label, rel, allow in FILES:
        path = (HOME / rel).resolve()
        try:
            path.relative_to(HOME)
        except ValueError:
            print("\n", label, "REJECTED_PATH")
            continue
        print("\n" + "=" * 76)
        print(label, "PATH:", path)
        if not path.is_file():
            print("STATUS=MISSING")
            continue
        before = sha(path)
        raw = path.read_bytes()
        after = sha(path)
        if before != after:
            print("STATUS=CHANGED_DURING_READ; SKIPPED")
            continue
        try:
            source = raw.decode("utf-8")
            tree = ast.parse(source)
        except (UnicodeDecodeError, SyntaxError) as exc:
            print("STATUS=AST_PARSE_FAILED", type(exc).__name__)
            continue
        lines = source.splitlines()
        found = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in allow:
                found[node.name] = node
        print("SHA256:", before)
        print("ALLOWLISTED_FUNCTIONS:", ", ".join(sorted(allow)))
        print("FOUND_FUNCTIONS:", ", ".join(sorted(found)) if found else "(none)")
        for name in sorted(found):
            node = found[name]
            start = node.lineno
            end = getattr(node, "end_lineno", node.lineno)
            count = end - start + 1
            if count > MAX_FUNCTION_LINES:
                print("\n---", name, "L{}-L{}".format(start, end), "SKIPPED_TOO_LONG", count)
                continue
            if total + count > MAX_TOTAL_LINES:
                print("\nTOTAL_LINE_LIMIT_REACHED; remaining functions skipped")
                return
            print("\n--- {} L{}-L{} ---".format(name, start, end))
            for number in range(start, end + 1):
                print("{:04d}: {}".format(number, lines[number - 1]))
            total += count
    print("\n" + "=" * 76)
    print("EXTRACTED_SOURCE_LINES:", total)
    print("No source, config, database, APK, service, port or UI was changed.")

if __name__ == "__main__":
    main()
