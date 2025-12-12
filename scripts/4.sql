conn / as sysdba;

CREATE INDEX sh.customers_country_id_ix ON sh.customers(country_id);
EXEC DBMS_STATS.GATHER_SCHEMA_STATS('SH', DBMS_STATS.AUTO_SAMPLE_SIZE);

COL "Фамилия" FORMAT A15
COL "Имя" FORMAT A15
COL "Сумма покупок" FORMAT 999999.99

SET LINESIZE 120;
SET PAGESIZE 60;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

WITH customer_sales AS (
    SELECT 
        c.cust_id,
        c.cust_last_name,
        c.cust_first_name,
        SUM(s.amount_sold) AS total_amount
    FROM sh.customers c
    JOIN sh.sales s ON c.cust_id = s.cust_id
    JOIN sh.channels ch ON s.channel_id = ch.channel_id
    JOIN sh.promotions p ON s.promo_id = p.promo_id
    WHERE EXTRACT(YEAR FROM s.time_id) = 1998
      AND ch.channel_desc IN ('Internet', 'Partners')
      AND p.promo_category = 'NO PROMOTION'
    GROUP BY c.cust_id, c.cust_last_name, c.cust_first_name
),
ranked_customers AS (
    SELECT 
        cust_last_name,
        cust_first_name,
        total_amount,
        RANK() OVER (ORDER BY total_amount DESC) as sales_rank
    FROM customer_sales
)
SELECT 
    cust_last_name AS "Фамилия",
    cust_first_name AS "Имя",
    total_amount AS "Сумма покупок"
FROM ranked_customers
WHERE sales_rank = 1
ORDER BY cust_last_name, cust_first_name;

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;
ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
