import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

import jira_sync as j


class IntegrationTests(unittest.TestCase):
    @patch("sys.stdout", new_callable=io.StringIO)
    @patch("jira_sync.http.client.HTTPSConnection")
    def test_auth_failure_is_private(self, connection, output):
        response = connection.return_value.getresponse.return_value
        response.status = 401
        response.read.return_value = b"private-response"
        with patch.dict(os.environ, GITHUB_ACTIONS="true", JIRA_URL="https://demo.atlassian.net",
                        JIRA_EMAIL="private-email", JIRA_API_TOKEN="private-token", clear=True):
            with self.assertRaisesRegex(SystemExit, "401 at myself") as error:
                j.diagnose(j.Jira())
        self.assertNotIn("private-", output.getvalue() + str(error.exception))
        connection.return_value.request.assert_called_once()

    def test_comment_permission_denied(self):
        api = Mock()
        api.call.side_effect = [{"accountId": "demo"}, {}, {}, {},
                                {"permissions": {"ADD_COMMENTS": {"havePermission": False}}}]
        with self.assertRaisesRegex(SystemExit, "ADD_COMMENTS not granted"):
            j.diagnose(api)
        self.assertTrue(all(len(c.args) == 1 for c in api.call.call_args_list))

    def test_import_twice(self):
        rows = j.cases()
        issues = []

        def call(path, payload=None):
            if path == "search/jql":
                return {"issues": issues}
            if path == "issue":
                issues.append(dict(key=f"SQA-{10 + len(issues)}", **payload))
                return issues[-1]
            return {"fields": {"summary": j.EPICS[path.split("/")[1].split("?")[0]][0]}}

        api = Mock(host="test", call=call)
        with tempfile.TemporaryDirectory() as tmp, patch.object(j, "ROOT", Path(tmp)):
            first = j.sync(api, rows, True)
            self.assertEqual(first, j.sync(api, rows, True))
            self.assertEqual(len(issues), 12)
            issues.append(issues[0])
            with self.assertRaises(SystemExit):
                j.sync(api, rows, True)

    def test_junit_and_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "qa-report-chrome/reports/junit.xml"
            path.parent.mkdir(parents=True)
            path.write_text('<testsuite><testcase name="test_tc001_valid_login"/>'
                            '<testcase name="test_login_rejected[TC002-invalid]"><failure/></testcase>'
                            '<testcase name="test_tc003"><skipped/></testcase></testsuite>')
            table = j.results(Path(tmp), j.cases())
        self.assertEqual(table["TC001"]["chrome"], "PASS")
        self.assertEqual(table["TC002"]["chrome"], "FAILURE")
        self.assertEqual(table["TC003"]["chrome"], "SKIPPED")
        self.assertEqual(table["TC004"]["chrome"], "MISSING")
        api = Mock()
        with patch.dict(os.environ, GITHUB_REPOSITORY="demo/test", GITHUB_RUN_ID="123",
                        GITHUB_RUN_ATTEMPT="1"), self.assertRaisesRegex(SystemExit, "Incomplete"):
            j.publish(api, {t: f"SQA-{n}" for n, t in enumerate(table, 10)}, table)
        self.assertEqual(api.call.call_count, 13)
        self.assertEqual(api.call.call_args_list[0].args[0], "issue/SQA-9/comment")
