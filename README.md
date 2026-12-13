# YARA-L 2.0 Guide — Google SecOps Detection Rules (v1.2)

A comprehensive, practical guide for writing YARA-L 2.0 detection rules in Google SecOps.

**Version:** 1.2  
**Review date:** 13 December 2026

## Overview

This guide contains **34 chapters** covering the complete YARA-L 2.0 language, with:
- **19 rule drafts** (R01–R19) — progressive examples from single-event to multi-stage detections
- **22 searches** (S01–S22) — investigative queries for discovery and debugging
- **20 practice questions** — hands-on exercises with answer key
- **metrics.* deep-dive** — 175+ lines covering function anatomy, DNS/network examples, dimension tables, and skepticism
- **Rule operations & lifecycle** — rule scheduling, suppression, curated detections, tuning, false positives, after-detection response
- **Parsers & UDM mapping** — one raw log line to UDM field mapping
- **Entity context** — reference lists, data tables, risk scoring
- **AI-assisted authoring** — drafting rules with AI, validation checklist

## Contents

Chapter types: **Concept** = ideas/decisions · **Procedure** = steps to write · **Worked Example** = end-to-end walkthrough · **Case Study** = realistic scenario · **Reference** = look-up tables · **Practice** = exercises with answers.

| Part | Chapter | Topic | Type |
|------|---------|-------|------|
| **I · Foundations** | 01 | Start with a question — frame the detection before writing | Concept · Procedure |
| | 02 | Read the event before writing the rule — UDM fields, timestamps | Concept |
| **II · Rule sections** | 03 | `meta` — describe the rule (author, description, severity, ATT&CK) | Procedure |
| | 04 | `events` — filter, bind placeholders, join event roles | Procedure |
| | 05 | `re.*` — regex test, capture, capture_all, replace | Procedure |
| | 06 | Strings, arrays, maps — text cleaning, repeated fields, map lookups | Procedure |
| | 07 | `match` — grouping keys, time buckets (`by`), windows (`over`, `before`, `after`) | Procedure |
| | 08 | `outcome` — reuse values, calculate statistics, return evidence | Procedure |
| | 09 | `condition` — final test for detection (`#e >= 5`, etc.) | Procedure |
| | 10 | `options` — empty keys, duplicate suppression | Procedure |
| **III · Search operations** | 11 | Search — `dedup`, `order`, `limit`, `select`/`unselect` | Procedure |
| | 12 | Worked example — login failures to sorted table | Worked Example |
| **IV · Advanced detection patterns** | 13 | `metrics.*` — time bins, historical statistics | Procedure |
| | 14 | Thresholds and distinct counts | Concept · Procedure |
| | 15 | Join records on the right value | Procedure |
| | 16 | Require a strict event sequence | Procedure |
| | 17 | Detect an expected event that never appears | Procedure |
| | 18 | Lists, tables, and entity context | Concept · Procedure |
| | 19 | Cloud Storage case study | Case Study |
| **V · Searches, charts and history** | 20 | Searches, charts, and multiple stages | Procedure |
| | 21 | Use history or earlier detections | Procedure |
| **VI · Lifecycle** | 22 | Debug, test, and release | Procedure |
| **VII · Reference and practice** | 23 | YARA-L reference — common patterns and translations | Reference |
| | 24 | Practice and answer key | Practice |
| | 25 | Function index | Reference |
| | 26 | Sources and verification notes | Reference |
| **VIII · Rule Operations & Lifecycle** | 27 | Rule operations and lifecycle — scheduling, suppression, curated detections | Procedure |
| | 28 | Curated detections and exclusions — reviewing and managing Google detections | Reference |
| | 29 | Tuning and false positives — threshold tuning, allowlists, testing | Procedure |
| | 30 | After-detection response — alert state, case creation, SOAR playbooks | Procedure |
| | 31 | Parsers and UDM mapping — one raw log line to UDM field mapping | Procedure |
| | 32 | Entity context — reference lists, data tables, risk scoring | Procedure |
| | 33 | AI-assisted authoring — drafting rules with AI, validation checklist | Reference |
| | 34 | Cross-Platform Detection Scenarios — 10 patterns in YARA-L, CQL, and SPL | Reference |

## Quick Start

```bash
# View the guide
cat YARA-L.md

# Or open in your preferred markdown viewer
```

## Prerequisites

- Access to **Google SecOps** (formerly Chronicle)
- Understanding of **UDM** (Unified Data Model) field structure

## Related Resources

- [Google SecOps YARA-L Documentation](https://docs.cloud.google.com/chronicle/docs/yara-l/getting-started)
- [UDM Field List](https://docs.cloud.google.com/chronicle/docs/reference/udm-field-list)
- [YARA-L 2.0 Examples](https://docs.cloud.google.com/chronicle/docs/yara-l/yara-l-2-0-examples)

## Sister Repositories

This guide is part of a three-repo detection-language series:

| Repository | Language | Platform | Best for |
|------------|----------|----------|----------|
| [ajettesla/CQL](https://github.com/ajettesla/CQL) | CrowdStrike CQL | Falcon LogScale | Tag-filter queries, threat hunting, MITRE ATT&CK patterns |
| [ajettesla/Spl](https://github.com/ajettesla/Spl) | Splunk SPL/SPL2 | Splunk Enterprise/Cloud | Command classification, SPL2 pipelines, SOC detections |
| [ajettesla/yara-l-Guide](https://github.com/ajettesla/yara-l-Guide) | YARA-L 2.0 | Google SecOps | Detection rules, match/outcome/condition sections |

See the [Common Detection Patterns](YARA-L.md#common-detection-patterns) section in this guide for side-by-side CQL / SPL / YARA-L translations of the same detection logic.

## License

MIT — Use freely for learning, teaching, and reference.

---

*Generated: December 2026 · For Google SecOps / YARA-L 2.0*