import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('cutaway_generator', Path(__file__).resolve().parents[1] / 'explainers' / 'render_scene.py')
if spec is None or spec.loader is None:
    raise RuntimeError('Missing Blender generator')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class RenderSettingsTest(unittest.TestCase):
    def test_cpu_preview_preserves_four_seconds(self):
        cfg = generator.settings('blood_flow', 'preview', 'cycles', 8, 'draft')
        self.assertEqual((cfg['width'], cfg['height']), (540, 960))
        self.assertEqual(cfg['frames'] / cfg['fps'], 4)
        self.assertEqual((cfg['engine'], cfg['samples']), ('cycles', 8))
        self.assertFalse(cfg['denoise'])

    def test_final_remains_full_hd(self):
        cfg = generator.settings('blood_flow', 'final')
        self.assertEqual((cfg['width'], cfg['height']), (1080, 1920))
        self.assertTrue(cfg['denoise'])

    def test_unsupported_engine_rejected(self):
        with self.assertRaises(ValueError):
            generator.settings('blood_flow', engine='cinema4d')

    def test_invalid_samples_rejected(self):
        for samples in [0, 257]:
            with self.assertRaises(ValueError):
                generator.settings('blood_flow', samples=samples)

    def test_polished_preview_denoises_without_changing_duration(self):
        cfg = generator.settings('blood_flow', 'preview', 'cycles', 16, 'polished')
        self.assertTrue(cfg['denoise'])
        self.assertEqual((cfg['frames'], cfg['fps']), (120, 30))

    def test_red_cell_center_is_thinner_than_rim(self):
        self.assertAlmostEqual(generator.red_cell_height(0), .24)
        self.assertGreater(generator.red_cell_height(.7), generator.red_cell_height(0))
        self.assertEqual(generator.red_cell_height(1), 0)

    def test_unknown_look_rejected(self):
        with self.assertRaises(ValueError):
            generator.settings('blood_flow', look='unknown')