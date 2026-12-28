#!/usr/bin/env python3
"""Collect the vendor files listed in proprietary-files.txt from local sources into firmware/r0q-dump, by SHA-1.

A file is taken only if its SHA-1 equals one pinned in the list. Paths whose content differs are reported, and copied
from the first source only with --allow-mismatch. Usage: assemble-blobs.py LIST OUT SOURCE... (sources in priority order)
"""
import hashlib, os, shutil, sys
from concurrent.futures import ThreadPoolExecutor

args = [a for a in sys.argv[1:] if a != "--allow-mismatch"]
allow = "--allow-mismatch" in sys.argv
listing, out, sources = args[0], args[1], args[2:]

def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

entries, section = [], ""
for line in open(listing):
    line = line.strip()
    if line.startswith("#"):
        section = line.lstrip("# ")
    elif line:
        spec, *hashes = line.split("|")
        entries.append((spec.lstrip("-").split(";")[0].split(":")[0], hashes, section))

def resolve(entry):
    path, hashes, section = entry
    found = [(s, os.path.join(s, path)) for s in sources if os.path.isfile(os.path.join(s, path))]
    for s, f in found:
        if not hashes or sha1(f) in hashes:
            return entry, "ok", s, f
    return (entry, "mismatch", *found[0]) if found else (entry, "missing", None, None)

count, report = {}, []
with ThreadPoolExecutor(8) as pool:
    for (path, hashes, section), state, src, f in pool.map(resolve, entries):
        key = (state, src)
        count[key] = count.get(key, 0) + 1
        if state != "ok":
            report.append(f"{state}\t{section}\t{path}\t{src or ''}")
        if state == "ok" or (state == "mismatch" and allow):
            dst = os.path.join(out, path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(f, dst)
for k, v in sorted(count.items(), key=str):
    print(v, *k)
with open(out.rstrip("/") + "-report.tsv", "w") as f:
    f.write("\n".join(report) + "\n")
