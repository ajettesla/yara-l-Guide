with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'r') as f:
    content = f.read()

content = content.replace('testing with `createEvents()`', 'testing with YARA-L Rule Editor test')
content = content.replace('Test with `createEvents()`', 'Test with YARA-L Rule Editor test')
content = content.replace('Testing with `createEvents()`', 'Testing with YARA-L Rule Editor test')
content = content.replace('Test with createEvents() example', 'Test with YARA-L Rule Editor test example')
content = content.replace('3. Test with `createEvents()` synthetic data', '3. Test with YARA-L Rule Editor test')

with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'w') as f:
    f.write(content)

print('Done')