conn / as sysdba

-- Проверяем текущее значение параметра
SELECT name, value
FROM v$parameter 
WHERE name = 'db_file_multiblock_read_count';

-- Изменяем значение параметра
ALTER SESSION SET db_file_multiblock_read_count = 128;

-- Восстанавливаем исходное значение
ALTER SESSION SET db_file_multiblock_read_count = 6;
