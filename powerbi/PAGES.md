# Report pages

Three pages, 1280 x 720. Year slicer (single select, default 2025) and size class slicer on every page, synced.
Colours: over budget `#257de0`, under budget `#f47230`, neutral grey for budget. No traffic-light colours: overspending is not always bad news.

## 1. Where did the year end up?

Message: *In 2025 municipalities spent 6.6% more than planned, but extra income more than covered it.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Card row | How big is the gap? | Cost Budget, Cost Actual, Cost Variance %, Result Effect, Municipalities | |
| Bar chart, sorted | Which tasks drive it? | Cost Variance | Task[Task], top 10 |
| Column chart | Is this year unusual? | Cost Variance % | Year[Year] (ignores the year slicer) |

## 2. What kind of cost?

Message: *Hired staff is the largest single driver: the actual is about three times the budget every year.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Bar chart, sorted | Which cost types miss? | Cost Variance | Cost Type[Cost Type] |
| Clustered columns | Does hired staff repeat? | Cost Budget, Cost Actual | Year[Year], filtered to Hired staff |
| Matrix | Where should a controller look? | Cost Budget, Cost Variance, Cost Variance % | Task[Policy Area] > Task[Task], columns: none |

## 3. Which misses repeat?

Message: *40% of the spending budget sat on lines that missed the same way three years in a row.*

| Visual | Question it answers | Measures | By |
|---|---|---|---|
| Card | How much of the budget repeats its miss? | Repeat Miss Share, Repeat Overspend Share | |
| Bar chart, sorted | Which areas repeat? | Repeat Miss Share | Comparable Area[Comparable Area] |
| Column chart | Do large cities plan better? | Repeat Miss Share, Cost Variance % | Municipality[Size Class] |

No municipality is ranked or named as "worst". A municipality slicer is allowed for look-up.
