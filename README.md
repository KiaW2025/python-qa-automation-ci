# SauceDemo QA automation

This Python project tests the [SauceDemo](https://www.saucedemo.com/) shopping flow in **Google Chrome**.
Playwright drives the browser, pytest runs the assertions, and GitHub Actions saves reports and failure evidence.
An optional Jira Cloud integration connects each automated case to a task in the SQA backlog.

## Coverage and traceability

The 12 regression cases include five smoke tests. Four additional offline unit tests exercise Jira import and reporting.

| Jira epic | Test IDs | Automated checks |
|---|---|---|
| SQA-1 | TC001-TC004, TC012 | [Login, rejected credentials and logout](tests/test_login.py) |
| SQA-2 | TC005-TC006 | [Inventory and price sorting](tests/test_products.py) |
| SQA-3 | TC007-TC009 | [Add and remove products](tests/test_cart.py) |
| SQA-4 | TC010-TC011 | [Checkout and required fields](tests/test_checkout.py) |

The [test plan](docs/test_plan.md) defines scope. The [test case table](docs/test_cases.md) supplies steps,
priority and expected results for Jira. Use the [defect template](docs/bug_reports.md) for confirmed issues.
Page objects in [pages](pages/) handle browser actions. [Shared fixtures](conftest.py) open a fresh session for each test.

## Quick start in PowerShell

Use Python 3.12, Google Chrome and an internet connection. Open the folder containing
`pytest.ini` and `requirements.txt`. If your terminal is in the parent workspace, run this first.

```powershell
cd .\python-qa-automation-ci
```

For a fresh checkout, create a virtual environment and install the dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If the parent workspace already has a working environment, use `..\.venv\Scripts\Activate.ps1` instead.
Skip activation if the terminal already shows `(.venv)`. If activation is blocked, substitute the environment's
`python.exe` path for `python` in the commands below.

## Essential commands

| Goal | PowerShell command |
|---|---|
| Run all 12 Chrome cases headlessly | `python -m pytest -v` |
| Watch Chrome run the tests | `python -m pytest -v --headed --slowmo 500` |
| Run the five smoke cases | `python -m pytest -v -m smoke` |
| Run the regression suite | `python -m pytest -v -m regression` |
| Run one module | `python -m pytest -v tests/test_login.py` |
| Run a single case | `python -m pytest -v -k tc010` |
| Run four offline Jira tests | `python -m unittest -v test_jira_sync` |
| Run all 16 tests together | `python -m pytest -v tests test_jira_sync.py` |

[pytest.ini](pytest.ini) selects the Chrome channel. The `[chromium]` suffix identifies Playwright's browser engine.
If pytest reports unknown smoke or regression markers, check that the current directory contains `pytest.ini`.
The UI suite reads the public demo accounts from the login page. It requires no Jira access.
The optional `SAUCEDEMO_BASE_URL` environment variable targets a compatible demo instance.

### Generate and open reports

```powershell
python -m pytest -v -m regression --html=reports/report.html --self-contained-html --junitxml=reports/junit.xml --screenshot only-on-failure --tracing retain-on-failure --output=test-results
Start-Process .\reports\report.html
```

The HTML report shows individual outcomes. The JUnit XML supplies machine-readable results.
For a failed test, inspect its screenshot under `test-results` and open the first available trace with this command.

```powershell
$trace = Get-ChildItem .\test-results -Recurse -Filter trace.zip | Select-Object -First 1
if ($trace) { python -m playwright show-trace $trace.FullName }
```

## Jira Cloud

The [sync script](jira_sync.py) targets the SQA epics above. Preview works offline.
For live access, create a private configuration file only if one does not already exist.

```powershell
python jira_sync.py preview
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` privately. Set `JIRA_URL` to the site root, `JIRA_EMAIL` to the account email and
`JIRA_API_TOKEN` to a standard unscoped API token. Keep `JIRA_PROJECT_KEY` set to `SQA`.
The account needs permission to browse issues, create tasks and add comments.

| Command | Effect |
|---|---|
| `python jira_sync.py diagnose` | Check authentication, project visibility, SQA-1, SQA-9 and comment permission on SQA-9 without posting. |
| `python jira_sync.py check` | Read Jira and list matching issue keys or missing cases. |
| `python jira_sync.py import` | Create missing tasks under the four epics and cache their keys locally. |

**If all 12 tasks are already in the backlog, run only the check.** Keep each TC identifier and parent intact.
Avoid concurrent imports. After an interrupted import, allow Jira search to update before retrying.
Sprint assignment and status changes remain manual.

## GitHub Actions

The [workflow](.github/workflows/qa-tests.yml) runs on pushes to main, pull requests targeting main and manual dispatch.
Open **Actions -> Automated QA Tests -> Run workflow** to start a run. Download `qa-report-chrome`
from the run summary for HTML, XML and any failure evidence. Artifacts are retained for 14 days.

To enable Jira comments, open **Settings -> Secrets and variables -> Actions**.

1. Add repository secrets named `JIRA_URL`, `JIRA_EMAIL` and `JIRA_API_TOKEN`.
2. Set the repository variable `JIRA_ENABLED` to `true`.
3. Run the workflow on main. Leave **Create missing SQA cases** unchecked for an existing backlog.

Enabled main pushes and manual main runs post one comment per mapped task and a summary on SQA-9,
including a link to the run. Each rerun adds new comments. Pull requests skip publishing.
The `publish` command expects the downloaded CI artifact and GitHub run metadata.
Missing case results are flagged and fail the reporting job. Local pytest runs never post to Jira.

## Before committing

Keep private values in the ignored `.env` file or GitHub Actions secrets. Only placeholders belong in
`.env.example`. Git also ignores the Jira mapping cache, local environments and generated evidence.
Review screenshots, traces and reports before sharing them.

```powershell
git check-ignore -v .env .jira-map.json
git ls-files -- .env .jira-map.json
git status --short
git diff --cached --name-only
```

The first command should show both ignore rules. The second should print nothing.
If either private file is tracked, stop before pushing and remove it from the index.

### Demonstrate a quality gate

- First complete a successful run on main.
- Create a branch (e.g., demo/ci-failure). Temporarily change a known assertion to an obviously incorrect expected value in one test. Commit, push and open a pull request into main.
- Observe the failing check. Download and examine the screenshot, trace and report.
- Restore the correct assertion with a follow-up commit. Confirm the PR checks pass again.
- A deliberate failing assertion demonstrates CI behavior, not a real defect in SauceDemo. Do not merge the deliberately broken test.
- Optionally configure a repository ruleset/branch protection requiring the UI tests (chrome) check before merging, if your GitHub repository supports it.

## Portfolio evidence

Capture screenshots of your **actual** local run, GitHub Actions result (success and deliberate failure), report and trace. Keep the results honest: do not present an example or planned execution as a verified pass.

| Run date | Environment / browser | Executed | Passed | Failed | Evidence |
|---|---|---:|---:|---:|---|
| Fill in after execution | Google Chrome | — | — | — | Link to Actions run |

Known limitation: the target is externally hosted. Network outages, UI changes, demo data changes or browser-specific behavior can affect results. Reproduce and investigate any failure before classifying it as an application defect.

## References

- [Playwright Python](https://playwright.dev/python/docs/intro)
- [Playwright Pytest plugin](https://playwright.dev/python/docs/test-runners)
- [Playwright Python CI](https://playwright.dev/python/docs/ci)
- [GitHub Actions: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [Sauce Labs sample application](https://github.com/saucelabs/sample-app-web)
