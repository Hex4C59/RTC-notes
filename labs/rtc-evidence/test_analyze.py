"""Run with Python 3.9+. Only reads public examples and isolated generated files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent

def run(path, *args):
    output = subprocess.check_output([sys.executable, '-B', str(HERE / 'analyze.py'), str(path), *args],
                                     timeout=10)
    return json.loads(output.decode('utf-8'))

def point(t, value, frames, generation=1, paused=False, track='v'):
    return {'generation':generation, 'tMs':t, 'player':{'paused':paused}, 'connection':'connected',
            'stats':[{'id':track, 'type':'inbound-rtp', 'kind':'video', 'bytesReceived':value,
                      'framesDecoded':frames, 'timestamp':1000000+t}]}

def collect(snapshots, events=None, strict=False):
    obj = {'format':'rtc-study-evidence-v1', 'side':'B', 'omitted':{},
           'snapshots':snapshots,'events':events or []}
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'sample.json'
        path.write_text(json.dumps(obj), encoding='utf-8-sig')
        return run(path, *(['--whole-stage'] if strict else []))

class AnalysisTest(unittest.TestCase):
    def test_examples(self):
        for f in ('jitter','player-pause','weak-network','sync-zero','sync-audio-late'):
            with self.subTest(example=f):
                result=run(HERE/'samples'/(f+'.json'))
                self.assertTrue(result['video_windows'])
                if f.startswith('sync'):
                    self.assertTrue(result['av_pairs'])
                else:
                    self.assertTrue(any(r['mixed_stage'] for r in result['video_windows']))
    def test_mixed_interval(self):
        points=[point(10,0,0),point(1010,12500,1),point(2010,12500,1)]
        events=[{'name':'phase_note','generation':1,'tMs':90}]
        rows=collect(points,events)['video_windows']
        self.assertEqual([(r['payload_kbit_s'],r['mixed_stage']) for r in rows],[(100,True),(0,False)])
        clean=collect(points,events,True)
        self.assertEqual(clean['video_windows'],rows[1:])
        self.assertEqual(clean['skipped_windows'][0]['reason'],'stage_changed')
    def test_pause_and_restart(self):
        pts=[point(1,0,0),point(2,8,1,paused=True),point(3,10,2,paused=True),
             point(4,0,0,2),point(5,2,1,2),point(6,9,4,2,track='v2')]
        rows=collect(pts,strict=True)['video_windows']
        self.assertEqual([(row['generation'],row['start_ms'],row['end_ms']) for row in rows],
                         [(1,2,3),(2,4,5)])
    def test_invalid_fields(self):
        points=[point(0,3,3),point(1,None,4),point(2,99,7),point(3,8,1),point(4,9,2)]
        rows=collect(points)
        self.assertEqual(len(rows['video_windows']),1)
        self.assertEqual(len(rows['skipped_windows']),2)
        self.assertEqual(rows['video_windows'][0]['start_ms'],3)
    def test_unmatched_is_not_zero(self):
        events = [{'generation':1, 'name':'av_video_edge', 'tMs':100}]
        other = {'generation':1, 'name':'av_audio_edge', 'tMs':550}
        for tail in ([], [other], [dict(other, tMs=100, generation=2)]):
            report = collect([], events + tail)
            self.assertIsNone(report['av_median_ms'])
            self.assertEqual(report['av_pairs'], [])
        self.assertEqual(collect([], events+[dict(other, tMs=100)])['av_median_ms'], 0)
        self.assertEqual(collect([], events+[dict(other, tMs=549)])['av_median_ms'], 449)
        self.assertEqual(collect([], [dict(other, tMs=33)]+events)['av_median_ms'], -67)
    def test_unequal_anchors_and_generations(self):
        obs=[{'generation':g,'tMs':t,'name':'av_'+kind+'_edge'} for g,t,kind in
             [(1,100,'video'),(1,125,'audio'),(1,144,'video'),(2,146,'audio'),(2,660,'video')]]
        result=collect([],obs)
        self.assertEqual(len(result['av_pairs']),1)
        self.assertEqual(result['av_median_ms'],25)

if __name__=='__main__':
    unittest.main()
