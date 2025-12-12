conn / as sysdba;

EXEC DBMS_STATS.GATHER_SCHEMA_STATS('HR', DBMS_STATS.AUTO_SAMPLE_SIZE);

COL "ID должности" FORMAT A12
COL "Оклад" FORMAT 999999

SET LINESIZE 120;
SET PAGESIZE 60;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

SELECT 
    job_id AS "ID должности",
    salary AS "Оклад",
    LISTAGG(last_name, ', ') WITHIN GROUP (ORDER BY last_name) AS "Список фамилий"
FROM hr.employees
GROUP BY job_id, salary
HAVING COUNT(*) > 1
ORDER BY 
    salary DESC,
    job_id ASC;

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;
ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;





SELECT *
FROM (
    SELECT 
        job_id AS "ID должности",
        salary AS "Оклад",
        LISTAGG(employee_id || ' - ' || last_name, ', ') 
            WITHIN GROUP (ORDER BY last_name) AS "Список (ID - Фамилия)"
    FROM hr.employees
    GROUP BY job_id, salary
    HAVING COUNT(*) > 1
    ORDER BY 
        salary DESC,
        job_id ASC
)
WHERE ROWNUM <= 20;
