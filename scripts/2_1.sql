conn / as sysdba

-- Создаём материализованное представление
CREATE MATERIALIZED VIEW hr.unique_managers_mv
BUILD IMMEDIATE
REFRESH COMPLETE ON DEMAND
ENABLE QUERY REWRITE
AS
SELECT DISTINCT manager_id
FROM (
    SELECT manager_id FROM hr.employees WHERE manager_id IS NOT NULL
    UNION
    SELECT manager_id FROM hr.departments WHERE manager_id IS NOT NULL
) all_managers;

-- Удаляем материализованное представление
-- DROP MATERIALIZED VIEW hr.unique_managers_mv;

-- Включаем оптимизацию
ALTER SESSION SET QUERY_REWRITE_ENABLED = TRUE;

-- Проверяем работоспособность созданного представления
SELECT mview_name, rewrite_enabled, rewrite_capability
FROM all_mviews 
WHERE owner = 'HR'
AND mview_name = 'UNIQUE_MANAGERS_MV';

-- Создаём индекс для представления
CREATE UNIQUE INDEX idx_mv_managers ON hr.unique_managers_mv(manager_id);

-- Удаляем индекс
-- DROP INDEX hr.idx_mv_managers;

EXEC DBMS_STATS.GATHER_SCHEMA_STATS('HR', DBMS_STATS.AUTO_SAMPLE_SIZE);

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

SELECT /*+ REWRITE(unique_managers_mv) */ first_name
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






-- Попробуем добавить составной индекс
CREATE INDEX hr.idx_emp_name_count ON hr.employees (first_name, employee_id);

-- Удаляем составной индекс
-- DROP INDEX hr.idx_emp_name_count;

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
