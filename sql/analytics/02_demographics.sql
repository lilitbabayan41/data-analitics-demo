CREATE OR REPLACE VIEW analytics.demographics_age AS
SELECT
    arm,
    COUNT(*) AS n,
    AVG(AGE) AS mean_age,
    STDDEV_SAMP(AGE) AS sd_age,
    MEDIAN(AGE) AS median_age,
    MIN(AGE) AS min_age,
    MAX(AGE) AS max_age
FROM analytics.subjects
WHERE in_safety
GROUP BY arm;

CREATE OR REPLACE VIEW analytics.demographics_categories AS
SELECT
    c.arm,
    c.variable,
    c.value,
    COUNT(*) AS n,
    a.big_n,
    100.0 * COUNT(*) / a.big_n AS pct
FROM (
    SELECT arm, 'SEX' AS variable, SEX AS value FROM analytics.subjects WHERE in_safety
    UNION ALL
    SELECT arm, 'RACE', RACE FROM analytics.subjects WHERE in_safety
    UNION ALL
    SELECT arm, 'ETHNIC', ETHNIC FROM analytics.subjects WHERE in_safety
) AS c
JOIN analytics.arms AS a ON a.arm = c.arm
GROUP BY c.arm, c.variable, c.value, a.big_n;
