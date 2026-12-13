# Source Register

**Review date:** 13 December 2026

This repository uses official Google Cloud documentation as the authority for syntax, function behavior, product support, and version compatibility. Community and independent sources are included as secondary explanations and practical examples.

## Official Google Cloud Documentation

### YARA-L 2.0

- [Get started with YARA-L](https://docs.cloud.google.com/chronicle/docs/yara-l/getting-started)
- [YARA-L 2.0 syntax reference](https://docs.cloud.google.com/chronicle/docs/yara-l/events-syntax)
- [Match section syntax](https://docs.cloud.google.com/chronicle/docs/yara-l/match-syntax)
- [Outcome section syntax](https://docs.cloud.google.com/chronicle/docs/yara-l/outcome-syntax)
- [Condition section syntax](https://docs.cloud.google.com/chronicle/docs/yara-l/condition-syntax)
- [Options section syntax](https://docs.cloud.google.com/chronicle/docs/yara-l/options-syntax)
- [Meta section syntax](https://docs.cloud.google.com/chronicle/docs/yara-l/meta-syntax)
- [YARA-L functions](https://docs.cloud.google.com/chronicle/docs/yara-l/functions)
- [re.* functions](https://docs.cloud.google.com/chronicle/docs/detection/yara-l-2-0-functions/re-regex)
- [Metrics functions](https://docs.cloud.google.com/chronicle/docs/detection/metrics-functions)

### Unified Data Model (UDM)

- [UDM field list](https://docs.cloud.google.com/chronicle/docs/reference/udm-field-list)
- [UDM usage guide](https://docs.cloud.google.com/chronicle/docs/unified-data-model/udm-usage)
- [Timestamp definitions](https://docs.cloud.google.com/chronicle/docs/detection/timestamp-definitions)

### Rules Lifecycle

- [Manage all rules](https://docs.cloud.google.com/chronicle/docs/detection/manage-all-rules)
- [Test rules](https://docs.cloud.google.com/chronicle/docs/detection/run-rule-historical-data)
- [Deploy rules](https://docs.cloud.google.com/chronicle/docs/detection/run-rule-live-data)
- [Rule scheduling](https://docs.cloud.google.com/chronicle/docs/detection/rule-execution-frequency)
- [Rule quotas](https://docs.cloud.google.com/chronicle/docs/detection/rule-quotas)

### Investigation & Dashboards

- [Statistics & aggregations](https://docs.cloud.google.com/chronicle/docs/investigation/statistics-aggregations-in-udm-search)
- [Select/unselect](https://docs.cloud.google.com/chronicle/docs/investigation/select-unselect)
- [Deduplication](https://docs.cloud.google.com/chronicle/docs/investigation/deduplication-yaral)
- [Search joins](https://docs.cloud.google.com/chronicle/docs/investigation/search-joins)
- [Data tables](https://docs.cloud.google.com/chronicle/docs/investigation/data-tables)
- [Multi-stage queries](https://docs.cloud.google.com/chronicle/docs/investigation/multi-stage-yaral)

## Google Cloud Documentation

- [Cloud Storage audit logging](https://docs.cloud.google.com/storage/docs/audit-logging)
- [GCP CloudAudit ingestion](https://docs.cloud.google.com/chronicle/docs/ingestion/default-parsers/gcp-cloudaudit)
- [IAM roles for Cloud Storage](https://docs.cloud.google.com/storage/docs/access-control/iam-roles)

## MITRE ATT&CK

- [MITRE ATT&CK Enterprise Matrix](https://attack.mitre.org/matrices/enterprise/)
- [MITRE ATT&CK for Cloud](https://attack.mitre.org/matrices/enterprise/cloud/)

## Community Resources

- [Chronicle community detection rules](https://github.com/chronicle/detection-rules)
- [Google Cloud Community](https://security.googlecloudcommunity.com/)

## Evidence Standard

Every substantial example in this guide includes:

- Product and version (Google SecOps / Chronicle, YARA-L 2.0)
- Input example (using invented records)
- Exact YARA-L rule (copy-pasteable)
- Expected result
- Why each section/function is used
- Performance note when relevant (window size, suppression, match keys)
- Official Google documentation reference

**Official documentation is the authority.** Community examples are useful for learning patterns but must not override current product documentation.