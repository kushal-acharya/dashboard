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

/* Step 2: Count the number of distinct years selected */
YearsCount AS (
  SELECT
    COUNT(DISTINCT year) AS number_of_years
  FROM
    FilteredData
),

/* Step 3: Get the total number of unique days across the entire filtered period */
DaysCount AS (
  SELECT
    SUM(days_occurrence) AS total_days_in_period
  FROM (
    -- This subquery finds the unique day-counts for each year that match our filters
    SELECT DISTINCT
      year, -- Including year is crucial to avoid undercounting
      month,
      dow,
      days_occurrence
    FROM
      FilteredData
  ) AS DistinctDays
),

/* Step 4: Sum all transactions and revenue, grouped by gantry */
GantrySums AS (
  SELECT
    "GANTRYID",
    "Description",
    "Direction",
    "HW" AS "Facility",
    lane AS "Number of Lanes",
    "Toll_Distance",
    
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
    ) AS sum_free_trans,
    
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

/* Step 5: Final calculation.
Divide the grand totals by the number of years to get annual averages,
then calculate the daily metrics.
*/
SELECT
  g."GANTRYID",
  g."Description",
  g."Direction",
  g."Facility",
  g."Number of Lanes",
  g."Toll_Distance",
  
  -- Use NULLIF to prevent "division by zero" errors
  
  /* --- Daily Metrics (Based on Average Annual data) --- */
  -- (Total / Years) / (Total Days / Years) = Daily value for an average year
  (g.sum_tolled_trans / NULLIF(yc.number_of_years, 0)) / (NULLIF(d.total_days_in_period, 0) / NULLIF(yc.number_of_years, 0)) AS "Daily Tolled Transactions",
  (g.sum_revenue / NULLIF(yc.number_of_years, 0)) / (NULLIF(d.total_days_in_period, 0) / NULLIF(yc.number_of_years, 0)) AS "Daily Revenue",
  (g.sum_all_trans / NULLIF(yc.number_of_years, 0)) / (NULLIF(d.total_days_in_period, 0) / NULLIF(yc.number_of_years, 0)) AS "Total Daily Transactions",
  (g.sum_free_trans / NULLIF(yc.number_of_years, 0)) / (NULLIF(d.total_days_in_period, 0) / NULLIF(yc.number_of_years, 0)) AS "Daily Free Transactions",
  
  /* --- Ratio Metrics (These are unaffected by averaging over years) --- */
  (g.sum_revenue / NULLIF(g.sum_tolled_trans, 0)) AS "Average Toll",
  
  (
    (g.sum_revenue / NULLIF(g.sum_tolled_trans, 0)) / NULLIF(g."Toll_Distance", 0)
  ) AS "Average Toll per Mile",
  
  (g.sum_free_trans / NULLIF(g.sum_all_trans, 0)) AS "HOV Share"
  
FROM
  GantrySums AS g,
  DaysCount AS d,
  YearsCount AS yc

ORDER BY
  g."GANTRYID";