from datetime import datetime, timedelta, timezone
import re
import unittest
from unittest.mock import MagicMock, patch

from channels.pipnpop.builds import publish as builds
from src.util import load_json


class Channel3TemplateTests(unittest.TestCase):
    RAW = load_json(builds.SCHEDULE)
    CFG = {k: v for k, v in RAW.items() if k != 'makeup_titles'}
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
        first, second = (base + timedelta(hours=h) for h in self.EXPECTED[day])
        closes = base + timedelta(days=1, hours=5)  # 06:00 WAT rollover
        self.assertIsNone(builds.window(self.CFG, first - timedelta(seconds=1))[1])
        # A late GitHub check still finds its slot open until the next one starts.
        self.assertEqual(builds.window(self.CFG, second - timedelta(seconds=1))[1], 'midday')
        self.assertEqual(builds.window(self.CFG, closes - timedelta(seconds=1)),
                         (base.date().isoformat(), 'evening'))
        self.assertIsNone(builds.window(self.CFG, closes)[1])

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

    def test_late_run_still_posts_the_missed_slot_once(self):
        metas = [{'slug': 'a', 'title': 'A'}, {'slug': 'b', 'title': 'B'}]
        late = datetime(2026, 12, 17, 19, 12, tzinfo=timezone.utc)  # 2h12 after Thursday 18:00 WAT
        self.assertEqual(builds.due(metas, {}, self.CFG, late)[0], metas[0])
        self.assertIsNone(builds.due(metas, {'A': '2026-12-17T18:01:00Z'}, self.CFG, late)[0])

    def test_dropped_checks_on_2026_12_17_would_now_be_caught(self):
        # GitHub ran nothing between 22:45 and 01:12 UTC; the 01:12 check must still post.
        metas = [{'slug': 'c', 'title': 'C'}]
        posted = {'B': '2026-12-17T18:00:30Z'}
        late = datetime(2026, 12, 18, 1, 12, tzinfo=timezone.utc)
        self.assertEqual(builds.window(self.CFG, late), ('2026-12-17', 'evening'))
        self.assertEqual(builds.due(metas, posted, self.CFG, late)[0], metas[0])
        self.assertIsNone(builds.due(metas, {**posted, 'C': '2026-12-18T01:13:00Z'}, self.CFG,
                                   late + timedelta(hours=1))[0])

    def test_owner_hold_is_optional_and_expires(self):
        metas = [{'slug': 'c', 'title': 'C'}]
        cfg = {**self.CFG, 'hold_until_utc': '2026-12-17T23:00:00Z'}
        at = lambda h, m: datetime(2026, 12, 17, h, m, tzinfo=timezone.utc)
        self.assertIsNone(builds.due(metas, {}, cfg, at(22, 47))[0])
        self.assertEqual(builds.due(metas, {}, cfg, at(23, 12))[0], metas[0])
        self.assertNotIn('hold_until_utc', self.RAW)

    def test_owner_requested_catch_up_post_does_not_use_up_fridays_two_slots(self):
        title = 'Why You Can’t Open the Door of a Sinking Car 🚗🌊 #Shorts'
        self.assertIn(title, self.RAW['makeup_titles'])
        metas = [{'slug': 'd', 'title': 'D'}, {'slug': 'e', 'title': 'E'}]
        posted = {title: '2026-12-18T08:05:00Z'}
        self.assertEqual(builds.due(metas, posted, self.RAW,
                                    datetime(2026, 12, 18, 18, 2, tzinfo=timezone.utc))[0], metas[0])
        posted['D'] = '2026-12-18T18:03:00Z'
        self.assertEqual(builds.due(metas, posted, self.RAW,
                                    datetime(2026, 12, 19, 0, 2, tzinfo=timezone.utc))[0], metas[1])
        # Any other third upload that day still blocks.
        self.assertIsNone(builds.due(metas, {'X': '2026-12-18T08:05:00Z', 'D': '2026-12-18T18:03:00Z',
                                             'Y': '2026-12-18T20:00:00Z'}, self.RAW,
                                     datetime(2026, 12, 19, 0, 2, tzinfo=timezone.utc))[0])

    def test_workflow_crons_stay_inside_slots_and_retry_each_one(self):
        text = (builds.ROOT / '.github/workflows/pipnpop-builds.yml').read_text()
        crons = [c.split() for c in re.findall(r'cron: "([^"]+)"', text)]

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

        fires = [self.MONDAY + timedelta(minutes=m) for m in range(8 * 24 * 60)]
        fires = [w for w in fires if any(matches(c[0], w.minute) and matches(c[1], w.hour)
                                         and matches(c[4], (w.weekday() + 1) % 7) for c in crons)]
        self.assertFalse([w for w in fires if w.minute in (0, 30)], 'busy GitHub minutes get dropped')
        for day in range(7):
            base = self.MONDAY + timedelta(days=day)
            first, second = (base + timedelta(hours=h) for h in self.EXPECTED[day])
            for start, end in ((first, second), (second, base + timedelta(days=1, hours=5))):
                runs = [w for w in fires if start <= w < end]
                self.assertGreaterEqual(sum(r < start + timedelta(hours=1) for r in runs), 4)
                self.assertLess(min(runs) - start, timedelta(minutes=5))
                hour = start
                while hour < end:  # a catch-up check in every hour the slot is open
                    self.assertGreaterEqual(sum(hour <= r < hour + timedelta(hours=1) for r in runs), 2, hour)
                    hour += timedelta(hours=1)

if __name__ == '__main__':
    unittest.main()