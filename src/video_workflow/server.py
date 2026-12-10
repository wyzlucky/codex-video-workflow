"""Loopback-only, token-protected local UI. Not a public hosting service."""
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
from urllib.parse import parse_qs, urlsplit
import webbrowser

from .core import WorkflowError, demo, digest, parse_srt

MAX_UPLOAD = 2 * 1024**3
MAX_JSON = 4 * 1024**2
STATIC = Path(__file__).with_name('static')


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, workspace, port):
        super().__init__(('127.0.0.1', port), Handler)
        self.workspace = workspace
        self.token = secrets.token_urlsafe(32)
        self.jobs = {}
        self.jobs_lock = threading.Lock()
        # One render / AI call at a time, so browser double-clicks cannot multiply spend.
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.active = False

    def close(self):
        self.pool.shutdown(wait=True, cancel_futures=True)
        self.server_close()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *_):
        # Avoid logging video URLs, session tokens or project names.
        pass

    @property
    def workspace(self):
        return self.server.workspace

    def send(self, status, payload, content_type='application/json; charset=utf-8'):
        raw = json.dumps(payload, ensure_ascii=False).encode() if isinstance(payload, (dict, list)) else payload
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' blob:; media-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def guard(self, *, authenticate=True):
        port = self.server.server_address[1]
        allowed = {f'127.0.0.1:{port}', f'localhost:{port}'}
        if self.headers.get('Host') not in allowed:
            raise PermissionError('仅允许本机访问。')
        origin = self.headers.get('Origin')
        if origin and origin not in {'http://' + h for h in allowed}:
            raise PermissionError('来源校验失败。')
        if authenticate:
            token = self.headers.get('X-Studio-Token', '')
            if self.command in ('GET', 'HEAD') and self.path.startswith('/media/'):
                token = parse_qs(urlsplit(self.path).query).get('token', [''])[0]
            if not secrets.compare_digest(token, self.server.token):
                raise PermissionError('访问凭证无效，请使用启动终端打印的完整地址。')

    def json_body(self):
        try:
            size = int(self.headers.get('Content-Length', 0))
        except ValueError:
            raise WorkflowError('请求长度无效。') from None
        if not 0 < size <= MAX_JSON:
            raise WorkflowError('请求过大或为空。')
        body = json.loads(self.rfile.read(size))
        if not isinstance(body, dict):
            raise WorkflowError('请求应为 JSON 对象。')
        return body

    def project(self, project_id):
        folder = self.workspace.folder(project_id)
        # One atomic read provides the content and hash for the same snapshot.
        raw = (folder / 'project.json').read_bytes()
        import hashlib
        return {'project': json.loads(raw), 'project_hash': hashlib.sha256(raw).hexdigest()}

    def do_GET(self):
        try:
            path = urlsplit(self.path).path
            self.guard(authenticate=path not in ('/', '/app.js', '/style.css'))
            if path in ('/', '/app.js', '/style.css'):
                filename = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css'}[path]
                self.send(200, (STATIC / filename).read_bytes(), {'/': 'text/html; charset=utf-8', '/app.js': 'text/javascript; charset=utf-8', '/style.css': 'text/css; charset=utf-8'}[path])
            elif path == '/api/projects':
                self.send(200, {'projects': self.workspace.list(), 'ai': {
                    'key_configured': bool(os.environ.get('OPENAI_API_KEY')),
                    'text_model': os.environ.get('OPENAI_TEXT_MODEL', '')}})
            elif re.fullmatch('/api/projects/[0-9a-f]{32}', path):
                self.send(200, self.project(path.rsplit('/', 1)[1]))
            elif re.fullmatch('/api/jobs/[0-9a-f]{32}', path):
                with self.server.jobs_lock:
                    self.send(200, self.server.jobs.get(path.rsplit('/', 1)[1], {'status': 'missing'}))
            elif path.startswith('/media/'):
                self.media(path)
            else:
                self.send(404, {'error': '页面不存在。'})
        except PermissionError as exc:
            self.send(403, {'error': str(exc)})
        except (WorkflowError, OSError, ValueError) as exc:
            self.send(400, {'error': str(exc)})

    def media(self, path):
        parts = path.split('/')[2:]
        if len(parts) not in (2, 4):
            raise WorkflowError('素材路径无效。')
        project_id = parts[0]
        p = self.workspace.load(project_id)
        folder = self.workspace.folder(project_id)
        if len(parts) == 2 and parts[1] == 'source':
            file = folder / p['source']['file']
        elif len(parts) == 4 and parts[1] == 'exports':
            revision, name = parts[2:]
            if revision not in {e['id'] for e in p['exports']} or name not in {
                'video.mp4', 'cover.png', 'captions.srt', 'english.srt', 'manifest.json'}:
                raise WorkflowError('输出文件不存在。')
            file = folder / 'exports' / revision / name
        else:
            raise WorkflowError('素材路径无效。')
        size, start, end = file.stat().st_size, 0, file.stat().st_size - 1
        byte_range = self.headers.get('Range')
        status = 200
        if byte_range:
            m = re.fullmatch(r'bytes=(\d+)-(\d*)', byte_range)
            if not m:
                self.send(416, {'error': '不支持此范围。'})
                return
            start = int(m[1])
            end = min(int(m[2]) if m[2] else end, end)
            if not 0 <= start <= end < size:
                self.send(416, {'error': '文件范围越界。'})
                return
            status = 206
        self.send_response(status)
        self.send_header('Content-Type', mimetypes.guess_type(file.name)[0] or 'application/octet-stream')
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end - start + 1))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if status == 206:
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.end_headers()
        with file.open('rb') as stream:
            stream.seek(start)
            remaining = end - start + 1
            while remaining:
                chunk = stream.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def do_POST(self):
        # A failed POST closes the connection; unread bodies cannot become a second request.
        self.close_connection = True
        try:
            self.guard()
            path = urlsplit(self.path).path
            if path == '/api/upload':
                self.upload()
                return
            data = self.json_body()
            if path == '/api/demo':
                self.start_job(lambda: demo(self.workspace)['id'])
                return
            m = re.fullmatch(r'/api/projects/([0-9a-f]{32})/(save|srt|analyze|export|ai)', path)
            if not m:
                self.send(404, {'error': '操作不存在。'})
                return
            project_id, action = m.groups()
            self.workspace.folder(project_id)
            if action == 'save':
                self.workspace.update(project_id, data['edit'], expected_hash=data['project_hash'])
                self.send(200, self.project(project_id))
            elif action == 'srt':
                p = self.workspace.load(project_id)
                cues = parse_srt(data['srt'])
                if data.get('language') == 'english':
                    base = p['edit']['captions']
                    if len(base) != len(cues) or any(abs(a['start']-b['start']) > .001 or abs(a['end']-b['end']) > .001 for a, b in zip(base, cues)):
                        raise WorkflowError('英文 SRT 的条数、时间必须与原文 SRT 一致。')
                    p['edit']['captions'] = [{**a, 'english': b['text']} for a, b in zip(base, cues)]
                else:
                    p['edit']['captions'] = cues
                self.workspace.update(project_id, p['edit'], expected_hash=data['project_hash'])
                self.send(200, self.project(project_id))
            elif action == 'analyze':
                self.start_job(lambda: self.workspace.analyze(project_id))
            elif action == 'export':
                self.start_job(lambda: self.workspace.export(project_id, data.get('burn', 'text'))['id'])
            else:
                from .ai import perform
                # An actual JSON boolean is required; strings cannot opt in.
                if data.get('allow_paid') is not True:
                    raise WorkflowError('请勾选本次付费调用及数据传输确认。')
                self.start_job(lambda: perform(self.workspace, project_id, data.get('action'), allow_paid=True)['id'])
        except PermissionError as exc:
            self.send(403, {'error': str(exc)})
        except (WorkflowError, ValueError, KeyError, OSError) as exc:
            self.send(400, {'error': str(exc)})

    def upload(self):
        query = parse_qs(urlsplit(self.path).query)
        name = query.get('name', ['video.mp4'])[0]
        suffix = Path(name).suffix.lower()
        if suffix not in ('.mp4', '.mov', '.mkv', '.webm', '.m4v'):
            raise WorkflowError('不支持此视频格式。')
        size = int(self.headers.get('Content-Length', '0'))
        if not 0 < size <= MAX_UPLOAD:
            raise WorkflowError('请选择不超过 2 GiB 的视频。')
        if self.server.active:
            raise WorkflowError('请等待当前处理完成后再导入。')
        with tempfile.TemporaryDirectory(prefix='video-import-') as directory:
            file = Path(directory) / ('upload' + suffix)
            remaining = size
            self.connection.settimeout(120)
            with file.open('wb') as stream:
                while remaining:
                    chunk = self.rfile.read(min(1024 * 1024, remaining))
                    if not chunk:
                        raise WorkflowError('视频上传中断。')
                    stream.write(chunk)
                    remaining -= len(chunk)
            p = self.workspace.create(file, Path(name).stem)
        self.send(201, self.project(p['id']))

    def start_job(self, work):
        import uuid
        with self.server.jobs_lock:
            if self.server.active:
                raise WorkflowError('已有处理任务，请等待完成，避免重复提交。')
            job_id = uuid.uuid4().hex
            self.server.active = True
            self.server.jobs[job_id] = {'status': 'running'}
        def execute():
            try:
                value = work()
                result = {'status': 'done', 'result': value}
            except Exception as exc:
                result = {'status': 'failed', 'error': str(exc)}
            with self.server.jobs_lock:
                self.server.jobs[job_id] = result
                self.server.active = False
        self.server.pool.submit(execute)
        self.send(202, {'job_id': job_id})


def serve(workspace, port=8765, open_browser=True):
    server = StudioServer(workspace, port)
    actual_port = server.server_address[1]
    url = f'http://127.0.0.1:{actual_port}/#token={server.token}'
    print('本地工作台（访问地址包含临时凭证，请勿分享）：\n' + url, flush=True)
    print('素材目录：' + str(workspace.root), flush=True)
    print('按 Ctrl+C 退出。AI 默认不运行；只有明确确认的操作才会调用。', flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.close()
