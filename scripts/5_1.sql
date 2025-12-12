conn / as sysdba;

-- Включить перезапись запросов для сессии
ALTER SESSION SET QUERY_REWRITE_ENABLED = TRUE;

CREATE MATERIALIZED VIEW hr.employees_job_salary_mview
BUILD IMMEDIATE
REFRESH COMPLETE
ENABLE QUERY REWRITE
AS
SELECT 
    job_id AS "ID должности",
    salary AS "Оклад",
    LISTAGG(last_name, ', ') WITHIN GROUP (ORDER BY last_name) AS "Список фамилий"
FROM hr.employees
GROUP BY job_id, salary
HAVING COUNT(*) > 1;

-- Удаляем представление
-- DROP MATERIALIZED VIEW hr.employees_job_salary_mview;
