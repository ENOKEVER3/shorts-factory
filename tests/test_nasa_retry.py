"""NASA outages retry without weakening subject checks or spending past the deadline."""
import io
import tempfile
import time
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch

from src import visuals


class NasaRetryTest(unittest.TestCase):
    def setUp(self):
        self.previous = getattr(visuals._PHOTO_STATE, 'deadline', None)
        visuals._PHOTO_STATE.deadline = time.monotonic() + 20

    def tearDown(self):
        if self.previous is None:
            del visuals._PHOTO_STATE.deadline
        else:
            visuals._PHOTO_STATE.deadline = self.previous

    def test_search_recovers_after_timeout_and_keeps_matching_subject(self):
        response = {'collection': {'items': [
            {'data': [{'title': 'Earth from orbit'}], 'links': [{'href': 'earth~small.jpg'}]},
            {'data': [{'title': 'Mars surface'}], 'links': [{'href': 'mars~small.jpg'}]},
        ]}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(visuals, 'PHOTO_CACHE', Path(tmp)), \
                patch.object(visuals, '_get_json', side_effect=[TimeoutError(), response]) as request, \
                patch.object(visuals.time, 'sleep'):
            result = visuals._nasa('earth')
        self.assertEqual(request.call_count, 2)
        self.assertEqual([url for url, _ in result], ['earth~medium.jpg'])

    def test_transient_service_error_retries_three_times_then_fails(self):
        operation = Mock(side_effect=urllib.error.HTTPError('url', 503, 'Unavailable', {}, None))
        with patch.object(visuals.time, 'sleep'), self.assertRaises(urllib.error.HTTPError):
            visuals._nasa_retry(operation)
        self.assertEqual(operation.call_count, 3)

    def test_missing_size_is_not_retried(self):
        operation = Mock(side_effect=urllib.error.HTTPError('url', 403, 'Forbidden', {}, None))
        with self.assertRaises(urllib.error.HTTPError):
            visuals._nasa_retry(operation)
        self.assertEqual(operation.call_count, 1)

    def test_expired_budget_does_not_request_or_sleep(self):
        visuals._PHOTO_STATE.deadline = time.monotonic() - 1
        operation = Mock()
        with patch.object(visuals.time, 'sleep') as pause, self.assertRaises(TimeoutError):
            visuals._nasa_retry(operation)
        operation.assert_not_called()
        pause.assert_not_called()

    def test_download_recovers_after_connection_failure(self):
        from tests.test_nasa_sizes import _jpeg
        with tempfile.TemporaryDirectory() as tmp, patch.object(visuals, 'PHOTO_CACHE', Path(tmp) / 'cache'), \
                patch.object(visuals, '_nasa', return_value=[('https://images-assets.nasa.gov/image/x/x~medium.jpg', 'NASA')]), \
                patch.object(visuals.urllib.request, 'urlopen', side_effect=[urllib.error.URLError('reset'), io.BytesIO(_jpeg())]) as request, \
                patch.object(visuals.time, 'sleep'):
            dst = Path(tmp) / 'image.jpg'
            self.assertEqual(visuals.find_photo({'source': 'nasa', 'query': 'earth'}, dst, set()), 'NASA')
            self.assertTrue(visuals._valid_image(dst))
            self.assertEqual(request.call_count, 2)

    def test_black_hole_ending_fallback_keeps_the_exact_subject(self):
        original = {'source': 'nasa', 'query': 'black hole dark'}
        resolved = visuals.matching_photo('The centre remains unknown.', None, original, 'Black hole')
        self.assertEqual(resolved, {'source': 'nasa', 'query': 'black hole'})
        self.assertNotIn('alternates', original)
        other = {'source': 'nasa', 'query': 'mars'}
        self.assertEqual(visuals.matching_photo('Mars', None, other, 'Mars'), other)