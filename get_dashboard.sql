/* This query calculates the final dashboard table.
All (placeholders) will be replaced by your Python script.
*/

WITH
  
/* Step 1: Apply all filters based on user input */
FilteredData AS (
  SELECT
    *
  FROM
    public.summary_master_v3
  WHERE
    year IN {years_placeholder}
    AND month IN {months_placeholder}
    AND "HW" IN {facility_placeholder}
    AND wd_we IN {day_type_placeholder}
    AND "Direction" IN {direction_placeholder}
    AND tod_category IN {tod_category_placeholder}
),

/* Step 2: Get the correct, total number of unique days in the filtered period */
DaysCount AS (
  SELECT
    SUM(days_occurrence) AS total_days_in_period
  FROM (
    -- This subquery finds the unique day-counts that match our filters
    SELECT DISTINCT
      month,
      dow,
      days_occurrence
    FROM
      FilteredData
  ) AS DistinctDays
),

/* Step 3: Sum all transactions and revenue, grouped by gantry */
GantrySums AS (
  SELECT
    "GANTRYID",
    "Description",
    "Direction",
    "HW" AS "Facility",
    lane AS "Number of Lanes",
    "Toll_Distance",
    
    -- Use CASE statements to create the metric building blocks
    SUM(
      CASE
        WHEN payment_type IN ('SOV', 'IBT') THEN total_transactions
        ELSE 0
      END
    ) AS sum_tolled_trans,
    
    SUM(
      CASE
        WHEN payment_type = 'HOV' THEN total_transactions
        ELSE 0
      END
    ) AS sum_free_trans, -- Assuming "Daily Free" = "HOV"
    
    SUM(total_transactions) AS sum_all_trans,
    SUM(total_revenue) AS sum_revenue
  FROM
    FilteredData
  GROUP BY
    "GANTRYID",
    "Description",
    "Direction",
    "HW",
    lane,
    "Toll_Distance"
)

/* Step 4: Final calculation.
Combine the gantry sums with the single day count and calculate all ratios.
*/
SELECT
  g."GANTRYID",
  g."Description",
  g."Direction",
  g."Facility",
  g."Number of Lanes",
  g."Toll_Distance",
  
  -- Use NULLIF to prevent "division by zero" errors
  
  /* --- Daily Metrics (Total / Days) --- */
  (g.sum_tolled_trans / NULLIF(d.total_days_in_period, 0)) AS "Daily Tolled Transactions",
  (g.sum_revenue / NULLIF(d.total_days_in_period, 0)) AS "Daily Revenue",
  (g.sum_all_trans / NULLIF(d.total_days_in_period, 0)) AS "Total Daily Transactions",
  (g.sum_free_trans / NULLIF(d.total_days_in_period, 0)) AS "Daily Free Transactions",
  
  /* --- Ratio Metrics --- */
  (g.sum_revenue / NULLIF(g.sum_tolled_trans, 0)) AS "Average Toll",
  
  (
    (g.sum_revenue / NULLIF(g.sum_tolled_trans, 0)) / NULLIF(g."Toll_Distance", 0)
  ) AS "Average Toll per Mile",
  
  (g.sum_free_trans / NULLIF(g.sum_all_trans, 0)) AS "HOV Share"
  
FROM
  GantrySums AS g,
  DaysCount AS d -- Cross-join the single row from DaysCount to all gantry rows

ORDER BY
  g."GANTRYID";