import re
text = open('../../shared_agora/COLONY_LIB_API.md', encoding='utf-8').read()
lines = text.splitlines()
for i, l in enumerate(lines):
    if re.search(r'(?i)(roman|pitfall.{0,3}19)', l):
        print(f"{i+1}: {l}")
