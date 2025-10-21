/* 
This query calculates the data needed for the time-series charts.
It aggregates key metrics by year and month based on user filters.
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

/* Step 2: Aggregate the filtered data by year and month */
MonthlySums AS (
  SELECT
    year,
    month,
    SUM(total_transactions) AS monthly_total_transactions,
    SUM(total_revenue) AS monthly_total_revenue,
    
    -- Sum only tolled transactions for the average toll calculation
    SUM(
      CASE
        WHEN payment_type IN ('SOV', 'IBT') THEN total_transactions
        ELSE 0
      END
    ) AS monthly_tolled_transactions
  FROM
    FilteredData
  GROUP BY
    year,
    month
)

/* Step 3: Final calculation and formatting for the charts */
SELECT
  -- Combine year and month to create a proper date for the x-axis
  TO_DATE(year || '-' || month, 'YYYY-MM') AS date,
  monthly_total_transactions AS "Total Transactions",
  monthly_total_revenue AS "Total Revenue",
  
  -- Calculate the average toll rate, avoiding division by zero
  (monthly_total_revenue / NULLIF(monthly_tolled_transactions, 0)) AS "Average Toll Rate"
  
FROM
  MonthlySums
ORDER BY
  date;
