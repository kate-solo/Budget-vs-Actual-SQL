# Report notes

**Checks**
- 12 of 12 measures match `expected.json` in all 6 filter contexts: 72 of 72 comparisons, run as real DAX queries. Details: `check_results.csv`.
- Negative control: with the Cost Type relationship switched off 54 of 72 comparisons fail; with the sign of Cost Variance flipped 24 fail. Both undone, 0 fail.
- No DAX draft needed a fix. No orphan keys in the 10 relationships.

**Differences from MODEL.md and PAGES.md**
- Four display columns were added for short chart labels: Task Short, Cost Type Short, Area Short and Size. No measure uses them.
- Page titles are shorter versions of the messages in PAGES.md; the numbers are the same.
- Dark background with small five-year trends on the figure tiles. Blue is over budget, orange is under, grey is budget, teal is the repeat miss share and the result effect.
- "About three times" on page 2: the ratio of actual to budget for hired staff is 2.9, 3.2, 3.7, 3.4 and 2.9 for 2021 to 2025.
- The repeat test needs three years of history. For 2021 and 2022 page 3 therefore shows Cost Variance by area and says so. Six measures in the folder "Display" of Line History switch the chart, its title and its labels; they are not in `expected.json`.

**Open it**
- `BudgetVsActual.pbip` is the project. Set the `DataFolder` parameter to your own `powerbi/data/` path (with a final backslash) and refresh.

**Not tested**
- Filters were tested by presetting each year and three size classes. A real click on a year button worked and moved to all pages; the size list was not clicked.
- Screen reader reading order, Power BI Service, mobile layout, and versions of Power BI Desktop other than 2.161.
