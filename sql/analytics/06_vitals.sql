-- Scheduled visits only (3.1 is unscheduled, 201 is retrieval). Results are split
-- by position; repeats are averaged first, so each subject counts once.
-- n falls over time as subjects leave the study: always show it with the mean.
CREATE OR REPLACE VIEW analytics.vital_trends AS
WITH per_subject AS (
    SELECT
        s.arm,
        v.USUBJID,
        v.VSTESTCD,
        v.VSSTRESU AS unit,
        v.VSPOS AS position,
        v.VISITNUM,
        v.VISIT,
        AVG(v.VSSTRESN) AS value,
        AVG(v.VSSTRESN) FILTER (WHERE v.VSBLFL = 'Y') AS flagged_baseline
    FROM analytics.subjects AS s
    JOIN raw.vs AS v ON v.USUBJID = s.USUBJID
    WHERE s.in_safety AND v.VSSTRESN IS NOT NULL AND v.VISITNUM NOT IN (3.1, 201)
    GROUP BY
        s.arm, v.USUBJID, v.VSTESTCD, v.VSSTRESU, v.VSPOS, v.VISITNUM, v.VISIT
),

with_change AS (
    SELECT
        arm,
        VSTESTCD,
        unit,
        position,
        VISITNUM,
        VISIT,
        value,
        value - MAX(flagged_baseline)
            OVER (PARTITION BY USUBJID, VSTESTCD, position) AS change
    FROM per_subject
)

SELECT
    arm,
    VSTESTCD,
    unit,
    position,
    VISITNUM,
    VISIT,
    COUNT(*) AS n,
    AVG(value) AS mean_value,
    STDDEV_SAMP(value) AS sd_value,
    AVG(change) AS mean_change
FROM with_change
GROUP BY arm, VSTESTCD, unit, position, VISITNUM, VISIT;
