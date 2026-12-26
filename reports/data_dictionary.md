# Data dictionary

## raw.dm (306 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| SUBJID | text | Subject Identifier for the Study |
| RFSTDTC | text | Subject Reference Start Date/Time |
| RFENDTC | text | Subject Reference End Date/Time |
| RFXSTDTC | text | Date/Time of First Study Treatment |
| RFXENDTC | text | Date/Time of Last Study Treatment |
| RFICDTC | text | Date/Time of Informed Consent |
| RFPENDTC | text | Date/Time of End of Participation |
| DTHDTC | text | Date/Time of Death |
| DTHFL | text | Subject Death Flag |
| SITEID | text | Study Site Identifier |
| AGE | number | Age |
| AGEU | text | Age Units |
| SEX | text | Sex |
| RACE | text | Race |
| ETHNIC | text | Ethnicity |
| ARMCD | text | Planned Arm Code |
| ARM | text | Description of Planned Arm |
| ACTARMCD | text | Actual Arm Code |
| ACTARM | text | Description of Actual Arm |
| COUNTRY | text | Country |
| DMDTC | text | Date/Time of Collection |
| DMDY | number | Study Day of Collection |

## raw.ae (1,191 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| AESEQ | number | Sequence Number |
| AESPID | text | Sponsor-Defined Identifier |
| AETERM | text | Reported Term for the Adverse Event |
| AELLT | text | Lowest Level Term |
| AELLTCD | number | Lowest Level Term Code |
| AEDECOD | text | Dictionary-Derived Term |
| AEPTCD | number | Preferred Term Code |
| AEHLT | text | High Level Term |
| AEHLTCD | number | High Level Term Code |
| AEHLGT | text | High Level Group Term |
| AEHLGTCD | number | High Level Group Term Code |
| AEBODSYS | text | Body System or Organ Class |
| AEBDSYCD | number | Body System or Organ Class Code |
| AESOC | text | Primary System Organ Class |
| AESOCCD | number | Primary System Organ Class Code |
| AESEV | text | Severity/Intensity |
| AESER | text | Serious Event |
| AEACN | text | Action Taken with Study Treatment |
| AEREL | text | Causality |
| AEOUT | text | Outcome of Adverse Event |
| AESCAN | text | Involves Cancer |
| AESCONG | text | Congenital Anomaly or Birth Defect |
| AESDISAB | text | Persist or Signif Disability/Incapacity |
| AESDTH | text | Results in Death |
| AESHOSP | text | Requires or Prolongs Hospitalization |
| AESLIFE | text | Is Life Threatening |
| AESOD | text | Occurred with Overdose |
| AEDTC | text | Date/Time of Collection |
| AESTDTC | text | Start Date/Time of Adverse Event |
| AEENDTC | text | End Date/Time of Adverse Event |
| AESTDY | number | Study Day of Start of Adverse Event |
| AEENDY | number | Study Day of End of Adverse Event |

## raw.lb (59,580 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| LBSEQ | number | Sequence Number |
| LBTESTCD | text | Lab Test or Examination Short Name |
| LBTEST | text | Lab Test or Examination Name |
| LBCAT | text | Category for Lab Test |
| LBORRES | text | Result or Finding in Original Units |
| LBORRESU | text | Original Units |
| LBORNRLO | text | Reference Range Lower Limit in Orig Unit |
| LBORNRHI | text | Reference Range Upper Limit in Orig Unit |
| LBSTRESC | text | Character Result/Finding in Std Format |
| LBSTRESN | number | Numeric Result/Finding in Standard Units |
| LBSTRESU | text | Standard Units |
| LBSTNRLO | number | Reference Range Lower Limit-Std Units |
| LBSTNRHI | number | Reference Range Upper Limit-Std Units |
| LBNRIND | text | Reference Range Indicator |
| LBBLFL | text | Baseline Flag |
| VISITNUM | number | Visit Number |
| VISIT | text | Visit Name |
| VISITDY | number | Planned Study Day of Visit |
| LBDTC | text | Date/Time of Specimen Collection |
| LBDY | number | Study Day of Specimen Collection |

## raw.vs (29,643 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| VSSEQ | number | Sequence Number |
| VSTESTCD | text | Vital Signs Test Short Name |
| VSTEST | text | Vital Signs Test Name |
| VSPOS | text | Vital Signs Position of Subject |
| VSORRES | text | Result or Finding in Original Units |
| VSORRESU | text | Original Units |
| VSSTRESC | text | Character Result/Finding in Std Format |
| VSSTRESN | number | Numeric Result/Finding in Standard Units |
| VSSTRESU | text | Standard Units |
| VSSTAT | text | Completion Status |
| VSLOC | text | Location of Vital Signs Measurement |
| VSBLFL | text | Baseline Flag |
| VISITNUM | number | Visit Number |
| VISIT | text | Visit Name |
| VISITDY | number | Planned Study Day of Visit |
| VSDTC | text | Date/Time of Measurements |
| VSDY | number | Study Day of Vital Signs |
| VSTPT | text | Planned Time Point Name |
| VSTPTNUM | number | Planned Time Point Number |
| VSELTM | text | Planned Elapsed Time from Time Point Ref |
| VSTPTREF | text | Time Point Reference |

## raw.ex (591 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| EXSEQ | number | Sequence Number |
| EXTRT | text | Name of Actual Treatment |
| EXDOSE | number | Dose per Administration |
| EXDOSU | text | Dose Units |
| EXDOSFRM | text | Dose Form |
| EXDOSFRQ | text | Dosing Frequency per Interval |
| EXROUTE | text | Route of Administration |
| VISITNUM | number | Visit Number |
| VISIT | text | Visit Name |
| VISITDY | number | Planned Study Day of Visit |
| EXSTDTC | text | Start Date/Time of Treatment |
| EXENDTC | text | End Date/Time of Treatment |
| EXSTDY | number | Study Day of Start of Treatment |
| EXENDY | number | Study Day of End of Treatment |

## raw.ds (596 rows)

| Column | Type | Label |
|---|---|---|
| STUDYID | text | Study Identifier |
| DOMAIN | text | Domain Abbreviation |
| USUBJID | text | Unique Subject Identifier |
| DSSEQ | number | Sequence Number |
| DSSPID | text | Sponsor-Defined Identifier |
| DSTERM | text | Reported Term for the Disposition Event |
| DSDECOD | text | Standardized Disposition Term |
| DSCAT | text | Category for Disposition Event |
| VISITNUM | number | Visit Number |
| VISIT | text | Visit Name |
| DSDTC | text | Date/Time of Collection |
| DSSTDTC | text | Start Date/Time of Disposition Event |
| DSSTDY | number | Study Day of Start of Disposition Event |
