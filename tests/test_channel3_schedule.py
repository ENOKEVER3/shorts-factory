from datetime import datetime, timedelta, timezone
import re
import unittest
from unittest.mock import MagicMock, patch

from channels.pipnpop.builds import publish as builds
from src.util import load_json


class Channel3TemplateTests(unittest.TestCase):
    RAW = load_json(builds.SCHEDULE)
    CFG = {k: v for k, v in RAW.items() if k != 'hold_until_utc'}  # the one-off hold has its own test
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
            # Late GitHub runs may still catch the slot for three hours, never longer.
            self.assertEqual(builds.window(self.CFG, start + timedelta(hours=2, minutes=59)),
                             (base.date().isoformat(), name))
            self.assertIsNone(builds.window(self.CFG, start + timedelta(hours=3))[1])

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

    def test_owner_hold_delays_tonights_reel_until_midnight_wat_then_expires(self):
        metas = [{'slug': 'c', 'title': 'C'}]
        posted = {'B': '2026-12-17T18:00:30Z'}
        at = lambda h, m, d=17: datetime(2026, 12, d, h, m, tzinfo=timezone.utc)
        self.assertEqual(self.RAW.get('hold_until_utc', '2026-12-17T23:00:00Z'), '2026-12-17T23:00:00Z')
        cfg = {**self.CFG, 'hold_until_utc': '2026-12-17T23:00:00Z'}
        for minute in (2, 17, 32, 47):
            self.assertIsNone(builds.due(metas, posted, cfg, at(22, minute))[0])
        self.assertEqual(builds.due(metas, posted, cfg, at(23, 12))[0], metas[0])
        self.assertEqual(builds.due(metas, {}, cfg, at(18, 2, 18))[0], metas[0])  # Friday as normal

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

        fires = {}
        for minute in range(7 * 24 * 60):
            when = self.MONDAY + timedelta(minutes=minute)
            if any(matches(c[0], when.minute) and matches(c[1], when.hour)
                   and matches(c[4], (when.weekday() + 1) % 7) for c in crons):
                slot = builds.window(self.CFG, when)
                self.assertIsNotNone(slot[1], f'{when} fires outside every slot')
                fires.setdefault(slot, []).append(when)
                self.assertNotIn(when.minute, (0, 30), 'busy GitHub minutes get dropped')
        self.assertEqual(len(fires), 14)
        for day in range(7):
            base = self.MONDAY + timedelta(days=day)
            for name, hour in zip(('midday', 'evening'), self.EXPECTED[day]):
                runs = fires[(base.date().isoformat(), name)]
                start = base + timedelta(hours=hour)
                self.assertGreaterEqual(sum(r < start + timedelta(hours=1) for r in runs), 4)
                self.assertGreaterEqual(sum(r >= start + timedelta(hours=1) for r in runs), 4)
                self.assertLess(min(runs) - start, timedelta(minutes=5))


if __name__ == '__main__':
    unittest.main()