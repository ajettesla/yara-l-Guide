# Google SecOps SQL Reference and Study Guide

> **Taxonomy edition of "Learning Google SecOps SQL through log arrivals"** (updated 14 December 2026).
> Use it two ways: read Parts A to D in order to learn, then jump straight to a part when you need to look something up.

---

## 0. How this document is organised

| Part | Question it answers | Use it when |
|------|---------------------|-------------|
| **A. Orientation** | What does one output row mean? What do events and graph hold? What is the practice data? | You are starting out or lost |
| **B. Clause and function cards** | What is the syntax, what does it return, what goes wrong? | You know the task and need the form |
| **C. Decision tables** | WHERE, HAVING or QUALIFY? Which join? Which count? | You must choose between similar options |
| **D. Recipes** | A complete working report | You need a result you can run |
| **E. Pitfalls and errors** | Why did I get this message or this number? | A query fails or looks wrong |
| **F. Practice** | Can I do it without looking? | You want to test yourself |
| **G. Lookup tables** | Task to syntax, function index, all 95 reserved words | You need a fast answer |

---

## Conventions

- **Live examples** read the SecOps tables (`events` or `graph`). In Google SecOps Search, select **SQL** and a time range first.
- **Sample examples** read the six-row practice data from section **A3**. Put that block directly above the example and run both as one statement.
- A term followed by square brackets, such as `alias` [short name for this query], gets a plain-English definition.
- **(verify)** marks syntax I could not confirm. Test it in your tenant before relying on it.
- Every example comes from your guide. I reorganised the material and added lookup tables, but I did not run any query. Expected results are the ones your guide states for the invented practice rows.

---

## Part A. Orientation

### A1. The question that picks the clauses

> **Finish this sentence before writing a query:**  
> **I want one output row for each ___ .**

| One output row stands for | Start with | Example task |
|---------------------------|------------|--------------|
| One event | `SELECT` and `WHERE` | List login events |
| One group, such as a log type | `GROUP BY` | Count events per log type |
| One event that also needs a value from a neighbouring event | `OVER` (a window function) | Gap to the previous arrival |
| One expected source, even when it has no events | An expected list, then `LEFT JOIN` | Find a silent source |

> If Windows sends three events, you can display all three, count them, or measure the time between them. All three questions start with the same rows. Only what one output row represents changes.

---

### A2. The data model

