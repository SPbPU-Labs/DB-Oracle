conn / as sysdba

EXEC DBMS_STATS.GATHER_SCHEMA_STATS('SH', DBMS_STATS.AUTO_SAMPLE_SIZE);

COL schema FORMAT A10
COL table_name FORMAT A15
COL constr_name FORMAT A25
COL constr_type FORMAT A15
COL column_name FORMAT A20
COL index_name FORMAT A25
COL index_type FORMAT A15
COL uniqueness FORMAT A10
COL status FORMAT A10
COL num_rows FORMAT 999999

SET LINESIZE 120;
SET PAGESIZE 60;

SELECT 
    cons.owner AS schema,
    cons.table_name,
    cons.constraint_name AS constr_name,
    CASE cons.constraint_type
        WHEN 'P' THEN 'PRIMARY KEY'
        WHEN 'R' THEN 'FOREIGN KEY'
        WHEN 'U' THEN 'UNIQUE'
        ELSE cons.constraint_type
    END AS constr_type,
    cols.column_name,
    idx.index_name,
    idx.index_type,
    idx.uniqueness,
    idx.status,
    idx.num_rows
FROM 
    all_constraints cons
LEFT JOIN 
    all_cons_columns cols ON cons.owner = cols.owner 
        AND cons.constraint_name = cols.constraint_name
        AND cons.table_name = cols.table_name
LEFT JOIN 
    all_ind_columns ind_cols ON cols.owner = ind_cols.table_owner
        AND cols.table_name = ind_cols.table_name
        AND cols.column_name = ind_cols.column_name
LEFT JOIN 
    all_indexes idx ON ind_cols.index_owner = idx.owner
        AND ind_cols.index_name = idx.index_name
WHERE 
    cons.owner = 'HR'
    AND cons.table_name IN ('EMPLOYEES')
    AND cons.constraint_type IN ('P', 'R', 'U')
ORDER BY 
    cons.table_name,
    cons.constraint_type;

-- Очистить форматирование
CLEAR COULUMNS;


-- Проверка создания индекса
SELECT 
    i.owner AS schema,
    i.table_name,
    ic.column_name,
    i.index_name,
    i.index_type,
    i.uniqueness,
    i.status
FROM 
    all_indexes i
    JOIN all_ind_columns ic ON i.index_name = ic.index_name 
                              AND i.table_name = ic.table_name 
                              AND i.owner = ic.table_owner
WHERE
    i.owner = 'HR'
    AND i.table_name = 'EMPLOYEES'
    AND i.index_name LIKE 'IDX_%'
ORDER BY 
    i.owner, i.table_name, ic.column_name;
