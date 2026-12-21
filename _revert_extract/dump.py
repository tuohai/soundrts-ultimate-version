import json
import os

path = r"C:\Users\Administrator\.cursor\projects\c-Users-Administrator-Desktop-soundrts1-3-8-1-soundrts-1-4-5-1\agent-transcripts\a24d8b36-ad52-48be-9593-1f1459bf452e\a24d8b36-ad52-48be-9593-1f1459bf452e.jsonl"
out = r"C:\Users\Administrator\Desktop\soundrts1.3.8.1项目\soundrts-1.4.5.1\_revert_extract"
with open(path, encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if i != 298:
            continue
        obj = json.loads(line)
        content = obj.get("message", {}).get("content") or []
        for j, part in enumerate(content):
            if not isinstance(part, dict) or part.get("name") != "StrReplace":
                continue
            inp = part.get("input") or {}
            p = inp.get("path", "")
            if "修复8" in p:
                tag = "fix8"
            elif "修复14" in p:
                tag = "fix14"
            else:
                tag = "main"
            fname = f"298_{j}_{tag}_{os.path.basename(p)}.txt"
            with open(os.path.join(out, fname), "w", encoding="utf-8") as w:
                w.write("PATH: " + p + "\n")
                w.write("===== OLD =====\n")
                w.write(inp.get("old_string", ""))
                w.write("\n===== NEW =====\n")
                w.write(inp.get("new_string", ""))
            print(fname, "old", len(inp.get("old_string", "")), "new", len(inp.get("new_string", "")))
