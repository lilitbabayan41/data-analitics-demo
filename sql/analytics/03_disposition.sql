CREATE OR REPLACE VIEW analytics.disposition AS
SELECT
    s.arm,
    d.DSDECOD AS reason,
    COUNT(DISTINCT s.USUBJID) AS n,
    a.big_n,
    100.0 * COUNT(DISTINCT s.USUBJID) / a.big_n AS pct
FROM analytics.subjects AS s
JOIN raw.ds AS d ON d.USUBJID = s.USUBJID AND d.DSCAT = 'DISPOSITION EVENT'
JOIN analytics.arms AS a ON a.arm = s.arm
WHERE s.in_safety
GROUP BY s.arm, d.DSDECOD, a.big_n;
