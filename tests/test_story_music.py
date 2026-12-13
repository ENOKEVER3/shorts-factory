"""The selected music gain reduces the original bed without altering another profile."""
import array
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import render

class StoryMusicTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg required for actual audio measurement')
    def test_makokogw_instrumental_is_quieter_than_unchanged_default(self):
        cfg = json.loads((render.ROOT/'config.json').read_text())
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            amps=[]
            for settings in [{**cfg, 'real_images_only':False}, {'music':True,'video':cfg['video']}]:
                with patch.object(render,'run') as run:
                    render.render(root/'voice.wav',root/'captions.ass',root/'out.mp4',0,settings,12)
                command=run.call_args.args[0]
                graph=command[command.index('-filter_complex')+1]
                bed=graph[graph.index("aevalsrc="):].split('[pad];',1)[0]+'[out]'
                proc=subprocess.run(['ffmpeg','-v','error','-filter_complex',bed,'-map','[out]','-t','12','-f','f32le','-'],capture_output=True,check=True)
                data=array.array('f');data.frombytes(proc.stdout)
                amps.append((sum(v*v for v in data)/len(data))**0.5)
            self.assertGreater(amps[0],0)
            self.assertLess(amps[0],amps[1])
            self.assertAlmostEqual(amps[0]/amps[1],0.16/0.22,places=4)
