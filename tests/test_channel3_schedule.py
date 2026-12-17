from datetime import datetime, timedelta, timezone
import re
import unittest
from unittest.mock import MagicMock, patch

from channels.pipnpop.builds import publish as builds
from src.util import load_json


class Channel3TemplateTests(unittest.TestCase):
    CFG = load_json(builds.SCHEDULE)
    # Monday 2026-12-14 onward; exact UTC equivalents of the uploaded WAT table.
    EXPECTED = [(17, 23), (17, 22), (17, 23), (17, 22), (18, 24), (16, 22), (15, 21)]
    MONDAY = datetime(2026, 12, 14, tzinfo=timezone.utc)

    def assert_day(self, day):
        base = self.MONDAY + timedelta(days=day)
        for name, hour in zip(('midday', 'evening'), self.EXPECTED[day]):
            start = base + timedelta(hours=hour)
            self.assertEqual(builds.window(self.CFG, start), (base.date().isoformat(), name))
            self.assertEqual(builds.window(self.CFG, start + timedelta(minutes=30)),
                             (base.date().isoformat(), name))
            self.assertIsNone(builds.window(self.CFG, start - timedelta(seconds=1))[1])
            self.assertIsNone(builds.window(self.CFG, start + timedelta(hours=1))[1])

    def test_monday_1800_and_next_day_0000_wat(self):
        self.assert_day(0)

    def test_tuesday_1800_and_2300_wat(self):
        self.assert_day(1)

    def test_wednesday_1800_and_next_day_0000_wat(self):
        self.assert_day(2)

    def test_thursday_1800_and_2300_wat(self):
        self.assert_day(3)

    def test_friday_1900_and_next_day_0100_wat(self):
        self.assert_day(4)

    def test_saturday_1700_and_2300_wat(self):
        self.assert_day(5)

    def test_sunday_1600_and_2200_wat(self):
        self.assert_day(6)

    def test_midnight_second_post_counts_as_friday_and_saturday_gets_new_slots(self):
        metas = [{'slug': 'a', 'title': 'A'}, {'slug': 'b', 'title': 'B'}, {'slug': 'c', 'title': 'C'}]
        posted = {'A': '2026-12-18T18:05:00Z'}
        midnight = datetime(2026, 12, 19, 0, tzinfo=timezone.utc)
        self.assertEqual(builds.due(metas, posted, self.CFG, midnight)[0], metas[1])
        posted['B'] = '2026-12-19T00:05:00Z'
        self.assertIsNone(builds.due(metas, posted, self.CFG, midnight + timedelta(minutes=30))[0])
        self.assertEqual(builds.due(metas, posted, self.CFG, midnight + timedelta(hours=16))[0], metas[2])

    def test_two_daily_posts_limit_counts_other_channel_three_uploads(self):
        metas = [{'slug': 'a', 'title': 'A'}]
        posted = {'Other 3D reel': '2026-12-17T10:00:00Z', 'Another 3D reel': '2026-12-17T17:05:00Z'}
        self.assertIsNone(builds.due(metas, posted, self.CFG,
                                   datetime(2026, 12, 17, 22, tzinfo=timezone.utc))[0])

    def test_same_slot_retry_never_uploads_a_second_reel(self):
        metas = [{'slug': 'a', 'title': 'A'}, {'slug': 'b', 'title': 'B'}]
        posted = {'A': '2026-12-17T17:05:00Z'}
        with patch.object(builds, 'queued', return_value=metas), \
             patch.object(builds, 'uploads', return_value=posted), \
             patch.object(builds, 'channel_client', return_value=(MagicMock(), 'UC')), \
             patch.object(builds, '_upload') as upload:
            self.assertEqual(builds.post_next(True, datetime(2026, 12, 17, 17, 30, tzinfo=timezone.utc)), 'skipped')
        upload.assert_not_called()

    def test_exhausted_queue_posts_nothing(self):
        self.assertIsNone(builds.due([], {}, self.CFG, self.MONDAY + timedelta(hours=17))[0])

    def test_wat_targets_stay_fixed_during_us_daylight_saving(self):
        summer_monday = datetime(2026, 7, 6, 17, tzinfo=timezone.utc)
        self.assertEqual(builds.window(self.CFG, summer_monday), ('2026-07-06', 'midday'))

    def test_workflow_crons_cover_only_the_fourteen_targets_and_their_retries(self):
        text = (builds.ROOT / '.github/workflows/pipnpop-builds.yml').read_text()
        crons = re.findall(r'cron: "([^"]+)"', text)

        def matches(field, value):
            if field == '*':
                return True
            for item in field.split(','):
                if '-' in item:
                    low, high = map(int, item.split('-'))
                    if low <= value <= high:
                        return True
                elif int(item) == value:
                    return True
            return False

        actual = set()
        for day in range(8):  # includes the following Monday to expose rollover leaks
            for hour in range(24):
                for minute in (0, 30):
                    when = self.MONDAY + timedelta(days=day, hours=hour, minutes=minute)
                    if any(matches(c.split()[0], minute) and matches(c.split()[1], hour)
                           and matches(c.split()[4], (when.weekday() + 1) % 7) for c in crons):
                        actual.add(when)
        expected = {self.MONDAY + timedelta(days=day, hours=hour, minutes=minute)
                    for day in range(7) for hour in self.EXPECTED[day] for minute in (0, 30)}
        expected |= {self.MONDAY + timedelta(days=7, hours=hour, minutes=minute)
                     for hour in self.EXPECTED[0] for minute in (0, 30)}
        self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()