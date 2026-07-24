# Contributing to AMZ Title Skill

Thank you for your interest in improving this skill. Before contributing, please read the guidelines below.

## Data sensitivity rules (mandatory)

This repository is a public open-source project. To protect all sellers and contributors:

- **Never commit real ASINs.** Use `B0EXAMPLE001` through `B0EXAMPLE999` for any examples.
- **Never commit real brand names.** Use `DemoBrand`, `AcmeBrand`, or similar placeholders.
- **Never commit real sales data** (orders, revenue, conversion rates from your Seller Central).
- **Never commit local file paths** (e.g., `D:\Downloads\...`). Use relative paths like `./examples/data/`.
- **Never commit keyword data from paid tools** (Seller Sprite, Helium 10, etc.) verbatim. Use mock data with realistic ranges.

If you accidentally commit sensitive data, open an issue immediately so it can be purged from git history.

## How to contribute

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Verify no sensitive data is present (run a grep for known ASIN patterns and brand names)
5. Commit with a clear message: `git commit -m "Add: [description]"`
6. Push to your fork: `git push origin feature/your-feature-name`
7. Open a Pull Request with a description of your changes

## Rule updates

Amazon title rules may change over time. If you discover a rule update:

1. Verify the change against the official Amazon Seller Central page
2. Update `SKILL.md` §2.2 with the new rule text and official URL
3. Bump the version in the frontmatter and §11 version history
4. Add a test case in `examples/results/` using desensitized data

## Style guide

- Markdown files: use sentence case for headings
- Python scripts: PEP 8, type hints encouraged
- Keep the 10-item compliance check list in sync with `SKILL.md` §7.1

## Testing

Before submitting a PR:

```bash
# Verify no sensitive data leaked
grep -rn "B0[A-Z0-9]\{9\}" . --include="*.md" --include="*.py" | grep -v "B0EXAMPLE"
# Should return no matches outside of B0EXAMPLE* placeholders

# Run scripts against mock data
python scripts/calc_weights.py
python scripts/extract_keyword_data.py
python scripts/read_reports.py
```

## Areas needing contributions

- [ ] Additional marketplace language support (DE/JP/FR)
- [ ] Category-specific rule variations
- [ ] Expanded banned word library
- [ ] Automated test suite
- [ ] Docker-based runner for CI
