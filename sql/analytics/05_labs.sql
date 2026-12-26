-- Shift to low or high: subjects who were not already there at baseline and had
-- at least one such value after it. Needs a baseline and a later result.
CREATE OR REPLACE VIEW analytics.lab_shift AS
WITH flagged AS (
    SELECT
        s.arm,
        l.USUBJID,
        l.LBTESTCD,
        d.direction,
        l.LBBLFL = 'Y' AS is_baseline,
        CASE d.direction
            WHEN 'LOW' THEN COALESCE(l.LBSTRESN < l.LBSTNRLO, FALSE)
            ELSE COALESCE(l.LBSTRESN > l.LBSTNRHI, FALSE)
        END AS outside,
        l.VISITNUM,
        MAX(l.VISITNUM) FILTER (WHERE l.LBBLFL = 'Y')
            OVER (PARTITION BY l.USUBJID, l.LBTESTCD) AS baseline_visit
    FROM analytics.subjects AS s
    JOIN raw.lb AS l ON l.USUBJID = s.USUBJID
    CROSS JOIN (VALUES ('LOW'), ('HIGH')) AS d (direction)
    WHERE
        s.in_safety
        AND l.LBSTRESN IS NOT NULL
        -- without a limit a result cannot be outside it
        AND CASE d.direction WHEN 'LOW' THEN l.LBSTNRLO ELSE l.LBSTNRHI END
        IS NOT NULL
),

per_subject AS (
    SELECT
        arm,
        USUBJID,
        LBTESTCD,
        direction,
        BOOL_OR(outside) FILTER (WHERE is_baseline) AS at_baseline,
        BOOL_OR(outside) FILTER (WHERE VISITNUM > baseline_visit) AS after_baseline
    FROM flagged
    GROUP BY arm, USUBJID, LBTESTCD, direction
)

SELECT
    arm,
    LBTESTCD,
    direction,
    COUNT(*) AS at_risk,
    COUNT(*) FILTER (WHERE after_baseline) AS shifted,
    100.0 * COUNT(*) FILTER (WHERE after_baseline) / COUNT(*) AS pct
FROM per_subject
WHERE NOT at_baseline AND after_baseline IS NOT NULL
GROUP BY arm, LBTESTCD, direction;
