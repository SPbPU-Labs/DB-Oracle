conn / as sysdba

-- Создаём отсутствующие индексы
CREATE INDEX student.lect_num_ix ON student.course(lect_num);
CREATE INDEX student.stud_num_ix ON student.grades(stud_num);
CREATE INDEX student.course_num_ix ON student.grades(course_num);
CREATE INDEX student.manager_ix ON student.lecturer(manager);
CREATE INDEX student.group_num_ix ON student.student(group_num);
CREATE INDEX student.spec_num_ix ON student.study_group(spec_num);
EXEC DBMS_STATS.GATHER_SCHEMA_STATS('STUDENT', DBMS_STATS.AUTO_SAMPLE_SIZE);

COL "Группа" FORMAT A3
COL "Кол-во студентов" FORMAT 99
COL "Название специальности" FORMAT A30
COL "Кол-во круглых отличников" FORMAT 99
COL "Кол-во должников" FORMAT 99

SET LINESIZE 120;
SET PAGESIZE 60;

ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
SET ECHO ON;
SET AUTOTRACE TRACEONLY;
SET TIMING ON;

WITH groups_students AS (
    SELECT
        student.study_group.group_num,
        student.speciality.spec_title,
        COUNT(student.student.stud_num) AS students_count
    FROM
        student.study_group
    JOIN student.speciality
        ON student.study_group.spec_num = student.speciality.spec_num
    LEFT JOIN student.student
        ON student.study_group.group_num = student.student.group_num
    GROUP BY
        student.study_group.group_num,
        student.speciality.spec_title
),
student_courses AS (
    SELECT
        student.study_group.group_num,
        student.student.stud_num,
        student.curriculum.course_num
    FROM student.student
    JOIN student.study_group
        ON student.study_group.group_num = student.student.group_num
    JOIN student.curriculum
        ON student.study_group.spec_num = student.curriculum.spec_num
),
correct_grades AS (
    SELECT
        student_courses.group_num,
        student.grades.stud_num,
        student.grades.course_num,
        FIRST_VALUE(student.grades.grade) OVER (
            PARTITION BY student.grades.stud_num, student.grades.course_num
            ORDER BY student.grades.exam_date DESC
        ) AS last_grade
    FROM student.grades
    JOIN student_courses
        ON student.grades.stud_num = student_courses.stud_num
        AND student.grades.course_num = student_courses.course_num
),
min_grades AS (
    SELECT
        group_num,
        stud_num,
        MIN(last_grade) AS min_grade
    FROM correct_grades
    GROUP BY group_num, stud_num
)
SELECT
    groups_students.group_num AS "Группа",
    groups_students.students_count AS "Кол-во студентов",
    groups_students.spec_title AS "Название специальности",
    COUNT(CASE WHEN min_grades.min_grade = 5 THEN 1 END) AS "Кол-во круглых отличников",
    COUNT(CASE WHEN min_grades.min_grade = 2 THEN 1 END) AS "Кол-во должников"
FROM groups_students
LEFT JOIN min_grades
    ON min_grades.group_num = groups_students.group_num
GROUP BY
    groups_students.group_num,
    groups_students.students_count,
    groups_students.spec_title
ORDER BY 
    CAST(groups_students.group_num AS INTEGER);

SET AUTOTRACE OFF;
SET TIMING OFF;
SET ECHO OFF;
ALTER SYSTEM FLUSH SHARED_POOL;
ALTER SYSTEM FLUSH BUFFER_CACHE;