- **A table** contains rows and columns. One row in `events` is one UDM event [security event in Google's common format].
- **A field** holds a value about the event. A dot goes one level deeper. In `metadata.ingested_timestamp.seconds`, start at `metadata`, open the arrival timestamp [recorded time], and read its whole-second value.
- **An event** describes activity, such as a login. **An entity** [a user, device or other object SecOps tracks] describes something involved in activity. A **graph record** can describe an asset, its properties and its relationships. Google calls this **Entity Context** in Search. These notes call it the **entity graph**.

| Question | Start from | Fields to inspect |
|----------|------------|-------------------|
| When did a login arrive? | `FROM events AS e` | `e.metadata.ingested_timestamp.seconds`, `e.metadata.log_type` |
| Which asset does this graph record describe? | `FROM graph AS g` | `g.metadata.entity_type`, `g.entity.hostname`, `g.metadata.product_entity_id` |
| Which labels did the related event carry? | `FROM graph AS g` | `g.metadata.event_metadata.base_labels.log_types` |

#### Two timestamps, two meanings

| Field | What it records | Use it for |
|-------|----------------|------------|
| `metadata.ingested_timestamp` | When SecOps received the log | Arrival gaps, arrival hours |
| `metadata.event_timestamp` | When the event happened | Occurrence time, and ingestion delay (arrival minus event) |

> A **UDM event ID** identifies an event. Its sort order does not give the arrival order within one second, so use it only as a tie-breaker.

> **Why "Unrecognized name: graph" appears.** SQL resolves [looks up] the first name of a field path in the current query block. With only `FROM events`, there is no `graph` table in that block. Writing `FROM graph AS g` makes `g` the name of the graph row. Adding `AS graph` to the events table would only rename event rows and leave their fields unchanged.

---

### A3. The six practice events

Copy this block once for each example marked **Sample**. A **CTE** [common table expression, a named query result used in one statement] starts with `WITH`. Each `SELECT` supplies a row, and `UNION ALL` stacks the rows, keeping every one.

```sql
WITH sample AS (
  SELECT 'C1' AS event_id, 'Cloudflare' AS log_type, 100 AS arrival_sec
  UNION ALL SELECT 'W1', 'Windows',    101
  UNION ALL SELECT 'C2', 'Cloudflare', 104
  UNION ALL SELECT 'C3', 'Cloudflare', 104
  UNION ALL SELECT 'W2', 'Windows',    110
  UNION ALL SELECT 'C4', 'Cloudflare', 114
)
```

To display the rows, finish the block with:
```sql
SELECT * FROM sample ORDER BY arrival_sec, event_id;
```

| event_id | log_type | arrival_sec |
|----------|----------|-------------|
| C1 | Cloudflare | 100 |
| W1 | Windows | 101 |
| C2 | Cloudflare | 104 |
| C3 | Cloudflare | 104 |
| W2 | Windows | 110 |
| C4 | Cloudflare | 114 |

> Cloudflare has 4 events and Windows has 2. Cloudflare has two events at second 104.

---

## Part B. Clause and Function Cards

Each card has the same shape: **what it does**, **syntax**, **a worked example with its result**, and **what to watch out for**.

---

### B1. `SELECT`, `FROM`, `AS`, `ORDER BY`, `LIMIT`

| Part | Plain English |
|------|---------------|
| `FROM events` | Choose the input table. |
| `SELECT` | Choose which fields or calculations to display, separated by commas. |
| `AS` | Give a field or result an alias. |
| `WHERE` | Keep rows that pass a condition. |
| `ORDER BY` | Sort the displayed rows. SQL sorts by the first field, then uses the second to break ties. |
| `ASC` / `DESC` | Ascending [smallest first] or descending [largest first]. `ASC` is the default. |
| `LIMIT` | Set the maximum number of output rows. `ORDER BY` decides which rows come first. |

**Live example.** Show up to 20 events, earliest arrival first.

```sql
SELECT
  metadata.log_type AS log_type,
  metadata.id AS event_id,
  metadata.ingested_timestamp.seconds AS arrival_sec
FROM events
WHERE metadata.ingested_timestamp.seconds IS NOT NULL
ORDER BY arrival_sec ASC, event_id ASC
LIMIT 20;
```

**Watch out.** Without `ORDER BY`, `LIMIT` returns an unspecified set of rows. Add a tie-breaker field so repeated runs give the same order.

---

### B2. `DISTINCT`

**What it does.** Shows each different combination of the selected values once.

```sql
SELECT DISTINCT log_type FROM sample ORDER BY log_type;
```

**Result.** Two rows: `Cloudflare` and `Windows`.

**Watch out.** Adding `event_id` to that `SELECT` gives six different pairs, so `DISTINCT` removes nothing. `DISTINCT` applies to the whole selected row, not to one column.

---

### B3. `WHERE`: filter one row at a time

| Condition after `WHERE` | Meaning on the sample |
|-------------------------|-----------------------|
| `arrival_sec >= 110` | W2 and C4 pass. Other comparison signs: `=`, `!=`, `<`, `<=`, `>`. |
| `log_type IN ('Windows', 'Cloudflare')` | Either listed value passes. |
| `log_type LIKE 'Cloud%'` | Text starts with `Cloud`. `%` matches zero or more characters. An underscore matches exactly one. |
| `log_type = 'Windows' OR arrival_sec > 110` | W1, W2 and C4 pass. |
| `NOT (arrival_sec BETWEEN 101 AND 110)` | C1 and C4 pass. |
| `arrival_sec IS NULL` | Keeps rows with a missing arrival second. Use `IS NOT NULL` to keep recorded values, including zero. |

**Watch out.**
- Quotes mark text values. SQL keywords are case-insensitive, but text comparisons are ordinarily case-sensitive.
- `NULL` means missing or unknown. A `WHERE` condition keeps only rows where the test is true, so a `NULL` comparison drops the row.

---

### B4. `GROUP BY`, `HAVING` and the aggregate functions

**What it does.** `GROUP BY` makes one group per different value. Aggregate functions [functions that combine values from several rows] then summarise each group. `HAVING` filters the finished groups.

```sql
SELECT log_type, COUNT(*) AS event_count
FROM sample
GROUP BY log_type
HAVING COUNT(*) >= 3
ORDER BY event_count DESC;
```

**Result.** `Cloudflare (4)`. `Windows` has 2, so `HAVING` drops it.

| Aggregate | Meaning |
|-----------|---------|
| `COUNT(*)` | Number of input rows, including rows with missing fields. |
| `COUNT(field)` | Rows where the field has a value. |
| `COUNT(DISTINCT field)` | Different recorded values. Duplicate IDs count once. |
| `COUNTIF(test)` | Rows passing the test. `COUNTIF(arrival_sec = 104)` counts the two rows at second 104. |
| `MIN` / `MAX` | Earliest and latest recorded values. |
| `SUM` / `AVG` | Sum of recorded values. `AVG` divides the sum by the count of recorded values. Zero contributes to both. |

**Count inside a group without dropping events.**

```sql
SELECT log_type,
       COUNT(*) AS total,
       COUNTIF(arrival_sec = 104) AS at_104
FROM sample
GROUP BY log_type;
```

**Result.** Cloudflare (4 total, 2 at second 104) and Windows (2 total, 0 at second 104). Putting the condition in `WHERE` would remove Windows before the groups were made.

---

### B5. Expressions: `CASE`, `IF`, `COALESCE`, `CAST`, `EXTRACT`, `REGEXP_CONTAINS`

| Expression | Use | Example |
|------------|-----|---------|
| `CASE WHEN ... THEN ... ELSE ... END` | Label a value. Conditions are checked top to bottom and the first true one wins. | See below |
| `IF(test, a, b)` | Return one of two values. | `IF(arrival_sec = 104, 'yes', 'no')` |
| `COALESCE(a, b)` | First available (non-NULL) value. | `COALESCE(o.n, 0)` shows 0 for a missing count |
| `CAST(x AS type)` | Convert a value. | `CAST(42 AS STRING)` |
| `EXTRACT(part FROM time)` | Read one part of a time. | `EXTRACT(HOUR FROM arrival_hour AT TIME ZONE 'UTC')` |
| `REGEXP_CONTAINS(text, pattern)` | Match text against a pattern. | `REGEXP_CONTAINS(log_type, r'(?i)^win')` |

**Label a gap.** This needs the `gaps` block from recipe D1.

```sql
SELECT event_id, gap_sec,
  CASE
    WHEN gap_sec IS NULL THEN 'first observed event'
    WHEN gap_sec = 0 THEN 'same recorded second'
    WHEN gap_sec >= 10 THEN 'at least ten seconds'
    ELSE 'under ten seconds'
  END AS gap_label
FROM gaps
ORDER BY event_id;
```

**Watch out.** Without `ELSE`, rows that match no condition return `NULL`.

---

### B6. `WITH`: name an intermediate result

**What it does.** A CTE gives a query result a name you can read later in the same statement. Chain several by separating them with commas, and each can read the ones before it.

```sql
WITH a AS (SELECT 1 AS n)
SELECT n FROM a;
```

**Check an intermediate result.** Keep `WITH gaps AS (...)` and replace everything after its closing parenthesis with:

```sql
SELECT log_type, event_id, gap_sec FROM gaps ORDER BY log_type, gap_sec, event_id;
```

**Watch out.** A name created by `SELECT` is available to `ORDER BY`, but you cannot filter it with `WHERE` in the same block. Put the calculation in a CTE and filter in the next block.

---

### B7. `LAG`, `LEAD`, `OVER` and `PARTITION BY`

**What it does.** A **window function** [a calculation across related rows that keeps every row] looks at neighbouring rows. `OVER` supplies the grouping and ordering. `PARTITION BY` makes a partition [group of rows used together for a calculation]. `ORDER BY` inside `OVER` orders the rows within each partition.

```sql
SELECT
  event_id, log_type, arrival_sec,
  LAG(arrival_sec) OVER (
    PARTITION BY log_type
    ORDER BY arrival_sec, event_id
  ) AS previous_sec
FROM sample
ORDER BY arrival_sec, event_id;
```

| event_id | log_type | arrival_sec | previous_sec | Gap if you subtract |
|----------|----------|-------------|--------------|---------------------|
| C1       | Cloudflare | 100         | NULL         | NULL                |
| W1       | Windows    | 101         | NULL         | NULL                |
| C2       | Cloudflare | 104         | 100          | 4                   |
| C3       | Cloudflare | 104         | 104          | 0                   |
| W2       | Windows    | 110         | 101          | 9                   |
| C4       | Cloudflare | 114         | 104          | 10                  |

Read the C2 row. `PARTITION BY` isolates Cloudflare. `ORDER BY` inside `OVER` puts those events in order. `LAG` reads the previous row's second, 100. The final `ORDER BY` only controls how you see the output.

**Variations**

| Change | Effect |
|--------|--------|
| Remove `PARTITION BY` | The previous event for C2 becomes W1, so the gap is 3 seconds. Wrong for a per-source report. |
| Use `GROUP BY log_type` first | Only two rows remain and the individual arrival seconds are lost. `PARTITION BY` keeps all six events. |
| `LAG(arrival_sec, 2)` | Looks two rows back. |
| `LEAD(arrival_sec)` | Looks one row ahead with the same `OVER` instructions. |

`LAG` defaults to one row back and returns `NULL` if that row is missing.

---

### B8. `ROW_NUMBER`, `RANK` and `QUALIFY`

**What it does.** `ROW_NUMBER` numbers rows 1, 2, 3 within each partition. `QUALIFY` keeps rows based on a window calculation, after the calculation has run.

**Live.** Largest gap per log type. Keep the gaps block from recipe D1 and replace its final `SELECT` with this:

```sql
SELECT log_type, event_id, gap_sec
FROM gaps
WHERE gap_sec IS NOT NULL
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY log_type
  ORDER BY gap_sec DESC, event_id
) = 1
ORDER BY log_type;
```

**Sample answer.** C4 with 10 seconds, and W2 with 9 seconds.

**Ties.** To keep every tied row, use `RANK()` and order inside `OVER` by `gap_sec DESC` alone. Adding the event ID to that ordering would break the tie.

---

### B9. `CUME_DIST`: percentiles such as P95

**What it does.** P95 [95th percentile] here means the smallest observed value that covers at least 95% of the samples. Sort the values from smallest to largest. `CUME_DIST()` gives, for each value, the number of rows at or below it divided by the number of rows in its group. Tied values get the same share. `MIN` then picks the first value whose share reaches 0.95.

**Worked example.** Imagine 20 measured gaps: eighteen are 0 seconds, one is 60 seconds, one is 900 seconds.

| Gap | Samples with this value | Samples up to this value | CUME_DIST |
|-----|------------------------|--------------------------|-----------|
| 0 s | 18 | 18 | 0.90 |
| 60 s | 1 | 19 | 0.95 |
| 900 s | 1 | 20 | 1.00 |

P95 is **60 seconds**. The maximum is 900 seconds and the average is (60 + 900) / 20 = 48 seconds. The 18 zeros matter: if you remove them, the remaining two gaps have a P95 of 900 seconds.

**Watch out.** With fewer than 20 samples this method always picks the maximum. Filter before `CUME_DIST` so the count and the percentile refer to the same rows. Full queries are in recipes D9 and D10.

---

### B10. Joins

**What it does.** A **join** [operation that matches rows from two inputs] combines rows from both sides when the report needs information from each. `ON` gives the match condition.

**Sample.** Cloudflare, Windows and VPN are expected, but only the first two appear in the practice data. Start from the expected list so VPN becomes visible.

```sql
, expected AS (
  SELECT 'Cloudflare' AS log_type
  UNION ALL SELECT 'Windows'
  UNION ALL SELECT 'VPN'
),
observed AS (
  SELECT log_type, COUNT(*) AS n
  FROM sample
  GROUP BY log_type
)
SELECT e.log_type, COALESCE(o.n, 0) AS event_count
FROM expected AS e
LEFT JOIN observed AS o ON e.log_type = o.log_type
ORDER BY e.log_type;
```

**Result.** Cloudflare 4, VPN 0, Windows 2. `LEFT JOIN` keeps every expected row. VPN has no match, so `COALESCE` shows 0. To return only missing sources, add `WHERE o.log_type IS NULL` before `ORDER BY`.

| Form | What it returns in this example |
|------|---------------------------------|
| `INNER JOIN ... ON ...` | Only matching types: Cloudflare and Windows. |
| `LEFT [OUTER] JOIN` | Every expected type plus any matching count. `OUTER` is optional. |
| `RIGHT JOIN` | Every row from observed, plus matches. |
| `FULL OUTER JOIN` | Unmatched rows from both sides, plus matches. |
| `JOIN ... USING (log_type)` | Matches columns with the same name on both sides. |
| `CROSS JOIN` | Every pair of inputs. Three expected rows by two observed rows gives six output rows. |

**Watch out.** If two rows on the left match three on the right, that key produces six output rows. Group the observed events into one count per key before joining to avoid multiplying event counts.

---

### B11. Set operations

| Form | What it returns |
|------|-----------------|
| `UNION ALL` | Stacks results with compatible columns and keeps duplicates. |
| `UNION DISTINCT` | Stacks results and removes duplicate output rows. |
| `INTERSECT DISTINCT` | Rows present on both sides. |
| `EXCEPT DISTINCT` | Rows present only on the left. |

```sql
SELECT log_type FROM expected EXCEPT DISTINCT SELECT log_type FROM observed
```
returns `VPN`. Compare lists using the same selected columns on both sides.

---

### B12. `UNNEST` and repeated fields

**What it does.** An **array** [list of values inside a field] can hold several values. `UNNEST` turns the list into rows. One event can contribute to several groups.

```sql
SELECT ip, COUNT(DISTINCT e.metadata.id) AS event_count
FROM events AS e
CROSS JOIN UNNEST(e.principal.ip) AS ip
GROUP BY ip
ORDER BY event_count DESC, ip
LIMIT 20;
```

**Membership test.** To keep one row per event while checking whether a list contains a value:

```sql
WHERE '192.0.2.10' IN UNNEST(principal.ip)
```

That IP is an example. Use a value present in your own data.

**Watch out.** After `UNNEST` an event appears once per list element, so count with `COUNT(DISTINCT event id)` when you mean events.

---

### B13. Time functions

| Function | Use |
|----------|-----|
| `TIMESTAMP_SECONDS(s)` | Turn a whole-second value into a timestamp. |
| `TIMESTAMP_TRUNC(ts, HOUR, 'UTC')` | Round a timestamp down to the start of the hour. |
| `EXTRACT(HOUR FROM ts AT TIME ZONE 'UTC')` | Read one part of a time. |
| `TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 5 MINUTE)` | Subtract a duration of five minutes. |

**Live.** Count logins by arrival hour and log type. Each output row represents one observed hour and log type. Use `event_timestamp` instead for the hour the event occurred.

```sql
SELECT
  TIMESTAMP_TRUNC(TIMESTAMP_SECONDS(metadata.ingested_timestamp.seconds),
                 HOUR, 'UTC') AS arrival_hour,
  metadata.log_type AS log_type,
  COUNT(*) AS logins
FROM events
WHERE metadata.event_type = 'USER_LOGIN'
  AND metadata.ingested_timestamp.seconds IS NOT NULL
GROUP BY arrival_hour, log_type
ORDER BY arrival_hour, log_type;
```

---

### B14. Pipe SQL

**What it does.** A **pipe** [the `|>` operator] sends the output of one step to the next, so you read the query top to bottom. If you use Splunk, the direction feels familiar. These operations use GoogleSQL spelling.

```sql
FROM events
|> WHERE metadata.event_type = 'USER_LOGIN'
|> AGGREGATE COUNT(*) AS login_count
   GROUP BY metadata.log_type AS log_type
|> WHERE login_count >= 3
|> ORDER BY login_count DESC, log_type
|> LIMIT 20;
```

The first `WHERE` sees events. The second `WHERE` sees counts because it comes after `AGGREGATE`. Standard SQL does the same with `WHERE` for events and `HAVING` for the counts. In pipe SQL, `EXTEND` adds a calculated column, `SELECT` chooses columns and `AGGREGATE` builds summary rows. (verify the exact `AGGREGATE` and `GROUP BY` spelling against Google's pipe operator page.)

---

## Part C. Decision tables

### C1. `WHERE`, `HAVING` or `QUALIFY`?

| Question | Where the filter belongs | Effect on the sample |
|----------|--------------------------|----------------------|
| Which individual gaps were at least 10 seconds? | `WHERE gap_sec >= 10` in the query reading gaps | Keeps only the 10-second gap. |
| Which types had any gap of at least 10 seconds, and what is their overall average? | `HAVING MAX(gap_sec) >= 10` after `GROUP BY` | Keeps Cloudflare with its average of 4.67, including its short gaps. |
| Which event had the largest gap in each type? | `QUALIFY` after calculating a row number | Keeps the event ranked first within each type. |

---

### C2. Reading order of one query block

Read a query in this order, not top to bottom:

1. `FROM` and any `JOIN`
2. `WHERE`
3. `GROUP BY` and its calculations
4. `HAVING`
5. Window calculations (`OVER`)
6. `QUALIFY`
7. `DISTINCT`
8. Final `ORDER BY`
9. `LIMIT`

> `SELECT` at the top only says what to return. A name created in `SELECT` can be used in `ORDER BY`, but not in `WHERE` of the same block.

---

### C3. Which join?

| You need | Use |
|----------|-----|
| Only rows that match on both sides | `INNER JOIN` |
| Every row from the expected list, plus matches | `LEFT JOIN` from the expected list |
| Only the expected items that have no match | `LEFT JOIN` from the expected list, then `WHERE right_side.key IS NULL` |
| Whether a value exists, without multiplying rows | `WHERE x IN (SELECT ...)` or `EXISTS` |
| Everything from both sides | `FULL OUTER JOIN` |
| Every pairing | `CROSS JOIN` |

---

### C4. Which count?

| You want | Use |
|----------|-----|
| Number of rows | `COUNT(*)` |
| Rows where a field has a value | `COUNT(field)` |
| Different values | `COUNT(DISTINCT field)` |
| Rows passing a test, inside a group | `COUNTIF(test)` |
| Gaps behind an average | `COUNT(gap_sec)` |

---

### C5. Gap or delay?

| Measure | Formula | Answers |
|---------|---------|---------|
| **Gap** | This arrival minus the previous arrival (`LAG`) | How long was the pause between arrivals? |
| **Delay** | Arrival time minus event time on the same row | How long did one event take to reach SecOps? |

Both use seconds, but they measure different parts of the timeline.

| Event | Event second | Arrival second | Delay | Gap |
|-------|--------------|----------------|-------|-----|
| A     | 90           | 100            | 10    | NULL |
| B     | 103          | 104            | 1     | 4   |
| C     | 105          | 104            | -1    | 0   |
| D     | 110          | 114            | 4     | 10  |

C has a **negative delay** because its recorded event time is later than its arrival time. Check source clocks, time zones and the raw timestamp chosen by the parser [software that reads the original log into fields]. The signed value alone cannot identify the cause.

A delay of 1 second for a very short transfer: whole-second fields round across a boundary. Add the nanos fields (B8).

---

## Part D. Recipes

Each recipe says what one output row represents, so you can check that the grain is what you want.

---

### D1. Arrival-gap report per log type

**One row per log type.** How many events, IDs and usable gaps stand behind each average?

```sql
WITH gaps AS (
  SELECT
    metadata.log_type AS log_type,
    metadata.id AS event_id,
    metadata.ingested_timestamp.seconds
      - LAG(metadata.ingested_timestamp.seconds) OVER (
          PARTITION BY metadata.log_type
          ORDER BY metadata.ingested_timestamp.seconds, metadata.id
        ) AS gap_sec
  FROM events
  WHERE metadata.ingested_timestamp.seconds IS NOT NULL
)
SELECT
  log_type,
  COUNT(*) AS event_count,
  COUNT(DISTINCT event_id) AS unique_event_ids,
  COUNT(gap_sec) AS gaps_used_for_avg,
  MIN(gap_sec) AS min_gap_sec,
  MAX(gap_sec) AS max_gap_sec,
  AVG(gap_sec) AS avg_gap_sec
FROM gaps
GROUP BY log_type
ORDER BY log_type;
```

**Expected on the practice data**

| log_type | Events | Different IDs | Gaps used | Minimum | Maximum | Average seconds |
|----------|--------|---------------|-----------|---------|---------|-----------------|
| Cloudflare | 4 | 4 | 3 | 0 | 10 | 4.67 (rounded) |
| Windows | 2 | 2 | 1 | 9 | 9 | 9 |

**How to read it.** For Cloudflare the average is (4 + 0 + 10) / 3. The first event in each group has no earlier event, so a log type with one event has zero usable gaps and a `NULL` average. A type with no rows produces no group. `COUNT(DISTINCT event_id)` describes the input; it does not remove duplicate rows from the gap calculation.

---

### D2. Largest gap per log type

Use the gaps block from D1 with the `QUALIFY` query in B8. One row per log type.

---

### D3. Find missing sources

Use the expected list and `LEFT JOIN` from B10. One row per expected source. Add `WHERE o.log_type IS NULL` to return only the silent ones.

---

### D4. Events per principal IP

See B12. One row per IP. One event can appear under several IPs.

---

### D5. Logins by arrival hour

See B13. One row per hour and log type.

---

### D6. Gaps by graph label

**One row per label.** Graph records carry a list of log-type labels. Keep a row for each recorded label, then sort the arrival seconds within each label before measuring gaps.

```sql
WITH arrivals AS (
  SELECT
    label AS log_type,
    g.metadata.event_metadata.id AS event_id,
    g.metadata.event_metadata.ingested_timestamp.seconds AS arrival_sec
  FROM graph AS g
  CROSS JOIN UNNEST(g.metadata.event_metadata.base_labels.log_types) AS label
  WHERE g.metadata.event_metadata.ingested_timestamp.seconds IS NOT NULL
    AND label != ''
),
gaps AS (
  SELECT log_type, event_id,
    arrival_sec - LAG(arrival_sec) OVER (
      PARTITION BY log_type ORDER BY arrival_sec, event_id
    ) AS gap_sec
  FROM arrivals
)
SELECT log_type,
  COUNT(*) AS label_rows,
  COUNT(DISTINCT event_id) AS distinct_recorded_event_ids,
  COUNT(gap_sec) AS gap_samples,
  AVG(gap_sec) / 60.0 AS avg_gap_min,
  MAX(gap_sec) / 60.0 AS max_gap_min
FROM gaps
GROUP BY log_type
ORDER BY log_type;
```

**Watch out.** One graph row with labels A and B contributes once to A and once to B. An empty list contributes no rows. Two graph rows with the same event ID and label can add a zero-second gap; the distinct ID count helps spot this, though a missing ID can also lower it. For one observation per event ID and label, filter out missing IDs and select distinct label, event ID and arrival second in `arrivals` before `LAG`, after checking that each ID has a consistent arrival time. For a report about event arrivals alone, use D1.

---

### D7. Event-to-asset join without counting a login twice

**One row per principal hostname.** How many login events have a principal hostname that appears in the asset graph? Reduce the graph to one row per hostname first, then join.

```sql
WITH assets AS (
  SELECT DISTINCT g.entity.hostname AS hostname
  FROM graph AS g
  WHERE g.metadata.entity_type = 'ASSET'
    AND g.entity.hostname IS NOT NULL
    AND g.entity.hostname != ''
),
logins AS (
  SELECT e.principal.hostname AS hostname
  FROM events AS e
  WHERE e.metadata.event_type = 'USER_LOGIN'
    AND e.principal.hostname IS NOT NULL
    AND e.principal.hostname != ''
)
SELECT l.hostname,
  COUNT(*) AS login_rows,
  COUNT(a.hostname) AS matched_login_rows
FROM logins AS l
LEFT JOIN assets AS a ON l.hostname = a.hostname
GROUP BY l.hostname
ORDER BY login_rows DESC, l.hostname;
```

**Check the arithmetic.** Assume the login rows are A, A, B and the graph has A, A. Joining raw rows makes four A matches. `DISTINCT` reduces the graph side to A. The query then gives A two logins and two matches, and B one login and zero matches. `COUNT(*)` includes the unmatched B row; `COUNT(a.hostname)` skips its missing right-hand value.

**Membership version.** If you need only events with a match, use `IN`.

```sql
SELECT e.metadata.id AS event_id, e.principal.hostname AS hostname
FROM events AS e
WHERE e.metadata.event_type = 'USER_LOGIN'
  AND e.principal.hostname != ''
  AND e.principal.hostname IN (
    SELECT g.entity.hostname
    FROM graph AS g
    WHERE g.metadata.entity_type = 'ASSET'
  );
```

**Watch out.** A matching hostname proves only that the same text appeared in both inputs. Separate devices can reuse names, and one host can appear as a short name and as a full domain name. For historical ownership, check the asset identity and the graph version's valid time interval against the event time.

---

### D8. Ingestion delay per event

**One row per event.** Inspect individual events and keep the original times for investigation.

```sql
SELECT
  metadata.log_type AS log_type,
  metadata.id AS event_id,
  TIMESTAMP_SECONDS(metadata.event_timestamp.seconds) AS event_time,
  TIMESTAMP_SECONDS(metadata.ingested_timestamp.seconds) AS arrival_time,
  metadata.ingested_timestamp.seconds
    - metadata.event_timestamp.seconds AS delay_sec
FROM events
WHERE metadata.event_timestamp.seconds IS NOT NULL
  AND metadata.ingested_timestamp.seconds IS NOT NULL
ORDER BY delay_sec ASC
LIMIT 50;
```

**Precision.** The query compares whole-second fields. A record that crosses a second boundary can show 1 second for a very short delay. When both timestamps have fractional seconds, replace the subtraction with this. `COALESCE` treats a missing fractional part as zero.

```sql
(metadata.ingested_timestamp.seconds - metadata.event_timestamp.seconds)
+ (COALESCE(metadata.ingested_timestamp.nanos, 0)
   - COALESCE(metadata.event_timestamp.nanos, 0)) / 1000000000.0 AS delay_sec
```

Example: 100.900 to 101.100 gives 0.200 seconds with the fractional fields and 1 second with whole seconds. When comparing with Splunk, use matching hosts, sources and time ranges, and state the time precision of each system. Arrival at SecOps and availability in Search are distinct milestones.

---

### D9. P95 of arrival gaps

**One row per log type, gaps in minutes.** Change the log-type filter to suit your source, or use `metadata.log_type IN ('A', 'B')` to run it for two sources.

```sql
WITH gaps AS (
  SELECT metadata.log_type AS log_type,
    metadata.ingested_timestamp.seconds
      - LAG(metadata.ingested_timestamp.seconds) OVER (
          PARTITION BY metadata.log_type
          ORDER BY metadata.ingested_timestamp.seconds, metadata.id
        ) AS gap_sec
  FROM events
  WHERE metadata.log_type = 'WORKSPACE_ACTIVITY'
    AND metadata.ingested_timestamp.seconds IS NOT NULL
),
ranked AS (
  SELECT log_type, gap_sec,
    CUME_DIST() OVER (
      PARTITION BY log_type, (gap_sec IS NULL)
      ORDER BY gap_sec
    ) AS share_at_or_below
  FROM gaps
)
SELECT log_type,
  COUNT(*) AS event_count,
  COUNT(gap_sec) AS gap_sample_count,
  MIN(gap_sec) / 60.0 AS min_gap_min,
  AVG(gap_sec) / 60.0 AS avg_gap_min,
  MIN(CASE WHEN share_at_or_below >= 0.95 THEN gap_sec END)
    / 60.0 AS p95_gap_min,
  MAX(gap_sec) / 60.0 AS max_gap_min
FROM ranked
GROUP BY log_type
ORDER BY log_type;
```

**Why two orderings.** `LAG` orders events by arrival time. `CUME_DIST` orders the resulting gaps by size. The second partition key separates missing gaps, so the first event stays in `event_count` and has no effect on P95. A group with one event reports zero gap samples and a `NULL` P95.

---

### D10. P95 of ingestion delay

**One row per log type, delay in seconds.**

```sql
WITH delays AS (
  SELECT metadata.log_type AS log_type,
    metadata.ingested_timestamp.seconds
      - metadata.event_timestamp.seconds AS delay_sec
  FROM events
  WHERE metadata.event_timestamp.seconds IS NOT NULL
    AND metadata.ingested_timestamp.seconds IS NOT NULL
),
ranked AS (
  SELECT log_type, delay_sec,
    CUME_DIST() OVER (
      PARTITION BY log_type ORDER BY delay_sec
    ) AS share_at_or_below
  FROM delays
)
SELECT log_type,
  COUNT(*) AS delay_samples,
  COUNTIF(delay_sec < 0) AS negative_samples,
  MIN(delay_sec) AS min_sec,
  AVG(delay_sec) AS avg_sec,
  MIN(CASE WHEN share_at_or_below >= 0.95 THEN delay_sec END) AS p95_sec,
  MAX(delay_sec) AS max_sec
FROM ranked
GROUP BY log_type
ORDER BY log_type;
```

Every input row has two timestamps, so the first row can supply a delay too. For the four events in C5 the result is 4 samples, 1 negative, minimum -1, average 3.5, P95 10 and maximum 10 seconds. To keep only groups with at least 100 samples, add `HAVING COUNT(*) >= 100` after `GROUP BY`.

---

## Part E. Pitfalls and error messages

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Unrecognized name: graph | The query block has only `FROM events`, so no `graph` table exists in it | Write `FROM graph AS g` and read fields through `g` (see A2) |
| Gaps for Windows and Cloudflare look mixed together | `PARTITION BY log_type` is missing in the `LAG` window | Add `PARTITION BY` (see B7) |
| A group vanished from a count | The condition is in `WHERE`, which removes rows before groups are made | Use `COUNTIF(test)` inside the group (B4) |
| Cannot filter on a name created in `SELECT` | `WHERE` runs before `SELECT` | Put the calculation in a CTE and filter in the next block (B6) |
| Average is `NULL` for one source | The source has one event, so zero usable gaps | Check `COUNT(gap_sec)` beside the average (D1) |
| Counts are too high after a join | Repeated keys on the right multiply rows | Reduce the right side to one row per key first, with `DISTINCT` or `GROUP BY` (B10, D7) |
| Average uses a different count than the event count | The first event in each group has no gap | Use `COUNT(gap_sec)` as the sample size, not `COUNT(*)` |
| A gap of 0 appears | Two arrivals share the same recorded second | Expected at whole-second precision. Order ties by event ID so the result is repeatable |
| Event IDs look like arrival order | ID sort order does not give arrival order within a second | Order by arrival seconds, and use the ID only as a tie-breaker |
| Negative delay | Event time is later than arrival time | Check source clocks, time zones and the parser's chosen raw timestamp (C5) |
| A delay of 1 second for a very short transfer | Whole-second fields round across a boundary | Add the nanos fields (D8) |
| P95 equals the maximum | Fewer than 20 samples | Report the sample count beside every percentile (B9) |
| A silent source does not appear | A source with no events produces no group | Start from an expected-source list and `LEFT JOIN` the observed counts (B10) |
| A source that stopped is not detected by gaps | `LAG` needs a later event to close each gap | Compare the latest arrival time to the time of the check |
| One device stopped, but the log-type gaps look normal | All devices with the same log type feed one sequence | Partition by device as well, or use a per-device expected list |
| Hostname join gives wrong matches | Devices can reuse names, and one host can have a short and a full name | Check asset identity and the graph version's valid time interval against the event time (D7) |
| `LIKE` or `=` misses a value | Text comparison is case-sensitive | Compare `LOWER(field)` with a lowercase value |

---

## Part F. Practice

Try each question before reading the answer. Use the practice block from A3 unless stated.

1. **Cloudflare has four events and only three gaps. Which count belongs under the average?**  
   Answer: `COUNT(gap_sec)`. The first gap is missing, and the same-second gap of zero is a recorded value.

2. **Show the Windows events in reverse arrival order.**  
   Answer: `SELECT * FROM sample WHERE log_type = 'Windows' ORDER BY arrival_sec DESC;` Expect W2, then W1.

3. **Find the average using only gaps greater than zero.**  
   Answer: after the gaps block, `SELECT log_type, AVG(gap_sec) AS avg_positive_gap FROM gaps WHERE gap_sec > 0 GROUP BY log_type;` Expect Cloudflare 7 and Windows 9.

4. **Which group had four events even though only three distinct arrival seconds appear?**  
   Answer: Cloudflare. Use `SELECT log_type, COUNT(*) AS rows_seen, COUNT(DISTINCT arrival_sec) AS different_seconds FROM sample GROUP BY log_type;`

5. **A source sends one event and then falls silent. What does `MAX(gap_sec)` show?**  
   Answer: `NULL` for that source. For ongoing silence, compare the latest arrival time to the time of the check. Use a lookup of expected sources to detect complete silence.

6. **Assume login rows A, A, B and graph hostnames A, A. What do `COUNT(*)` and `COUNT(a.hostname)` return if you join the raw rows?**  
   Answer: four A matches. After reducing the graph side with `DISTINCT`, A gives 2 logins and 2 matches, B gives 1 login and 0 matches (D7).

7. **Twenty gaps: eighteen are 0 seconds, one is 60, one is 900. What are the P95, the maximum and the average?**  
   Answer: P95 is 60 seconds, the maximum is 900, the average is 48 (B9).

8. **Sentence test.** Finish this before writing any query: **I want one output row for each ___.** Then name the first clause you would use (A1).

---

## Part G. Lookup tables

### G1. Task to syntax

| I want to... | Use | Card |
|--------------|-----|------|
| List events | `SELECT ... FROM events WHERE ...` | B1, B3 |
| Sort and cap the output | `ORDER BY ... LIMIT n` | B1 |
| See each different value once | `SELECT DISTINCT` | B2 |
| Filter rows by a condition | `WHERE` with `AND`, `OR`, `IN`, `BETWEEN`, `LIKE` | B3 |
| Field-to-field comparison | `WHERE fieldA = fieldB` | B3 |
| Arithmetic / comparison | `WHERE field > 100` | B3 |
| Complex boolean | `WHERE (A AND B) OR C` | B3 |
| Regex match | `WHERE match(field, "regex")` | B3 |
| SQL-style pattern | `WHERE field LIKE "prefix%"` | B3 |

### G2. Function index

| Function | Does | Card |
|----------|------|------|
| `COUNT`, `COUNTIF` | Count rows or rows passing a test | B4 |
| `MIN`, `MAX`, `SUM`, `AVG` | Summarize numbers | B4 |
| `LAG`, `LEAD` | Value from previous or next row in the window | B7 |
| `ROW_NUMBER`, `RANK` | Position within a partition | B8 |
| `CUME_DIST` | Share of rows at or below each value | B9 |
| `FIRST_VALUE` | First value in the window | G3 (IGNORE, RESPECT) |
| `COALESCE`, `IF`, `CAST` | Default, choose, convert | B5 |
| `EXTRACT`, `TIMESTAMP_SECONDS`, `TIMESTAMP_TRUNC`, `TIMESTAMP_SUB`, `CURRENT_TIMESTAMP` | Time handling | B13 |
| `REGEXP_CONTAINS` | Pattern match on text | B5 |
| `LOWER` | Lowercase text | E |
| `UNNEST`, `ARRAY`, `STRUCT` | Lists and records | B12, G3 |

---

### G3. All 95 reserved words

A **reserved word** [a spelling SQL sets aside for its grammar] can be part of a phrase such as `ORDER BY`. Being on this list does not mean a standalone command exists in SecOps Search. The words fall into two groups: 64 that have a working use in this guide, and 31 that you only meet as names.

**G3a. The 64 words with a working use**

| Word | Example | How to read it |
|------|---------|----------------|
| `ALL` | `UNION ALL SELECT 'W1', 'Windows', 101` | Append a second copy of W1 even if it already exists. |
| `AND` | `WHERE arrival_sec > 104 AND log_type = 'Windows'` | Require both tests. |
| `ANY` | `WHERE array_contains(actions, 'BLOCK')` | At least one value satisfies the condition. |
| `ARRAY` | `SELECT ARRAY[100, 104] AS arrivals` | Put two values into one ordered list. |
| `AS` | `SELECT arrival_sec AS received FROM sample` | Name the output column `received`. |
| `ASC` | `ORDER BY arrival_sec ASC` | Earliest arrival first. |
| `AT` | `EXTRACT(HOUR FROM ts AT TIME ZONE 'UTC')` | Read the hour of timestamp `ts` using UTC. |
| `BETWEEN` | `WHERE arrival_sec BETWEEN 101 AND 104` | Include both ends of the range. |
| `BY` | `GROUP BY log_type` | Introduce the field used for grouping. `ORDER BY` uses it for sorting. |
| `CASE` | `CASE WHEN gap_sec = 0 THEN 'same' ELSE 'other' END` | Choose a label by testing conditions in order. |
| `CAST` | `CAST(60 AS STRING)` | Change a number into text. |
| `CROSS` | `CROSS JOIN UNNEST(e.principal.ip) AS ip` | Make one row per IP in the current event. |
| `CURRENT` | `ROWS BETWEEN 1 PRECEDING AND CURRENT ROW` | End the calculation at the current row. |
| `DESC` | `ORDER BY arrival_sec DESC` | Show the latest arrival first. |
| `DISTINCT` | `SELECT DISTINCT log_type FROM sample` | Show each type once. |
| `ELSE` | `CASE WHEN gap_sec = 0 THEN 'same' ELSE 'other' END` | Supply a fallback when no condition is true. |
| `END` | `CASE WHEN gap_sec IS NULL THEN 'first' END` | Close `CASE`. Without `ELSE`, unmatched rows return `NULL`. |
| `EXCEPT` | `SELECT log_type FROM expected EXCEPT DISTINCT SELECT log_type FROM observed` | Keep only expected types with no match. |
| `EXISTS` | `WHERE EXISTS (SELECT 1 FROM assets AS a WHERE a.hostname = l.hostname)` | Keep the login if at least one matching asset exists. |
| `EXTRACT` | `EXTERACT(HOUR FROM TIMESTAMP_SECONDS(3600))` | Read hour 1 in UTC. |
| `FALSE` | `WHERE (arrival_sec > 104) IS FALSE` | Keep known seconds at or below 104. |
| `FOLLOWING` | `ROWS BETWEEN CURRENT ROW AND 1 FOLLOWING` | Include the next row. |
| `FROM` | `SELECT metadata.log_type FROM events` | Choose the source of the fields. |
| `FULL` | `expected FULL OUTER JOIN observed USING (log_type)` | Keep all types from either list. |
| `GROUP` | `SELECT log_type, COUNT(*) FROM sample GROUP BY log_type` | Summarise matching rows together. |
| `HAVING` | `HAVING COUNT(*) >= 3` | Filter the finished group counts. |
| `IF` | `IF(gap_sec IS NULL, 'first', 'measured')` | Return one of two values. |
| `IGNORE` | `FIRST_VALUE(x IGNORE NULLS) OVER (ORDER BY t)` | Find the first recorded `x` in the window. |
| `IN` | `WHERE log_type IN ('Windows', 'Cloudflare')` | Accept any listed type. |
| `INNER` | `expected INNER JOIN observed USING (log_type)` | Keep only matched pairs. |
| `INTERSECT` | `SELECT log_type FROM expected INTERSECT DISTINCT SELECT log_type FROM observed` | Find types present in both lists. |
| `INTERVAL` | `TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 5 MINUTE)` | Subtract a duration of five minutes. |
| `IS` | `WHERE gap_sec IS NULL` | Test whether a gap is missing. |
| `JOIN` | `FROM events AS e JOIN graph AS g ON e.principal.hostname = g.entity.hostname` | Connect event rows to matching graph rows. |
| `LEFT` | `expected LEFT JOIN observed USING (log_type)` | Preserve each expected source. |
| `LIKE` | `WHERE log_type LIKE 'Win%'` | Match text beginning with `Win`. |
| `LIMIT` | `LIMIT 5` | Return at most five rows. |
| `NOT` | `WHERE NOT log_type = 'Windows'` | Reverse the test for known values. |
| `NULL` | `SELECT NULL AS previous_sec` | Represent a missing value. |
| `NULLS` | `ORDER BY gap_sec ASC NULLS LAST` | Place missing gaps after measured values. |
| `ON` | `ON e.log_type = o.log_type` | Supply the join condition. |
| `OR` | `WHERE arrival_sec = 100 OR arrival_sec = 114` | Keep either endpoint of the sample. |
| `ORDER` | `ORDER BY arrival_sec, event_id` | Use the ID to order tied seconds. |
| `OUTER` | `LEFT OUTER JOIN assets AS a ON a.hostname = l.hostname` | Preserve logins without a matching asset. |
| `OVER` | `COUNT(*) OVER (PARTITION BY log_type)` | Show the group size alongside each input row. |
| `PARTITION` | `LAG(arrival_sec) OVER (PARTITION BY log_type ORDER BY arrival_sec, event_id)` | Restart the lookback for each type. |
| `PRECEDING` | `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | Include up to two earlier rows. |
| `QUALIFY` | `QUALIFY ROW_NUMBER() OVER (PARTITION BY log_type ORDER BY arrival_sec DESC, event_id) = 1` | Keep one latest event per type. |
| `RANGE` | `COUNT(*) OVER (ORDER BY arrival_sec RANGE BETWEEN 60 PRECEDING AND CURRENT ROW)` | Count arrivals within 60 seconds up to the current second, including ties. |
| `RESPECT` | `FIRST_VALUE(x RESPECT NULLS) OVER (ORDER BY t)` | Keep a first value even if it is `NULL`. |
| `RIGHT` | `expected RIGHT JOIN observed USING (log_type)` | Preserve every observed type. |
| `ROWS` | `SUM(gap_sec) OVER (ORDER BY arrival_sec, event_id ROWS BETWEEN 1 PRECEDING AND CURRENT ROW)` | Add the current and previous gaps. |
| `SELECT` | `SELECT event_id FROM sample` | Choose the columns to return. |
| `STRUCT` | `SELECT STRUCT('W1' AS id, 101 AS sec) AS observation` | Build one record with two named fields. |
| `THEN` | `CASE WHEN gap_sec = 0 THEN 'same' END` | Supply the result of a true condition. |
| `TRUE` | `WHERE (arrival_sec >= 110) IS TRUE` | Keep W2 and C4. |
| `UNBOUNDED` | `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` | Start at the first row in the partition. |
| `UNION` | `SELECT 1 AS n UNION DISTINCT SELECT 1` | Combine both results and remove the duplicate. |
| `UNNEST` | `SELECT ip FROM UNNEST(['192.0.2.1','192.0.2.2']) AS ip` | Expand two list elements into two rows. |
| `USING` | `JOIN observed USING (log_type)` | Match on the shared column name. |
| `WHEN` | `CASE WHEN arrival_sec = 104 THEN 'tie' END` | Introduce a condition inside `CASE`. |
| `WHERE` | `WHERE arrival_sec > 104` | Filter individual input rows. |
| `WINDOW` | `SELECT event_id, LAG(arrival_sec) OVER w FROM sample WINDOW w AS (ORDER BY arrival_sec, event_id)` | Give the ordering a reusable name. |
| `WITH` | `WITH a AS (SELECT 1 AS n) SELECT n FROM a` | Name a result and read it in the same statement. |

---

### G3b. The 31 words you only meet as names

These are reserved even when you do not use them in an event search. If a vendor field is called one of these, wrap it in backticks, for example `SELECT 1 AS \`default\``. The table shows what to use for the idea instead.

| Word | What to use instead |
|------|---------------------|
| `ASSERT_ROWS_MODIFIED` | Compare `COUNT(*)` with the expected total. |
| `COLLATE` | Compare `LOWER(log_type)` with `'windows'` for case-insensitive matching. |
| `CONTAINS` | `WHERE log_type LIKE '%Win%'` for a substring. |
| `CREATE` | `WITH a AS (SELECT 1 AS n) SELECT * FROM a` for a temporary named result. |
| `CUBE` | Run two `GROUP BY` queries and combine compatible output columns with `UNION ALL`. |
| `DEFAULT` | `COALESCE(x, 0)` supplies zero for a missing value. |
| `DEFINE` | Use `AS` to name an expression or `WITH` to name a result. |
| `ENUM` | Compare `metadata.event_type` with `'USER_LOGIN'`. |
| `ESCAPE` | `REGEXP_CONTAINS(log_type, r'_')` for a literal underscore. |
| `EXCLUDE` | `WHERE log_type != 'Windows'` to omit a source. |
| `FETCH` | Append `LIMIT 10`. |
| `FOR` | Use `GROUP BY` with `COUNT()` for each field. |
| `GROUPING` | `COUNT(DISTINCT log_type)` counts observed groups. |
| `GROUPS` | Use `GROUP BY` to group events. Use `ROWS` for a moving row count. |
| `HASH` | `metadata.id` identifies an event. A file hash identifies file content. |
| `INTO` | Use `WITH` for a reusable result within the query. |
| `LATERAL` | See the `CROSS JOIN UNNEST` example in B12. |
| `LOOKUP` | See the `lookup` command in 4.2.10. |
| `MERGE` | `UNION ALL` combines two streams of rows. |
| `NATURAL` | Name shared columns explicitly with `USING (log_type)`. |
| `NEW` | `SELECT arrival_sec + 1 AS next_second FROM sample` adds a calculated field. |
| `NO` | `NOT EXISTS` tests that a match is absent. |
| `OF` | `IN` with a list or a query tests membership. |
| `PROTO` | Follow the field path, such as `metadata.ingested_timestamp.seconds`. |
| `RECURSIVE` | Each `WITH` step reads the preceding result once, with no self-reference. |
| `ROLLUP` | For totals and subtotals, combine a per-type count and a total count with `UNION ALL`. |
| `SET` | Use `AS` to label an output column. |
| `SOME` | See `ANY` in G3a. |
| `TO` | Divide seconds by 60.0 to convert to minutes. |
| `TREAT` | `CAST` changes the data type of a value. |
| `WITHIN` | `WHERE gap_sec BETWEEN 0 AND 300` for a gap within five minutes. |

---

## G4. Glossary

| Term | Plain meaning |
|------|---------------|
| **UDM event** | A security event in Google's common format. One row of `events`. |
| **Field path** | Dots that go one level deeper, such as `metadata.ingested_timestamp.seconds`. |
| **Alias** | A short name for this query, set with `AS`. |
| **CTE** | Common table expression: a named query result used in one statement (`WITH`). |
| **Aggregate** | A function that combines values from several rows. |
| **Partition** | A group of rows used together for a window calculation. |
| **Window function** | A calculation across related rows that keeps every row. |
| **Window frame** | Which rows around the current row enter a calculation. |
| **Join** | An operation that matches rows from two inputs. |
| **Array** | A list of values inside a field. |
| **Entity** | A user, device or other object that SecOps tracks. |
| **Parser** | Software that reads the original log into fields. |
| **P95** | The smallest observed value that covers at least 95% of samples. |
| **Gap** | This arrival minus the previous arrival of the same log type. |
| **Delay** | Arrival time minus event time on the same row. |
| **Pipe** | The `|>` operator that sends the output of one step to the next. |
| **Fragment** | A part of a query to place into a full statement. |

---

## G5. Where to read more

The examples in this guide came from Google SecOps documentation pages, which are the authority for exact syntax. Look for these pages when something does not run:

- [SecOps SQL reference](https://docs.google.com/chronicle/docs/sql) — Complete SQL syntax reference
- [SQL-in-Search examples](https://docs.google.com/chronicle/docs/investigation/sql-in-search) — Search examples
- [UDM field list](https://docs.cloud.google.com/chronicle/docs/reference/udm-field-list) — Field reference
- [Metrics functions](https://docs.cloud.google.com/chronicle/docs/detection/metrics-functions) — `metrics.*` functions
- [Pipe operator](https://docs.google.com/chronicle/docs/sql/pipe-operator) — `|>` syntax
- [UDM Search](https://docs.google.com/chronicle/docs/investigation/udm-search) — Search syntax
- [Events](https://docs.google.com/chronicle/docs/investigation/events) — Events table
- [Graph](https://docs.google.com/chronicle/docs/investigation/graph) — Graph/entity context

---

## G6. What this document does not cover yet

- Event-search syntax outside SQL (UDM search, YARA-L). See the separate guides.
- Running these queries on real data. Every result here is the stated expected result on invented rows, and nothing was run.
- Rate and size limits of SecOps Search, which differ by tenant. Check them before scheduling heavy queries.

---

## References

All syntax and behaviour verified against **Google SecOps documentation** (December 2026):

- [SecOps SQL Reference](https://docs.google.com/chronicle/docs/sql)
- [SQL in Search](https://docs.google.com/chronicle/docs/investigation/sql-in-search)
- [UDM Field List](https://docs.cloud.google.com/chronicle/docs/reference/udm-field-list)
- [Metrics Functions](https://docs.google.com/chronicle/docs/detection/metrics-functions)
- [Pipe Operator](https://docs.google.com/chronicle/docs/sql/pipe-operator)
- [UDM Search](https://docs.google.com/chronicle/docs/investigation/udm-search)
- [Events Table](https://docs.google.com/chronicle/docs/investigation/events)
- [Graph/Entity Context](https://docs.google.com/chronicle/docs/investigation/graph)