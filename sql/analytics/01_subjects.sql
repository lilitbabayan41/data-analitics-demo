-- One row per enrolled subject. Screen failures are not a treatment arm.
CREATE OR REPLACE VIEW analytics.subjects AS
SELECT
    d.USUBJID,
    d.ARM AS arm,  -- as in ADaM, where TRT01A equals the planned treatment
    d.ACTARM AS actual_arm,  -- differs for 12 high dose subjects
    d.AGE,
    d.SEX,
    d.RACE,
    d.ETHNIC,
    e.USUBJID IS NOT NULL AS in_safety,
    e.first_dose
FROM raw.dm AS d
LEFT JOIN (
    SELECT USUBJID, MIN(TRY_CAST(LEFT(EXSTDTC, 10) AS DATE)) AS first_dose
    FROM raw.ex
    GROUP BY USUBJID
) AS e ON e.USUBJID = d.USUBJID
WHERE d.ARM <> 'Screen Failure';

CREATE OR REPLACE VIEW analytics.arms AS
SELECT arm, COUNT(*) AS big_n
FROM analytics.subjects
WHERE in_safety
GROUP BY arm;
