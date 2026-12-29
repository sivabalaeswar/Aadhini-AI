#!/data/data/com.termux/files/usr/bin/python
"""Read-only WRK-05 source-contract structure inventory.
Reads only six named source files under $HOME. Never imports or executes project code,
reads .env, opens databases, prints source lines, or emits arbitrary string literals.
"""
import ast, hashlib, os, re
from pathlib import Path
from datetime import datetime

HOME = Path.home().resolve()
FILES = [
    ("CORE_V3", "aadhini_core/app/aadhini_engine_v3.py", "a14e767fb68f5d23c182142ffb60506a7c92cb5e132de5df0e2eff214b222608"),
    ("BRIDGE_SERVER", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/server.py", "731db5c20d702946f89e41c07320dcee8199f0e858ac0aeab7867230cac01700"),
    ("BRIDGE_INTEGRATION", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/integration_engine.py", "0b75980936b188ed4e8aa496532598ca82b05eb618dd16965e0d1df5cf5e498a"),
    ("BRIDGE_SCHEDULER", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/scheduler.py", "c408f11543d2ed7e3ef5d76ec762b5723b4491fb2d9bd87ed060148cebd0ed80"),
    ("BRIDGE_APPROVAL", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/security/approval_workflow.py", "ab75a84a02e3214e5f6feec1f1e7514268f2d73eef032441b710051233f1c818"),
    ("BRIDGE_TASK_ENGINE", "downloads/Aadhini_AI_Bridge_Termux_v02/Aadhini_AI_Bridge_Termux_v02/tasks/task_engine.py", "3383abf095c4c2b27c3954f55415d9d7ff47678b52b4ff362e3c45cc3643dfe9"),
]
HTTP = {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"}
MODES = {"normal", "work", "task", "emotional", "guardian", "intimacy", "companion", "bike", "tv_kids", "tv_entertainment", "tv_work", "avita_work"}
SAFE_FIELDS = {"message", "request_id", "conversation_id", "mode", "client", "locale", "task_id", "schedule_id", "approval_id", "execution_id", "operation", "status", "state", "action", "approval", "parameters", "timezone", "expires_at", "created_at", "updated_at", "memory_id", "scope", "vault_scope", "conversation_messages", "memory_items"}
FOCUS = re.compile(r"(chat|mode|memory|approval|approve|schedule|task|health|auth|key|database|schema|execute|dispatch|scheduler|route|handler|main|server)", re.I)
IDENTIFIERS = {"conversation_id", "request_id", "current_mode", "session_state", "mode_override", "default_mode", "vault_scope", "intimacy", "approval_id", "expires_at", "consumed_at", "parameter_hash", "requester", "actor", "task_id", "schedule_id", "execution_id", "idempotency", "nonce", "timestamp", "signature", "auth"}
TABLE_RE = re.compile(r'(?i)\b(?:CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?|INSERT\s+INTO|UPDATE|DELETE\s+FROM)\s+["]?([A-Za-z_][A-Za-z0-9_]*)')

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def call_name(node):
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.Attribute): return node.attr
    return ""

def main():
    print("WRK-05.2 TERMUX SOURCE-CONTRACT INVENTORY")
    print("Captured:", datetime.now().astimezone().isoformat(timespec="seconds"))
    print("Python:", os.sys.version.split()[0])
    print("Home:", HOME)
    print("MODE=READ_ONLY; PROJECT_CODE_EXECUTED=NO; DATABASES_OPENED=NO")
    print("ENV_FILES_READ=NO; SECRETS_PRINTED=NO; SOURCE_LINES_PRINTED=NO")
    for label, rel, expected_hash in FILES:
        path = (HOME / rel).resolve()
        print("\n" + "=" * 68)
        print(label)
        try:
            path.relative_to(HOME)
        except ValueError:
            print("STATUS=REJECTED_PATH_OUTSIDE_HOME")
            continue
        if not path.is_file():
            print("STATUS=MISSING")
            print("EXPECTED_PATH:", HOME / rel)
            continue
        before = path.stat()
        hash_before = digest(path)
        raw = path.read_bytes()
        try:
            source = raw.decode("utf-8")
            tree = ast.parse(source)
            parse_status = "AST_PARSE_OK"
        except (UnicodeDecodeError, SyntaxError) as exc:
            tree = None
            parse_status = "AST_PARSE_FAILED_" + type(exc).__name__
        after = path.stat()
        hash_after = digest(path)
        print("STATUS=PRESENT")
        print("PATH:", path)
        print("SIZE_BYTES:", before.st_size)
        print("MTIME_EPOCH:", int(before.st_mtime))
        print("SHA256_BEFORE:", hash_before)
        print("SHA256_AFTER:", hash_after)
        print("MATCHES_2026_12_28_MANIFEST:", "YES" if hash_before == expected_hash else "NO")
        print("EXPECTED_MANIFEST_SHA256:", expected_hash)
        print("SOURCE_UNCHANGED_DURING_READ:", "YES" if hash_before == hash_after else "NO")
        print("AST:", parse_status)
        if tree is None: continue

        functions, routes, fields, modes, tables = [], set(), set(), set(), set()
        calls_info, ids_info = [], []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = [a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs]
                functions.append((node.lineno, node.name, args))
                if FOCUS.search(node.name):
                    calls = sorted({call_name(n.func) for n in ast.walk(node) if isinstance(n, ast.Call) and call_name(n.func)})
                    ids = sorted({n.id for n in ast.walk(node) if isinstance(n, ast.Name) and n.id in IDENTIFIERS})
                    calls_info.append((node.lineno, node.name, calls[:30]))
                    ids_info.append((node.lineno, node.name, ids))
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Call):
                        dec_name = call_name(dec.func).lower()
                        if "route" in dec_name or dec_name in {"get", "post", "put", "delete"}:
                            for arg in dec.args:
                                if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value.startswith("/") and len(arg.value) < 120:
                                    routes.add((node.lineno, "DECORATOR_PATH", arg.value))
            if isinstance(node, ast.Compare):
                left = node.left
                attr = left.attr.lower() if isinstance(left, ast.Attribute) else ""
                if attr in {"path", "command", "method", "request_method"}:
                    for comp in node.comparators:
                        if isinstance(comp, ast.Constant) and isinstance(comp.value, str):
                            val = comp.value
                            if attr in {"method", "request_method"} and val.upper() in HTTP:
                                routes.add((node.lineno, "METHOD_CHECK", val.upper()))
                            elif attr in {"path", "command"} and val.startswith("/") and len(val) < 120:
                                routes.add((node.lineno, "PATH_CHECK", val))
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.lower() in MODES:
                modes.add(node.value.lower())
            if isinstance(node, ast.Call) and call_name(node.func) in {"get", "pop", "setdefault"} and node.args:
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value in SAFE_FIELDS:
                    fields.add(arg.value)
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
                val = node.slice.value
                if isinstance(val, str) and val in SAFE_FIELDS: fields.add(val)
        for match in TABLE_RE.finditer(source): tables.add(match.group(1))
        # Query table names are extracted only from string literals containing SELECT,
        # avoiding false positives from Python's "from module import ..." statements.
        for item in ast.walk(tree):
            if isinstance(item, ast.Constant) and isinstance(item.value, str) and re.search(r"(?i)\bSELECT\b", item.value):
                for match in re.finditer(r'(?i)\b(?:FROM|JOIN)\s+["]?([A-Za-z_][A-Za-z0-9_]*)', item.value):
                    tables.add(match.group(1))

        print("FUNCTIONS:")
        for line, name, args in sorted(functions):
            print("  L{} {}({})".format(line, name, ", ".join(args)))
        print("ROUTES_AND_METHOD_CHECKS:")
        for line, kind, val in sorted(routes): print("  L{} {} {}".format(line, kind, val))
        print("ALLOWLISTED_REQUEST_FIELDS:", ", ".join(sorted(fields)) if fields else "(none detected)")
        print("MODE_TOKENS:", ", ".join(sorted(modes)) if modes else "(none detected)")
        print("SQL_TABLE_IDENTIFIERS:", ", ".join(sorted(tables)) if tables else "(none detected)")
        print("FOCUSED_FUNCTION_CALLS:")
        for line, name, calls in sorted(calls_info):
            print("  L{} {}: {}".format(line, name, ", ".join(calls) if calls else "(none)"))
        print("FOCUSED_STATE_IDENTIFIERS:")
        for line, name, ids in sorted(ids_info):
            print("  L{} {}: {}".format(line, name, ", ".join(ids) if ids else "(none)"))
        if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns:
            print("WARNING=FILE_METADATA_CHANGED_DURING_READ")
    print("\n" + "=" * 68)
    print("END_OF_INVENTORY")
    print("No listener, process, port, service, database, APK or project setting was changed.")

if __name__ == "__main__":
    main()
