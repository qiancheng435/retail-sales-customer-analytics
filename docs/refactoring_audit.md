# Integrated baseline audit

PR 1 was integrated. Draft PR 2 at bcb9036 contained main and eight executed investigations, with 56 local tests passing. Re-executing SQL and advanced analysis preserved the baseline. The branch contained 107,823 Python bytes including tests, 16,226 SQL bytes, 718,700 notebook bytes and one 4,956,124-byte generated offline HTML. Its existing exact-path Linguist rule was retained.

| Existing implementation and issue | Consequence | Change and verification | Status |
|---|---|---|---|
| Earlier template runner already replaced in PR 2 | Reintroducing templates would lose edits | Preserve nbclient execution and compare checksums | Retained |
| Model implicit in SQL 02 | Fanout easy to miss | Demonstrate artificial pool inflation and reconcile actual joins in 03 | Checked |
| Calendar bridge omitted household interaction | Ambiguous interpretation of frequency | Average all six permutations and reconcile to cents | Checked |
| ISO week number in trial reconstruction | Year boundary collapsed 53 retail labels into 52 | Use recorded week and compare every total to production | Corrected before publication |
| Annual labels applied retrospectively | Misleading launch decisions | Compare annual, earlier and shorter histories plus stricter threshold | Descriptive only |
| Fixed rankings without uncertainty | Overconfident list choice | Conditional household bootstrap, frozen September lists | Limited to panel |
| README contained manual figures | Publication drift | Generate marked blocks from manifest and test changed inputs | Automated for headline blocks |
| Selling cells exclude unsold opportunities | Selection can persist after controls | Require inventory and randomization for pilots | Open data limitation |
| Static decision prose and Tableau snapshots | New periods require review | Preserve curated reasoning and published assets. Verify links and numeric contracts | Manual release gate |

## Prior published precision versus reconstruction

The prior column is a comparison reference only. Notebook checks and production calculations use the pinned source files. Differences are at publication precision.

| Metric | Previous | Recomputed | Difference | Reason | Status |
|---|---:|---:|---:|---|---|
| Purchase lines | 1,469,307 | 1,469,307 | 0 | Source inventory | Pass |
| Placement rows | 20,940,529 | 20,940,529 | 0 | Source inventory | Pass |
| Baskets | 155,848 | 155,848 | 0 | Validated IDs | Pass |
| Households | 2,469 | 2,469 | 0 | Observed buyers | Pass |
| Revenue | $4,596,039.58 | $4,596,039.58 | $0 | Cent sum | Pass |
| Basket value | $29.49 | $29.49 | $0 | Same checkouts | Pass |
| Monetary capture | 50.63% | 50.63% | 0 pp | Frozen top fifth | Pass |
| RFM capture | 46.56% | 46.56% | 0 pp | Same capacity | Pass |
| Absence precision | 23.11% | 23.11% | 0 pp | 90-day window | Pass |
| Reclassification | 51.74% | 51.74% | 0 pp | Qualified assignments | Pass |
| Matched contrast | +0.078 | +0.078 | 0 | Equal pair weights | Pass |

## Review boundaries

The source file checksums and original date conventions remain pinned. The quality and modeling scripts retain atypical observations and prevent coupon eligibility rows from duplicating events. The descriptive annual view remains separate from the SQL 09 launch snapshots and SQL 10 future outcomes. Python's model sensitivity and targeting implementations were retained and checked against the expanded notebooks. The packaging and screenshot utilities do not publish new workbooks during a build.

Use the [metric dictionary](metric_dictionary.md) for denominator contracts. To inspect integration checks separately after a build, run `python -m pytest tests/test_project.py::test_source tests/test_project.py::test_financials tests/test_project.py::test_contract tests/test_advanced.py::test_full_snapshots`. A checkout without the local database skips full-panel tests.
