import hashlib
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from video_workflow.core import (WorkflowError, Workspace, demo, digest, map_captions,
                                 parse_srt, probe, run, to_srt, validate_keep)
from video_workflow.server import StudioServer
from video_workflow import ai


class TimelineTests(unittest.TestCase):
    def test_retime_captions_and_keep_both_languages(self):
        cues = [{'start': 1, 'end': 2, 'text': '一', 'english': 'one'},
                {'start': 7, 'end': 8, 'text': '二', 'english': 'two'}]
        result = map_captions(cues, [[0, 3], [6, 10]])
        self.assertEqual((result[1]['start'], result[1]['end']), (4, 5))
        self.assertEqual(result[1]['english'], 'two')
        self.assertEqual(cues[1]['start'], 7)

    def test_partial_spoken_caption_cannot_be_guessed(self):
        with self.assertRaisesRegex(WorkflowError, '切点穿过字幕'):
            map_captions([{'start': 1, 'end': 3, 'text': '完整句子'}], [[0, 2]])

    def test_ranges_reject_nan_overlap_reordering_and_empty(self):
        for keep in ([], [[0, float('nan')]], [[0, 4], [3, 5]], [[5, 6], [1, 2]], [[0, 20]], [[False, 1]]):
            with self.subTest(keep=keep), self.assertRaises(WorkflowError):
                validate_keep(keep, 10)

    def test_srt_bom_multiline_round_trip(self):
        text = '\ufeff1\r\n00:00:01,120 --> 00:00:02,345\r\n你好\r\nworld\r\n'
        cues = parse_srt(text)
        self.assertEqual(cues[0]['start'], 1.12)
        self.assertEqual(cues[0]['text'], '你好\nworld')
        self.assertEqual(parse_srt(to_srt(cues)), cues)
        with self.assertRaises(WorkflowError):
            parse_srt('1\n00:99:00,000 --> 01:00:00,000\nwrong')


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.workspace = Workspace(Path(cls.tmp.name) / 'projects')
        cls.p = demo(cls.workspace)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_export_actual_media_and_caption_clocks(self):
        p = self.p
        source_hash = digest(self.workspace.source(p))
        record = self.workspace.export(p['id'])
        folder = self.workspace.folder(p['id']) / 'exports' / record['id']
        meta = probe(folder / 'video.mp4')
        self.assertAlmostEqual(meta['duration'], 3.4, delta=.15)
        self.assertEqual((meta['width'], meta['height']), (360, 640))
        self.assertTrue(meta['has_audio'])
        self.assertEqual(digest(self.workspace.source(p)), source_hash)
        self.assertEqual(record['video_sha256'], digest(folder / 'video.mp4'))
        cues = parse_srt((folder / 'captions.srt').read_text(encoding='utf-8'))
        english = parse_srt((folder / 'english.srt').read_text(encoding='utf-8'))
        self.assertEqual((cues[1]['start'], cues[1]['end']), (1.8, 3.0))
        self.assertEqual(english[1]['text'], 'Captions follow the edit')
        self.assertTrue((folder / 'cover.png').stat().st_size > 100)
        self.assertTrue(record['verified']['full_decode'])
        self.assertFalse((folder / 'fonts').exists(), 'Local font binaries must not ship with exports')

    def test_conflict_and_history(self):
        p = self.workspace.create(self.workspace.source(self.p), 'revision test')
        original = digest(self.workspace.folder(p['id']) / 'project.json')
        p['edit']['keep'] = [[0, 3]]
        self.workspace.update(p['id'], p['edit'], expected_hash=original)
        with self.assertRaisesRegex(WorkflowError, '已被其他操作更新'):
            self.workspace.update(p['id'], p['edit'], expected_hash=original)
        self.assertEqual(len(list((self.workspace.folder(p['id']) / 'history').glob('*.json'))), 1)

    def test_silence_analysis_does_not_apply_cuts(self):
        p = self.workspace.load(self.p['id'])
        before = p['edit']
        proposals = self.workspace.analyze(p['id'])
        self.assertEqual(before, self.workspace.load(p['id'])['edit'])
        self.assertIsInstance(proposals, list)

    def test_tampered_source_is_rejected(self):
        p = self.workspace.create(self.workspace.source(self.p), 'hash test')
        (self.workspace.folder(p['id']) / p['source']['file']).write_bytes(b'changed')
        with self.assertRaisesRegex(WorkflowError, '哈希改变'):
            self.workspace.export(p['id'], 'none')

    def test_video_without_audio_can_export(self):
        source = Path(self.tmp.name) / 'silent.mp4'
        run(['-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=320x180:r=25:d=1', '-c:v', 'libx264', source])
        p = self.workspace.create(source, 'no audio')
        result = self.workspace.export(p['id'], 'none')
        self.assertFalse(result['media']['has_audio'])
        with self.assertRaisesRegex(WorkflowError, '没有音轨'):
            self.workspace.analyze(p['id'])

    def test_ai_never_runs_without_explicit_opt_in(self):
        with patch.object(ai, 'request') as call:
            with self.assertRaises(WorkflowError):
                ai.perform(self.workspace, self.p['id'], 'transcribe')
            call.assert_not_called()

    def test_ai_translation_keeps_timestamps_and_validates_ids(self):
        p = self.workspace.create(self.workspace.source(self.p), 'AI fixture')
        p['edit']['captions'] = [{'start': 0, 'end': 1, 'text': '你好', 'english': ''}]
        self.workspace.persist(p)
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'unit-test-only', 'OPENAI_TEXT_MODEL': 'fixture-model'}):
            with patch.object(ai, 'request', return_value={'output':[{'type':'message','content':[{'type':'output_text','text':'{"translations":[{"id":0,"english":"Hello"}]}'}]}]}) as call:
                result = ai.perform(self.workspace, p['id'], 'translate', allow_paid=True)
                sent = json.loads(call.call_args.args[1])
                self.assertFalse(sent['store'])
                self.assertEqual(result['edit']['captions'][0], {'start':0,'end':1,'text':'你好','english':'Hello'})
            with patch.object(ai, 'text_json', return_value={'translations':[{'id':99,'english':'bad'}]}):
                with self.assertRaises(WorkflowError):
                    ai.perform(self.workspace, p['id'], 'translate', allow_paid=True)
                self.assertEqual(self.workspace.load(p['id'])['edit']['captions'][0]['english'], 'Hello')


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.workspace = Workspace(cls.tmp.name)
        cls.project = demo(cls.workspace)
        cls.server = StudioServer(cls.workspace, 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = 'http://127.0.0.1:' + str(cls.server.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.close()
        cls.tmp.cleanup()

    def get(self, path, headers=None):
        req = urllib.request.Request(self.base + path, headers=headers or {})
        return urllib.request.urlopen(req, timeout=10)

    def test_api_rejects_missing_token_and_wrong_origin(self):
        for headers in ({}, {'X-Studio-Token': self.server.token, 'Origin': 'https://external.invalid'},
                        {'Host': 'external.invalid', 'X-Studio-Token': self.server.token}):
            with self.subTest(headers=headers), self.assertRaises(urllib.error.HTTPError) as context:
                self.get('/api/projects', headers)
            self.assertEqual(context.exception.code, 403)

    def test_static_page_and_authenticated_api(self):
        with self.get('/') as response:
            self.assertIn('剪辑工作台', response.read().decode())
            self.assertIn("frame-ancestors 'none'", response.headers['Content-Security-Policy'])
        with self.get('/api/projects', {'X-Studio-Token': self.server.token}) as response:
            self.assertEqual(json.load(response)['projects'][0]['id'], self.project['id'])

    def test_source_range_and_private_path_restriction(self):
        source = self.workspace.source(self.project)
        url = '/media/' + self.project['id'] + '/source?token=' + self.server.token
        with self.get(url, {'Range': 'bytes=0-31'}) as response:
            self.assertEqual(response.status, 206)
            self.assertEqual(response.read(), source.read_bytes()[:32])
        with self.assertRaises(urllib.error.HTTPError):
            self.get('/media/' + self.project['id'] + '/exports/unknown/project.json?token=' + self.server.token)

    def test_api_paid_confirmation_is_boolean(self):
        req = urllib.request.Request(self.base+'/api/projects/'+self.project['id']+'/ai',
              data=b'{"action":"transcribe","allow_paid":"yes"}',
              headers={'X-Studio-Token':self.server.token,'Content-Type':'application/json'})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == '__main__':
    unittest.main()
