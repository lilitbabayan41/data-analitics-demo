-- Treatment-emergent events: started on or after the first dose.
-- A partial date is compared only as far as it is known and is flagged.
CREATE OR REPLACE VIEW analytics.teae AS
SELECT
    s.arm,
    s.USUBJID,
    a.AESEQ,
    a.AEBODSYS,
    a.AEDECOD,
    a.AESEV,
    a.AESER,
    a.AESDTH,
    a.AEREL,
    LENGTH(a.AESTDTC) < 10 AS date_partial,
    CASE
        WHEN LENGTH(a.AESTDTC) >= 10
            THEN DATE_DIFF('day', s.first_dose, CAST(LEFT(a.AESTDTC, 10) AS DATE)) + 1
    END AS onset_day
FROM analytics.subjects AS s
JOIN raw.ae AS a ON a.USUBJID = s.USUBJID
WHERE
    s.in_safety
    AND LEFT(a.AESTDTC, 10)
    >= LEFT(CAST(s.first_dose AS VARCHAR), LEAST(LENGTH(a.AESTDTC), 10));

-- Subjects, not events
CREATE OR REPLACE VIEW analytics.ae_incidence AS
SELECT
    t.arm,
    t.AEBODSYS,
    t.AEDECOD,
    COUNT(DISTINCT t.USUBJID) AS subjects,
    a.big_n,
    100.0 * COUNT(DISTINCT t.USUBJID) / a.big_n AS pct
FROM analytics.teae AS t
JOIN analytics.arms AS a ON a.arm = t.arm
GROUP BY t.arm, t.AEBODSYS, t.AEDECOD, a.big_n;

CREATE OR REPLACE VIEW analytics.ae_overview AS
SELECT
    a.arm,
    a.big_n,
    COUNT(DISTINCT t.USUBJID) AS with_any,
    -- A fatal event is serious even where AESER says otherwise
    COUNT(DISTINCT t.USUBJID) FILTER (WHERE t.AESER = 'Y' OR t.AESDTH = 'Y')
        AS with_serious,
    COUNT(DISTINCT t.USUBJID) FILTER (WHERE t.AESDTH = 'Y') AS with_fatal,
    COUNT(DISTINCT t.USUBJID) FILTER (WHERE t.AESEV = 'SEVERE') AS with_severe
FROM analytics.arms AS a
LEFT JOIN analytics.teae AS t ON t.arm = a.arm
GROUP BY a.arm, a.big_n;

-- Each subject counted once, at their worst severity
CREATE OR REPLACE VIEW analytics.ae_severity AS
SELECT
    w.arm,
    CASE w.worst
        WHEN 3 THEN 'SEVERE' WHEN 2 THEN 'MODERATE' WHEN 1 THEN 'MILD'
        ELSE 'NOT RECORDED'
    END AS severity,
    COUNT(*) AS subjects,
    a.big_n,
    100.0 * COUNT(*) / a.big_n AS pct
FROM (
    SELECT
        arm,
        USUBJID,
        MAX(
            CASE AESEV
                WHEN 'SEVERE' THEN 3 WHEN 'MODERATE' THEN 2 WHEN 'MILD' THEN 1
                ELSE 0
            END
        ) AS worst
    FROM analytics.teae
    GROUP BY arm, USUBJID
) AS w
JOIN analytics.arms AS a ON a.arm = w.arm
GROUP BY w.arm, w.worst, a.big_n;

CREATE OR REPLACE VIEW analytics.ae_onset AS
SELECT
    arm,
    COUNT(*) AS subjects_with_date,
    MEDIAN(first_day) AS median_day_of_first_event
FROM (
    SELECT arm, USUBJID, MIN(onset_day) AS first_day
    FROM analytics.teae
    WHERE onset_day IS NOT NULL
    GROUP BY arm, USUBJID
) AS f
GROUP BY arm;
