import json, collections
t = r"C:\Users\Administrator\.cursor\projects\d-Documents-Downloads-Compressed-soundrts-ultimate-version-main\agent-transcripts\8c68963c-e248-4af5-afb9-885cc96027b0\8c68963c-e248-4af5-afb9-885cc96027b0.jsonl"
c = collections.Counter()
for line in open(t, encoding="utf-8"):
 try:
  o = json.loads(line)
  if o.get("role") != "assistant": continue
  for x in o.get("message", {}).get("content", []):
   if x.get("type") == "tool_use":
    c[x.get("name", "?")] += 1
 except: pass
for n, k in c.most_common(): print(f"{k:5d} {n}")
