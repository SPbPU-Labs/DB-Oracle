conn / as sysdba

-- Создаём отсутствующий индекс
CREATE INDEX hr.dept_manager_ix ON hr.departments(manager_id);
EXEC DBMS_STATS.GATHER_SCHEMA_STATS('HR', DBMS_STATS.AUTO_SAMPLE_SIZE);

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

SELECT first_name
FROM hr.employees
WHERE first_name IN (
    SELECT first_name
    FROM hr.employees
    GROUP BY first_name
    HAVING COUNT(*) >= 3
)
AND employee_id NOT IN (
    SELECT DISTINCT manager_id
    FROM hr.employees
    WHERE manager_id IS NOT NULL
)
AND employee_id NOT IN (
    SELECT DISTINCT manager_id
    FROM hr.departments
    WHERE manager_id IS NOT NULL
)
GROUP BY first_name
ORDER BY first_name;

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
