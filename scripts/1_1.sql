conn / as sysdba

EXEC DBMS_STATS.GATHER_SCHEMA_STATS('OE', DBMS_STATS.AUTO_SAMPLE_SIZE);

SET LINESIZE 120;
SET PAGESIZE 50;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

SELECT trunc(ordrs.ORDER_DATE) "Дата",
    round((
        SELECT COUNT(DISTINCT o.customer_id)
        FROM OE.ORDERS o
        JOIN OE.CUSTOMERS c
            ON (o.CUSTOMER_ID = c.CUSTOMER_ID)
        WHERE c.gender = 'M'
            AND trunc(o.ORDER_DATE) = trunc(ordrs.ORDER_DATE)
        ) / COUNT(DISTINCT ordrs.customer_id)*100, 1) "% мужчин",
    round((
        SELECT COUNT(DISTINCT o.customer_id)
        FROM OE.ORDERS o
        JOIN OE.CUSTOMERS c
            ON (o.CUSTOMER_ID = c.CUSTOMER_ID)
        WHERE c.gender = 'F'
            AND trunc(o.ORDER_DATE) = trunc(ordrs.ORDER_DATE)
        ) / COUNT(DISTINCT ordrs.customer_id)*100, 1) "% женщин"
FROM OE.ORDERS ordrs
WHERE trunc(ordrs.ORDER_DATE) = TO_DATE('15-12-2025', 'DD-MM-YYYY')
GROUP BY trunc(ordrs.ORDER_DATE);

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
