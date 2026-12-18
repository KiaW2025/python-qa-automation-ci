# Test Plan — SauceDemo E-Commerce QA

| Field | Description |
|---|---|
| Project | E-Commerce Automation with Python and GitHub Actions |
| Application under test | https://www.saucedemo.com/ |
| Test level | UI end-to-end and functional |
| Test author | Add your name before publishing |
| Version | 1.0 |
| Status | Designed; execution status recorded separately |

## 1. Objective

Verify the essential purchase journey and authentication behavior of the demo e-commerce application. Validate successful and unsuccessful actions and demonstrate automated regression testing through GitHub Actions.

## 2. Scope

**In scope:** login (valid, invalid, missing and locked-out credentials), inventory list, price sorting, adding/removing/multiple cart items, checkout information, order confirmation and logout.

**Out of scope:** real payments, back-end or database access, performance/load, penetration testing, accessibility audits, mobile-device certification and API testing. No data from actual customers is used.

## 3. Test approach

| Type | Approach |
|---|---|
| Manual functional | Follow the 12 documented test cases; compare actual with expected behavior. |
| Automated functional | Execute equivalent Python Playwright tests with pytest. |
| Positive | Valid login, product listing, sort, cart changes, checkout, logout. |
| Negative/validation | Invalid/empty login, locked account and missing checkout first name. |
| Smoke | 5 critical cases: TC001, TC005, TC007, TC010, TC012. |
| Regression | All 12 scenarios on relevant code changes and pull requests. |
| Browser coverage | Google Chrome on GitHub Actions. |
| Defect retest | Reproduce a confirmed issue on the same environment and verify relevant flows after a fix. |

## 4. Environment and test data

- Python 3.12; Playwright, pytest, pytest-playwright and pytest-html (versions in requirements.txt).
- Local Windows development or equivalent; CI uses the GitHub-hosted Ubuntu runner.
- Public demo credentials: the standard account shown on the login page; the locked account shown on the login page.
- Invalid credentials: synthetic invalid credentials; empty strings for missing values.
- Products: Sauce Labs Backpack and Sauce Labs Bike Light.
- Synthetic checkout data: Test, Customer, 12345. No confidential or production data.
- New isolated browser context before each test. All tests assume target availability and unchanged demo behavior.

## 5. Entry and exit criteria

**Entry:** Target is reachable, demo accounts available, automation dependencies and browser installed, test data and expected outcomes defined.

**Exit:** All 12 cases executed in each intended browser; all critical smoke cases pass; any remaining failures investigated, documented and assigned an outcome. No critical unresolved defect may be presented as a clean release. If any failure persists, record the blocked/failed status and risk rather than declaring success.

## 6. Defect management

Log real defects only after reproduction, with steps, expected result, observed result, severity, priority, environment and evidence. Distinguish site outages, locator failures, test code bugs and product defects. See bug_reports.md.

## 7. Deliverables and evidence

- Test plan and traceable manual test cases.
- Python automated test suite and reusable page objects.
- CI YAML workflow with one Chrome test job.
- HTML and JUnit reports; screenshots and traces on failure.
- Execution summary, actual run URLs and any confirmed defect reports.

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Third-party demo unavailable | Check reachability; classify as blocked rather than a product defect without evidence. |
| Selectors or demo data change | Update page objects centrally after verifying UI behavior. |
| False positives/negative results | Use meaningful assertions, independent contexts, and Playwright's auto-waiting locators. |
| Inconsistent CI outcomes | Retain artifacts for each run and investigate; do not mask failures with continue-on-error. |
| Secrets committed accidentally | Use synthetic/public data only; exclude environments and local output from Git. |
