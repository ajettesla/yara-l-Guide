with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'r') as f:
    content = f.read()

content = content.replace('Tested with `createEvents()` against known-bad data', 'Tested with YARA-L Rule Editor test against known-bad data')

with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'w') as f:
    f.write(content)

print('Done')