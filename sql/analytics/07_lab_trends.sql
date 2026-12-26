-- Scheduled visits only (decimal visit numbers are unscheduled, 100+ retrieval).
CREATE OR REPLACE VIEW analytics.lab_trends AS
SELECT
    arm,
    LBTESTCD,
    LBTEST,
    unit,
    VISITNUM,
    VISIT,
    COUNT(*) AS n,
    AVG(value) AS mean_value
FROM (
    SELECT
        s.arm,
        l.USUBJID,
        l.LBTESTCD,
        l.LBTEST,
        l.LBSTRESU AS unit,
        l.VISITNUM,
        l.VISIT,
        AVG(l.LBSTRESN) AS value
    FROM analytics.subjects AS s
    JOIN raw.lb AS l ON l.USUBJID = s.USUBJID
    WHERE
        s.in_safety
        AND l.LBSTRESN IS NOT NULL
        AND l.VISITNUM = FLOOR(l.VISITNUM)
        AND l.VISITNUM < 100
    GROUP BY
        s.arm, l.USUBJID, l.LBTESTCD, l.LBTEST, l.LBSTRESU, l.VISITNUM, l.VISIT
) AS per_subject
GROUP BY arm, LBTESTCD, LBTEST, unit, VISITNUM, VISIT;
