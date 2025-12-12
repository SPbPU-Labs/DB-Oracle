conn / as sysdba

EXEC DBMS_STATS.GATHER_SCHEMA_STATS('OE', DBMS_STATS.AUTO_SAMPLE_SIZE);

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
    WHERE TRUNC(o.order_date) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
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

-- VARIABLE input_date VARCHAR2(10);
-- EXEC :input_date := '15-12-2025';

-- SELECT 
--     TO_DATE(:input_date, 'DD-MM-YYYY') as "Дата",
--     (
--         SELECT ROUND(COUNT(DISTINCT CASE WHEN c.gender = 'M' THEN o.customer_id END) * 100.0 / 
--                NULLIF(COUNT(DISTINCT o.customer_id), 0), 2)
--         FROM oe.orders o, oe.customers c
--         WHERE o.customer_id = c.customer_id
--         AND TRUNC(o.order_date) = TO_DATE(:input_date, 'DD-MM-YYYY')
--         AND o.order_id IN (
--             SELECT order_id 
--             FROM oe.orders 
--             WHERE TRUNC(order_date) = TO_DATE(:input_date, 'DD-MM-YYYY')
--         )
--     ) as "% мужчин",
--     (
--         SELECT ROUND(COUNT(DISTINCT CASE WHEN c.gender = 'F' THEN o.customer_id END) * 100.0 / 
--                NULLIF(COUNT(DISTINCT o.customer_id), 0), 2)
--         FROM oe.orders o, oe.customers c
--         WHERE o.customer_id = c.customer_id
--         AND TRUNC(o.order_date) = TO_DATE(:input_date, 'DD-MM-YYYY')
--         AND EXISTS (
--             SELECT 1 
--             FROM oe.orders o2 
--             WHERE o2.customer_id = o.customer_id 
--             AND TRUNC(o2.order_date) = TO_DATE(:input_date, 'DD-MM-YYYY')
--         )
--     ) as "% женщин"
-- FROM dual
-- WHERE TO_DATE(:input_date, 'DD-MM-YYYY') IS NOT NULL;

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

-- SELECT trunc(ordrs.ORDER_DATE) "Дата",
--     round((
--         SELECT COUNT(DISTINCT o.customer_id)
--         FROM OE.ORDERS o
--         JOIN OE.CUSTOMERS c
--             ON (o.CUSTOMER_ID = c.CUSTOMER_ID)
--         WHERE c.gender = 'M'
--             AND trunc(o.ORDER_DATE) = trunc(ordrs.ORDER_DATE)
--         ) / COUNT(DISTINCT ordrs.customer_id)*100, 1) "% мужчин",
--     round((
--         SELECT COUNT(DISTINCT o.customer_id)
--         FROM OE.ORDERS o
--         JOIN OE.CUSTOMERS c
--             ON (o.CUSTOMER_ID = c.CUSTOMER_ID)
--         WHERE c.gender = 'F'
--             AND trunc(o.ORDER_DATE) = trunc(ordrs.ORDER_DATE)
--         ) / COUNT(DISTINCT ordrs.customer_id)*100, 1) "% женщин"
-- FROM OE.ORDERS ordrs
-- WHERE trunc(ordrs.ORDER_DATE) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
-- GROUP BY trunc(ordrs.ORDER_DATE);

-- SET AUTOTRACE OFF;
-- SET TIMING OFF;
-- SET ECHO OFF;

-- ALTER SYSTEM FLUSH SHARED_POOL;
-- ALTER SYSTEM FLUSH BUFFER_CACHE;




-- SELECT 
--     trunc(ordrs.ORDER_DATE) "Дата",
--     round(
--         COUNT(DISTINCT CASE WHEN c.gender = 'M' THEN ordrs.customer_id END) / 
--         COUNT(DISTINCT ordrs.customer_id) * 100, 
--         1
--     ) "% мужчин",
--     round(
--         COUNT(DISTINCT CASE WHEN c.gender = 'F' THEN ordrs.customer_id END) / 
--         COUNT(DISTINCT ordrs.customer_id) * 100, 
--         1
--     ) "% женщин"
-- FROM OE.ORDERS ordrs
-- JOIN OE.CUSTOMERS c ON ordrs.CUSTOMER_ID = c.CUSTOMER_ID
-- WHERE trunc(ordrs.ORDER_DATE) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
-- GROUP BY trunc(ordrs.ORDER_DATE);
