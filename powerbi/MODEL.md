# Semantic model

Import mode. Load each file in `data/` as a table with the same name (`Parquet.Document(File.Contents(DataFolder & "Year.parquet"))`,
with `DataFolder` as a text parameter). All amounts are whole euros. Reserve transfers and the result of the year are already removed.

## Tables

| Table | Grain | Rows from |
|---|---|---|
| Year | one row per budget year, 2021-2025; `Year Start` is a date | dimension |
| Municipality | one row per municipality, with population size class | dimension |
| Comparable Area | 29 task areas that keep their meaning over the years | dimension |
| Task | one row per CBS task group; belongs to one Comparable Area | dimension |
| Cost Type | one row per side (cost or income) and economic type | dimension |
| Budget Lines | year x municipality x task x cost type | fact |
| Population | year x municipality, 1 January; only municipalities with both reports | fact |
| Line History | year x municipality x comparable area; spending only, window of that year and the two before | fact |

## Relationships (all single direction, dimension filters fact, one to many)

| One side | Many side |
|---|---|
| Year[Year] | Budget Lines[Year] |
| Year[Year] | Population[Year] |
| Year[Year] | Line History[Year] |
| Municipality[Municipality Code] | Budget Lines[Municipality Code] |
| Municipality[Municipality Code] | Population[Municipality Code] |
| Municipality[Municipality Code] | Line History[Municipality Code] |
| Comparable Area[Comparable Area] | Task[Comparable Area] |
| Comparable Area[Comparable Area] | Line History[Comparable Area] |
| Task[Task Key] | Budget Lines[Task Key] |
| Cost Type[Cost Type Key] | Budget Lines[Cost Type Key] |

Hide all key columns and the raw amount columns on the fact tables. Year is a label: do not summarise it.

## Measures

| Measure | Business meaning | DAX draft | Format |
|---|---|---|---|
| Cost Budget | What the councils planned to spend | `CALCULATE ( SUM ( 'Budget Lines'[Budget EUR] ), KEEPFILTERS ( 'Cost Type'[Side] = "cost" ) )` | `€#,0` |
| Cost Actual | What was spent | `CALCULATE ( SUM ( 'Budget Lines'[Actual EUR] ), KEEPFILTERS ( 'Cost Type'[Side] = "cost" ) )` | `€#,0` |
| Cost Variance | Spent minus planned; positive = overspend | `[Cost Actual] - [Cost Budget]` | `€#,0` |
| Cost Variance % | Overspend as a share of the plan | `DIVIDE ( [Cost Variance], [Cost Budget] )` | `0.0%` |
| Cost Variance per Resident | Overspend per inhabitant | `DIVIDE ( [Cost Variance], SUM ( Population[Population] ) )` | `€#,0` |
| Income Budget | Planned income | `CALCULATE ( SUM ( 'Budget Lines'[Budget EUR] ), KEEPFILTERS ( 'Cost Type'[Side] = "income" ) )` | `€#,0` |
| Income Actual | Income received | `CALCULATE ( SUM ( 'Budget Lines'[Actual EUR] ), KEEPFILTERS ( 'Cost Type'[Side] = "income" ) )` | `€#,0` |
| Income Variance | Received minus planned | `[Income Actual] - [Income Budget]` | `€#,0` |
| Result Effect | Effect on the municipal result; positive = favourable | `[Income Variance] - [Cost Variance]` | `€#,0` |
| Municipalities | Municipalities with both reports | `DISTINCTCOUNT ( Population[Municipality Code] )` | `#,0` |
| Repeat Miss Share | Share of the three-year budget on lines that missed by 5% or more in the same direction three years running | see below | `0%` |
| Repeat Overspend Share | Same, overspending only | see below | `0%` |

```dax
Repeat Miss Share =
IF (
    HASONEVALUE ( 'Year'[Year] ) && NOT ISFILTERED ( 'Cost Type' ) && NOT ISFILTERED ( Task ),
    DIVIDE (
        CALCULATE ( SUM ( 'Line History'[Budget 3Y EUR] ), 'Line History'[Is Repeat Miss] = TRUE () ),
        SUM ( 'Line History'[Budget 3Y EUR] )
    )
)

Repeat Overspend Share =
IF (
    HASONEVALUE ( 'Year'[Year] ) && NOT ISFILTERED ( 'Cost Type' ) && NOT ISFILTERED ( Task ),
    DIVIDE (
        CALCULATE (
            SUM ( 'Line History'[Budget 3Y EUR] ),
            'Line History'[Is Repeat Miss] = TRUE (),
            'Line History'[Direction] = 1
        ),
        SUM ( 'Line History'[Budget 3Y EUR] )
    )
)
```

The repeat measures are blank without a single year (the three-year windows overlap) and when Task or Cost Type is filtered (the history has no such detail).
2021 and 2022 have no complete window and stay blank.

## Check

`expected.json` holds the SQL value of every measure without filters and under five filters. Every DAX result must match within the stated tolerance.
In a filter with no income rows SQL gives `null`; DAX must give BLANK. A measure missing from a context is not defined there and must be BLANK.
The DAX drafts have not been executed yet.
