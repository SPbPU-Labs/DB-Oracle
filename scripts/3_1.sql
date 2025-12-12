conn / as sysdba

-- Создаём составной индекс для student_courses CTE и groups_students CTE 
CREATE INDEX student.idx_group_num_spec ON student.student(group_num, stud_num);
CREATE INDEX student.idx_spec_group ON student.study_group(spec_num, group_num);
CREATE INDEX student.idx_grade_stud_course ON student.grades(stud_num, course_num, exam_date DESC, grade);
EXEC DBMS_STATS.GATHER_SCHEMA_STATS('STUDENT', DBMS_STATS.AUTO_SAMPLE_SIZE);

-- Удаляем индекс
-- DROP INDEX student.idx_group_num_spec;
-- DROP INDEX student.idx_spec_group;
-- DROP INDEX student.idx_grade_stud_course;

-- Проверка создания индекса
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
    i.owner = 'STUDENT'
    AND i.table_name IN ('STUDENT', 'STUDY_GROUP', 'GRADES')
    and i.index_name LIKE 'IDX_%'
ORDER BY 
    i.owner, i.table_name, ic.column_name;
