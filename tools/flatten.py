"""Make a heavy task's runtime stage start FROM builder instead of copying builder's trees into a fresh base.

Same final file tree (minus build-only packages, purged at the end), about half the peak disk:
no second full copy of /app, /opt and /usr/local/lib. Local runs only, to fit a ~70 GB build disk.
"""
import re, sys
p = sys.argv[1]
s = open(p).read()
if "FROM builder AS runtime" in s:
    sys.exit(0)
head, rt = s.split("FROM base AS runtime", 1)
base_pkgs = set(re.search(r"FROM python:\S+ AS base.*?apt-get install -y --no-install-recommends ([^\\&]+)", head, re.S).group(1).split())
rt = re.sub(r"\n# Copy [^\n]*\nCOPY --from=builder [^\n]*\n", "\n", rt)
rt = re.sub(r"\nCOPY --from=builder [^\n]*", "", rt)
build_only = [x for x in "build-essential gcc git libc6-dev xz-utils curl".split() if x not in base_pkgs]
purge = ("RUN apt-get purge -y " + " ".join(build_only) + " >/dev/null 2>&1; apt-get autoremove -y >/dev/null 2>&1; "
         "rm -rf /var/lib/apt/lists/*; true\n")
rt = rt.replace("\n# No ENTRYPOINT", "\n" + purge + "\n# No ENTRYPOINT")
open(p, "w").write(head + "FROM builder AS runtime" + rt)
print("flattened", p, "purged", build_only)
