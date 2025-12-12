conn / as sysdba;

COL name FORMAT A30
COL value FORMAT A10

-- Проверяем текущее значение параметров
SELECT name, value 
FROM v$parameter 
WHERE name IN (
    'sort_area_size', 
    'hash_area_size',
    'optimizer_dynamic_sampling'
);

-- Изменяем значение параметров
ALTER SESSION SET SORT_AREA_SIZE = 10485760;
ALTER SESSION SET HASH_AREA_SIZE = 20971520;

-- Возвращаем исходное значение
ALTER SESSION SET SORT_AREA_SIZE = 65536;
ALTER SESSION SET HASH_AREA_SIZE = 131072;
