# Defect Reporting

This is a defect-reporting template. No application defects are represented as confirmed without observed test evidence.

## Defect log

| Defect ID | Summary | Severity | Priority | Status | Linked test | Evidence |
|---|---|---|---|---|---|---|
| — | No confirmed defect recorded in this template | — | — | — | — | — |

## Defect report template

- **Defect ID:** BUG-___
- **Title:** Clear, searchable description of the observed issue
- **Reported by / Date:**
- **Test case ID:**
- **Application / URL:**
- **Environment:** browser and version, OS, local/CI, commit, if available
- **Preconditions:**
- **Test data:**
- **Steps to reproduce:**
  1.
  2.
  3.
- **Expected outcome:**
- **Actual outcome:**
- **Reproducibility:** (e.g. 3/3)
- **Severity:** Critical / Major / Minor
- **Priority:** High / Medium / Low
- **Status:** New / Open / In progress / Fixed / Retest / Closed / Reopened
- **Evidence:** screenshot, HTML report, trace file, CI run URL
- **Retest outcome:**

## Classification guidance

- **Severity** reflects impact on the application: Critical (core flow unusable), Major (significant functional issue), Minor (limited impact).
- **Priority** reflects urgency of resolution; a low severity issue may still be high priority for business reasons.
- **Infrastructure issue:** browser installation failed, target unavailable, network error.
- **Automation issue:** selector incorrect, test assertion wrong, fixture or test setup broken.
- **Application defect:** observed product behavior demonstrably differs from expected behavior and is reproducible.

A temporary, deliberately incorrect assertion in a demo branch is a controlled CI failure exercise, not a confirmed defect in the target application.
