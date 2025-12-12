conn / as sysdba

-- Либо function-based индекс
-- CREATE INDEX oe.idx_orders_trunc_date ON oe.orders(TRUNC(order_date));
-- EXEC DBMS_STATS.GATHER_SCHEMA_STATS('OE', DBMS_STATS.AUTO_SAMPLE_SIZE);

-- Либо bitmap индекс
-- CREATE BITMAP INDEX oe.customers_gender_btmidx ON oe.customers(gender);
-- EXEC DBMS_STATS.GATHER_SCHEMA_STATS('OE', DBMS_STATS.AUTO_SAMPLE_SIZE);

-- Чтобы удалить индекс
-- DROP INDEX oe.idx_orders_trunc_date;
-- DROP INDEX oe.customers_gender_btmidx;



-- В данной оптимизации используется диапазон дат вместо функции TRUNC (уменьшение cost)
SET LINESIZE 120;
SET PAGESIZE 50;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

WITH unique_customers AS (
    SELECT DISTINCT 
        o.customer_id,
        c.gender,
        TRUNC(o.order_date) as order_date
    FROM oe.orders o
    JOIN oe.customers c ON o.customer_id = c.customer_id
    WHERE o.order_date >= DATE '2025-12-15' 
        AND o.order_date < DATE '2025-12-16'
),
gender_counts AS (
    SELECT 
        order_date,
        COUNT(*) as total_customers,
        COUNT(CASE WHEN gender = 'M' THEN 1 END) as male_count,
        COUNT(CASE WHEN gender = 'F' THEN 1 END) as female_count
    FROM unique_customers
    GROUP BY order_date
)
SELECT 
    order_date as "Дата",
    ROUND((male_count / total_customers) * 100, 2) as "% мужчин",
    ROUND((female_count / total_customers) * 100, 2) as "% женщин"
FROM gender_counts;

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;





-- ALTER SYSTEM FLUSH SHARED_POOL;
-- ALTER SYSTEM FLUSH BUFFER_CACHE;
-- SET ECHO ON;
-- SET AUTOTRACE TRACEONLY;
-- SET TIMING ON;

-- WITH unique_customers AS (
--     SELECT DISTINCT 
--         o.customer_id,
--         c.gender,
--         TRUNC(o.order_date) as order_date
--     FROM oe.orders o
--     JOIN oe.customers c ON o.customer_id = c.customer_id
--     WHERE TRUNC(o.order_date) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
-- ),
-- total_customers AS (
--     SELECT 
--         order_date,
--         COUNT(*) as total_count
--     FROM unique_customers
--     GROUP BY order_date
-- ),
-- male_customers AS (
--     SELECT 
--         order_date,
--         COUNT(*) as male_count
--     FROM unique_customers
--     WHERE gender = 'M'
--     GROUP BY order_date
-- ),
-- female_customers AS (
--     SELECT 
--         order_date,
--         COUNT(*) as female_count
--     FROM unique_customers
--     WHERE gender = 'F'
--     GROUP BY order_date
-- )
-- SELECT 
--     t.order_date as "Дата",
--     ROUND(NVL(m.male_count, 0) / t.total_count * 100, 2) as "% мужчин",
--     ROUND(NVL(f.female_count, 0) / t.total_count * 100, 2) as "% женщин"
-- FROM total_customers t
-- LEFT JOIN male_customers m ON t.order_date = m.order_date
-- LEFT JOIN female_customers f ON t.order_date = f.order_date;

-- SET AUTOTRACE OFF;
-- SET TIMING OFF;
-- SET ECHO OFF;

-- ALTER SYSTEM FLUSH SHARED_POOL;
-- ALTER SYSTEM FLUSH BUFFER_CACHE;



-- ALTER SYSTEM FLUSH SHARED_POOL;
-- ALTER SYSTEM FLUSH BUFFER_CACHE;
-- SET ECHO ON;
-- SET AUTOTRACE TRACEONLY;
-- SET TIMING ON;

-- WITH unique_customers AS (
--     SELECT DISTINCT 
--         o.customer_id,
--         c.gender,
--         TRUNC(o.order_date) as order_date
--     FROM oe.orders o
--     JOIN oe.customers c ON o.customer_id = c.customer_id
--     WHERE TRUNC(o.order_date) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
-- )
-- SELECT 
--     order_date as "Дата",
--     ROUND(
--         (SELECT COUNT(*) FROM unique_customers uc2 
--          WHERE uc2.order_date = uc1.order_date AND uc2.gender = 'M') / 
--         COUNT(*) * 100, 
--         2
--     ) as "% мужчин",
--     ROUND(
--         (SELECT COUNT(*) FROM unique_customers uc3 
--          WHERE uc3.order_date = uc1.order_date AND uc3.gender = 'F') / 
--         COUNT(*) * 100, 
--         2
--     ) as "% женщин"
-- FROM unique_customers uc1
-- GROUP BY order_date;

-- SET AUTOTRACE OFF;
-- SET TIMING OFF;
-- SET ECHO OFF;

-- ALTER SYSTEM FLUSH SHARED_POOL;
-- ALTER SYSTEM FLUSH BUFFER_CACHE;
