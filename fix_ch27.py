with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'r') as f:
    content = f.read()

old = '''| Limit | Description | Typical Value |
|-------|-------------|---------------|
| Concurrent rules | Rules running at once | Varies by tier |
| Rule run frequency | How often a rule runs | Varies by tier |
| Rule lookback | How far back a rule can look | Varies by tier |
| Alert volume | Alerts per rule per day | Varies by tier |'''

new = '''| Limit | Description | Typical Value |
|-------|-------------|---------------|
| Concurrent rules | Rules running at once | Typically 50-100, varies by tier |
| Rule run frequency | How often a rule runs | Minimum 5 minutes, varies by tier |
| Rule lookback | How far back a rule can look | Typically up to 30 days |
| Alert volume | Alerts per rule per day | Typically 10,000+, varies by tier |'''

if old in content:
    content = content.replace(old, new)
    with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'w') as f:
        f.write(content)
    print('Success!')
else:
    print('Not found!')
    idx = content.find('| Concurrent rules | Rules running at once | Varies by tier |')
    if idx >= 0:
        print(repr(content[idx:idx+300]))