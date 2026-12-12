# YARA-L 2.0 Guide — Google SecOps Detection Rules

A comprehensive, practical guide for writing YARA-L 2.0 detection rules in Google SecOps, designed for analysts transitioning from CrowdStrike CQL.

## Overview

This guide contains **26 chapters** covering the complete YARA-L 2.0 language, with:
- **19 rule drafts** (R01–R19) — progressive examples from single-event to multi-stage detections
- **22 searches** (S01–S22) — investigative queries for discovery and debugging
- **20 practice questions** — hands-on exercises with answer key

## Contents

| Chapter | Topic |
|---------|-------|
| 01 | Start with a question — frame the detection before writing |
| 02 | Read the event before writing the rule — UDM fields, timestamps |
| 03 | `meta` — describe the rule (author, description, severity, ATT&CK) |
| 04 | `events` — filter, bind placeholders, join event roles |
| 05 | `re.*` — regex test, capture, capture_all, replace |
| 06 | Strings, arrays, maps — text cleaning, repeated fields, map lookups |
| 07 | `match` — grouping keys, time buckets (`by`), windows (`over`, `before`, `after`) |
| 08 | `outcome` — reuse values, calculate statistics, return evidence |
| 09 | `condition` — final test for detection (`#e >= 5`, etc.) |
| 10 | `options` — empty keys, duplicate suppression |
| 11 | Search — `dedup`, `order`, `limit`, `select`/`unselect` |
| 12 | Worked example — login failures to sorted table |
| 13 | `metrics.*` — time bins, historical statistics |
| 14 | Thresholds and distinct counts |
| 15 | Join records on the right value |
| 16 | Require a strict event sequence |
| 17 | Detect an expected event that never appears |
| 18 | Lists, tables, and entity context |
| 19 | Cloud Storage case study |
| 20 | Searches, charts, and multiple stages |
| 21 | Use history or earlier detections |
| 22 | Debug, test, and release |
| 23 | CQL to YARA-L reference — side-by-side translation |
| 24 | Practice and answer key |
| 25 | Function index |
| 26 | Sources and verification notes |

## Quick Start

```bash
# View the guide
cat YARA-L.md

# Or open in your preferred markdown viewer
```

## Prerequisites

- Access to **Google SecOps** (formerly Chronicle)
- Basic familiarity with **CrowdStrike CQL** (referenced throughout)
- Understanding of **UDM** (Unified Data Model) field structure

## Related Resources

- [Google SecOps YARA-L Documentation](https://docs.cloud.google.com/chronicle/docs/yara-l/getting-started)
- [CQL Reference Guide](../cql-repo/CQL.md) — companion guide referenced in this document
- [UDM Field List](https://docs.cloud.google.com/chronicle/docs/reference/udm-field-list)
- [YARA-L 2.0 Examples](https://docs.cloud.google.com/chronicle/docs/yara-l/yara-l-2-0-examples)

## License

Internal reference guide. Verify all rules in your own environment before enabling in production.

---

*Generated: December 2026 · For Google SecOps / YARA-L 2.0*