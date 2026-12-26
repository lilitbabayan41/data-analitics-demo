---
paths:
  - "sql/**"
  - "src/**"
  - "app/**"
---
# Clinical data

- Join domains on `USUBJID`.
- AE incidence counts subjects, not events.
- The denominator is the safety population: subjects with exposure in `EX`.
- `--DTC` dates can be partial. Do not invent missing day or month without flagging it.
- Screen failures are not a treatment arm.
