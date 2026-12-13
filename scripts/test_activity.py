"""Exercise the API adapter and calendar extremes without credentials or network access."""

import json
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from xml.etree import ElementTree

import activity


class ActivityTest(unittest.TestCase):
    def setUp(self):
        self.saved = json.loads(activity.SNAPSHOT.read_text())

    def test_fixture_with_graphql_shape(self):
        now = datetime.now(timezone.utc).date()
        rows = [
            {
                "date": (now - timedelta(days=364 - i)).isoformat(),
                "contributionLevel": activity.LEVELS[int(n)],
            }
            for i, n in enumerate(self.saved["levels"])
        ]
        fixture = {
            "data": {
                "user": {
                    "login": activity.USER,
                    "repositories": {"totalCount": self.saved["public_repos"]},
                    "contributionsCollection": {
                        "contributionCalendar": {
                            "weeks": [{"contributionDays": rows[i : i + 7]} for i in range(0, 365, 7)]
                        }
                    },
                }
            }
        }
        with (
            patch.dict(os.environ, GITHUB_TOKEN="test"),
            patch.object(activity, "request", return_value=json.dumps(fixture)) as read,
        ):
            self.assertEqual(activity.collect(), dict(self.saved, through=str(now)))
            read.assert_called_once()
            read.return_value = '{"errors":[{}]}'
            with self.assertRaises(RuntimeError):
                activity.collect()

    def test_public_parser(self):
        parser = activity.Calendar()
        cell = '<td data-date="2026-01-03" data-level="2"></td>'
        parser.feed(cell)
        self.assertEqual(list(parser.days.values()), [2])
        with self.assertRaises(ValueError):
            parser.feed(cell)

    def test_calendar_rejects_bad_data(self):
        for data in [
            dict(self.saved, levels="0" * 364),
            dict(self.saved, user=""),
            dict(self.saved, levels="5" * 365),
            dict(self.saved, public_repos=-1),
        ]:
            with self.assertRaises(ValueError):
                activity.unpack(data)

    def test_zero_and_full_activity(self):
        for levels in ["0" * 365, "4" * 365]:
            data = dict(self.saved, levels=levels)
            days = activity.unpack(data)
            for theme in activity.THEMES:
                p = activity.palette(theme)
                ElementTree.fromstring(activity.snake(p, days))
                ElementTree.fromstring(activity.dashboard(p, data, days))


if __name__ == "__main__":
    unittest.main()
