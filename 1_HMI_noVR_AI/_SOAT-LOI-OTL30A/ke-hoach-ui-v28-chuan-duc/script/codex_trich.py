# Trích lời chủ máy + câu trả lời của Codex từ file phiên rollout-*.jsonl
#   python codex_trich.py <out_dir> <file.jsonl> [file2.jsonl ...]
import json, os, sys, datetime

def vn(ts):
    try:
        t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) + datetime.timedelta(hours=7)
        return t.strftime("%m-%d %H:%M")
    except Exception:
        return ts[:16]

def texts(content):
    out = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") in ("input_text", "output_text", "text"):
            out.append(c.get("text", ""))
    return "\n".join(out)

def bo_qua(t):
    s = t.lstrip()
    return (s.startswith("<environment_context") or s.startswith("<user_instructions") or s.startswith("# AGENTS.md")
            or s.startswith("<permissions") or s.startswith("<collaboration") or "<INSTRUCTIONS>" in s[:200])

out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=True)
for path in sys.argv[2:]:
    name = os.path.basename(path)[8:27]
    lines = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        try:
            d = json.loads(raw)
        except Exception:
            continue
        p = d.get("payload") or {}
        ts = vn(d.get("timestamp", ""))
        if d.get("type") == "session_meta":
            lines.append(f"### PHIEN {ts} cwd={p.get('cwd')} nguon={p.get('source')} thread={p.get('thread_source')}")
        elif d.get("type") == "response_item" and p.get("type") == "message" and p.get("role") in ("user", "assistant"):
            t = texts(p.get("content"))
            if not t.strip() or (p["role"] == "user" and bo_qua(t)):
                continue
            tag = "CHU MAY" if p["role"] == "user" else "CODEX"
            lines.append(f"\n===== [{ts}] {tag} ({len(t)} ky tu)\n{t}")
    with open(os.path.join(out_dir, name + ".txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(name, len(lines), "muc")
