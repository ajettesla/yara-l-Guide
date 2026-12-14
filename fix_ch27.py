with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'r') as f:
    content = f.read()

old = '''| Frequency | Use Case | Considerations |
|-----------|----------|----------------|
| Every 1 minute | Critical real-time detections | High resource usage |
| Every 5 minutes | Most detection rules | Good balance |
| Every 15 minutes | Less critical detections | Lower resource usage |
| Every hour | Historical/daily detections | Lowest resource usage |

**Skepticism:** More frequent = faster detection but higher cost. Less frequent = cheaper but slower detection. Match frequency to the detection's urgency.'''

new = '''| Frequency | Use Case | Considerations |
|-----------|----------|----------------|
| Every 5 minutes | Critical real-time detections | High resource usage |
| Every 15 minutes | Most detection rules | Good balance |
| Every 30 minutes | Less critical detections | Lower resource usage |
| Every hour | Historical/daily detections | Lowest resource usage |

**Skepticism:** Google SecOps does not support 1-minute rule frequency. Minimum scheduling interval is typically 5 minutes. More frequent = faster detection but higher cost. Less frequent = cheaper but slower detection. Match frequency to the detection's urgency.'''

if old in content:
    content = content.replace(old, new)
    with open('/tmp/opencode/yara-l-Guide/YARA-L.md', 'w') as f:
        f.write(content)
    print('Chapter 27.2 fixed!')
else:
    print('Not found!')
    idx = content.find('| Frequency | Use Case | Considerations |')
    if idx >= 0:
        print(repr(content[idx:idx+300]))