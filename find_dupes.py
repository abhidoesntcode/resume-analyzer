import json
import re
from collections import Counter

file_path = 'dataset/recommendations.json'
with open(file_path, 'r') as f:
    content = f.read()

# Match lines like:   "graphql": {
keys = re.findall(r'^  "(.*?)":', content, re.MULTILINE)
dupes = [k for k, c in Counter(keys).items() if c > 1]
print(f"Duplicates found: {dupes}")

# Also show where they are
for dupe in dupes:
    indices = [m.start() for m in re.finditer(f'^  "{dupe}":', content, re.MULTILINE)]
    for idx in indices:
        line_num = content.count('\n', 0, idx) + 1
        print(f"Key '{dupe}' found at line {line_num}")
