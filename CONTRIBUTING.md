# Contributing to YARA-L Guide

This is a living reference. Contributions are welcome for:

- New detection patterns with working examples
- Corrections to YARA-L syntax or function references
- Additional MITRE ATT&CK technique mappings
- Improved explanations or clearer examples
- Cross-platform translations (CQL / SPL → YARA-L)

## Contribution requirements

1. Provide a reproducible example (tested against Google SecOps where possible)
2. Identify the product and version (Google SecOps / Chronicle, YARA-L 2.0)
3. Show expected output or behavior
4. Cite the official Google documentation supporting the claim

## Official documentation is the authority

Community examples are useful for learning patterns but must not override current product documentation. Every substantial example should include:

- Product and version (Google SecOps / Chronicle, YARA-L 2.0)
- Input example (using invented records or createEvents())
- Exact YARA-L rule (copy-pasteable)
- Expected result
- Why each section/function is used
- Performance note when relevant (window size, suppression, match keys)
- Official Google documentation reference

## How to contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes
4. Test your examples against Google SecOps
5. Commit your changes (`git commit -m "Add: ..."`)
6. Push to the branch (`git push origin feature/your-feature`)
7. Open a pull request

## Code of conduct

Please be respectful and constructive in all discussions. This is a community learning project.