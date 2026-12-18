"""Import SauceDemo cases and publish GitHub Actions JUnit results to Jira Cloud."""
import argparse
import base64
import http.client
import json
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
BROWSERS = ("chrome",)
EPICS = {
    "SQA-1": ("Authentication Testing", "login", (1, 2, 3, 4, 12)),
    "SQA-2": ("Product Catalogue Testing", "products", (5, 6)),
    "SQA-3": ("Shopping Cart Testing", "cart", (7, 8, 9)),
    "SQA-4": ("Checkout Testing", "checkout", (10, 11)),
}


def document(lines):
    return {"type": "doc", "version": 1, "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": line}]}
        for line in lines
    ]}


def cases():
    rows = {}
    for line in (ROOT / "docs/test_cases.md").read_text(encoding="utf8").splitlines():
        if not line.startswith("| TC"):
            continue
        parts = [s.strip() for s in line.strip("|").split("|")]
        if len(parts) == 7:
            tc, feature, steps, data, expected, priority, test = parts
            if tc in rows:
                raise ValueError(f"Duplicate {tc}")
            parent, module = next((k, m) for k, (_, m, ids) in EPICS.items()
                                  if int(tc[2:]) in ids)
            path = f"tests/test_{module}.py"
            source = (ROOT / path).read_text(encoding="utf8")
            if tc.lower() not in source.lower() or test.split(":")[0] not in source:
                raise ValueError(f"Check {tc} in {path}")
            rows[tc] = dict(project={"key": "SQA"}, issuetype={"name": "Task"},
                            parent={"key": parent}, priority={"name": priority},
                            labels=["saucedemo-qa", tc],
                            summary=f"[{tc}] {feature} - {expected}",
                            description=document([
                                "Use a fresh SauceDemo session. Sign in before cart or checkout steps.",
                                f"Steps: {steps}", f"Demo data: {data}", f"Expected: {expected}",
                                f"Automation: {path} :: {test}", "Source: docs/test_cases.md"]))
    if set(rows) != {f"TC{i:03}" for i in range(1, 13)}:
        raise ValueError("Expected TC001 to TC012")
    return rows


class Jira:
    def __init__(self):
        cfg = {}
        env = ROOT / ".env"
        if env.exists() and not os.getenv("GITHUB_ACTIONS"):
            for line in env.read_text(encoding="utf-8-sig").splitlines():
                key, _, value = line.partition("=")
                cfg[key.strip()] = value.strip().strip("\"'")
        cfg.update(os.environ)
        url = cfg.get("JIRA_URL", "").rstrip("/")
        email, token = cfg.get("JIRA_EMAIL"), cfg.get("JIRA_API_TOKEN")
        if not re.fullmatch(r"https://[a-zA-Z0-9-]+\.atlassian\.net", url) or not email or not token:
            raise SystemExit("Set JIRA_URL (https://site.atlassian.net), JIRA_EMAIL and JIRA_API_TOKEN")
        if cfg.get("JIRA_PROJECT_KEY", "SQA") != "SQA":
            raise SystemExit("This mapping is for SQA only")
        self.host = url[8:]
        self.auth = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode()

    def call(self, path, payload=None):
        conn = http.client.HTTPSConnection(self.host, timeout=30)
        try:
            conn.request("GET" if payload is None else "POST", "/rest/api/3/" + path,
                         json.dumps(payload) if payload is not None else None,
                         {"Authorization": self.auth, "Content-Type": "application/json",
                          "Accept": "application/json"})
            response = conn.getresponse()
            raw = response.read()
            if response.status not in (200, 201):
                raise SystemExit(f"Jira HTTP {response.status} at {path}. Check account, permissions and fields.")
            return json.loads(raw)
        finally:
            conn.close()


def sync(api, rows, create=False):
    for key, (name, _, _) in EPICS.items():
        if api.call(f"issue/{key}?fields=summary")["fields"]["summary"].strip() != name:
            raise SystemExit(f"Unexpected epic {key}. Check the Jira site.")
    query = {"jql": 'project = SQA AND (parent in (SQA-1,SQA-2,SQA-3,SQA-4) OR labels = "saucedemo-qa")',
             "fields": ["summary", "labels", "parent"], "maxResults": 100}
    mapping = {}
    while True:
        page = api.call("search/jql", query)
        for issue in page["issues"]:
            f = issue["fields"]
            ids = set(re.findall(r"\bTC\d{3}\b", f["summary"].upper())) | set(f.get("labels", []))
            for tc in ids.intersection(rows):
                if tc in mapping or f.get("parent", {}).get("key") != rows[tc]["parent"]["key"]:
                    raise SystemExit(f"Ambiguous mapping for {tc}. Check Jira.")
                mapping[tc] = issue["key"]
        if not page.get("nextPageToken"):
            break
        query["nextPageToken"] = page["nextPageToken"]
    cache = ROOT / ".jira-map.json"
    if cache.exists():
        saved = json.loads(cache.read_text())
        if saved["host"] != api.host or any(mapping.get(t, k) != k for t, k in saved["keys"].items()):
            raise SystemExit("Cached issues differ from search. Wait for Jira indexing and check the mapping.")
        for tc, key in saved["keys"].items():
            if tc not in mapping:
                fields = api.call(f"issue/{key}?fields=labels,parent")["fields"]
                if tc not in fields["labels"] or fields["parent"]["key"] != rows[tc]["parent"]["key"]:
                    raise SystemExit(f"Verify cached issue {key}")
                mapping[tc] = key
    for tc, fields in rows.items():
        if tc not in mapping and create:
            mapping[tc] = api.call("issue", {"fields": fields})["key"]
            cache.write_text(json.dumps({"host": api.host, "keys": mapping}, indent=2))
        print(tc, mapping.get(tc, "missing"))
    return mapping


def results(folder, rows):
    table = {tc: dict.fromkeys(BROWSERS, "MISSING") for tc in rows}
    for browser in BROWSERS:
        path = folder / f"qa-report-{browser}/reports/junit.xml"
        if not path.exists():
            continue
        for case in ET.parse(path).iter("testcase"):
            match = re.search(r"TC\d{3}(?!\d)", case.get("name", "").upper())
            if not match or match[0] not in table:
                continue
            cell = table[match[0]]
            outcome = next((tag.upper() for tag in ("error", "failure", "skipped")
                            if case.find(tag) is not None), "PASS")
            if cell[browser] == "MISSING" or outcome in ("ERROR", "FAILURE"):
                cell[browser] = outcome
    return table


def publish(api, mapping, table):
    if mapping.keys() != table.keys():
        raise SystemExit("Run the Jira import first")
    run = (f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/"
           f"{os.environ['GITHUB_RUN_ID']}/attempts/{os.environ['GITHUB_RUN_ATTEMPT']}")
    lines = [f"{tc} ({mapping[tc]}) | " + " | ".join(f"{b}: {s}" for b, s in row.items())
             for tc, row in table.items()]
    for key, body in [("SQA-9", lines), *[(mapping[t], [line]) for t, line in zip(table, lines)]]:
        api.call(f"issue/{key}/comment", {"body": document(body + [f"Evidence: {run}"])})
    if any("MISSING" in row.values() for row in table.values()):
        raise SystemExit("Incomplete browser reports. Check the Actions artifacts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["preview", "check", "import", "publish"])
    args = parser.parse_args()
    rows = cases()
    if args.mode == "preview":
        for fields in rows.values():
            print(fields["parent"]["key"], fields["summary"])
    else:
        api = Jira()
        mapping = sync(api, rows, args.mode == "import")
        if args.mode == "publish":
            publish(api, mapping, results(Path("artifacts"), rows))
