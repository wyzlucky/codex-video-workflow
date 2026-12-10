"""Local projects, explicit edit decisions, timeline mapping and verified exports."""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import uuid


class WorkflowError(ValueError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def ffmpeg():
    custom = os.environ.get('VIDEO_FFMPEG')
    if custom:
        if not Path(custom).is_file():
            raise WorkflowError('VIDEO_FFMPEG 必须指向 FFmpeg 可执行文件。')
        return custom
    installed = shutil.which('ffmpeg')
    if installed:
        return installed
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        raise WorkflowError('请安装项目依赖，或安装 FFmpeg 并放入 PATH。') from None


def run(args, *, cwd=None, timeout=7200):
    proc = subprocess.run([ffmpeg(), '-nostdin', '-hide_banner', *map(str, args)],
                          cwd=cwd, capture_output=True, text=True, encoding='utf-8',
                          errors='replace', timeout=timeout)
    if proc.returncode:
        raise WorkflowError('FFmpeg 处理失败：\n' + proc.stderr[-3500:])
    return proc


def probe(path):
    """Use ffprobe JSON when available; bundled FFmpeg provides a fallback."""
    exe = shutil.which('ffprobe')
    if exe:
        p = subprocess.run([exe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)],
                           capture_output=True, text=True, timeout=60)
        if p.returncode:
            raise WorkflowError('无法读取视频。')
        info = json.loads(p.stdout)
        videos = [s for s in info['streams'] if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic')]
        if not videos:
            raise WorkflowError('素材没有视频轨。')
        v = videos[0]
        num, den = v.get('avg_frame_rate', '0/1').split('/')
        result = {'width': int(v['width']), 'height': int(v['height']),
                  'duration': float(info['format']['duration']),
                  'fps': float(num) / float(den) if float(den) else 0,
                  'has_audio': any(s['codec_type'] == 'audio' for s in info['streams'])}
        rotation = float(v.get('tags', {}).get('rotate', 0))
        for data in v.get('side_data_list', []):
            rotation = float(data.get('rotation', rotation))
        if abs(rotation) % 180 == 90:
            result['width'], result['height'] = result['height'], result['width']
    else:
        import imageio_ffmpeg
        reader = imageio_ffmpeg.read_frames(str(path), output_params=['-frames:v', '1'])
        try:
            meta = next(reader)
        except (OSError, RuntimeError) as exc:
            raise WorkflowError('无法读取视频，请使用完整的 MP4/MOV 文件。') from exc
        finally:
            reader.close()
        p = subprocess.run([ffmpeg(), '-hide_banner', '-i', str(path)], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=60)
        result = {'width': meta['size'][0], 'height': meta['size'][1],
                  'duration': float(meta['duration']), 'fps': float(meta['fps']),
                  'has_audio': bool(re.search(r'Stream #.*Audio:', p.stderr))}
    if not math.isfinite(result['duration']) or result['duration'] <= 0:
        raise WorkflowError('素材没有可用时长。请先转换成完整 MP4。')
    return result


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise WorkflowError('时间必须是有限的秒数。')
    return float(value)


def validate_keep(keep, duration):
    if not isinstance(keep, list) or not keep or len(keep) > 100:
        raise WorkflowError('请提供 1–100 段保留范围。')
    result = []
    previous = 0.0
    for pair in keep:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise WorkflowError('保留范围格式为 [[开始秒,结束秒], ...]。')
        a, b = map(number, pair)
        if a < previous or not 0 <= a < b <= duration + .001 or b - a < .04:
            raise WorkflowError('保留范围须按原片时间排序，不重叠、不越界，每段至少 0.04 秒。')
        result.append([a, min(b, duration)])
        previous = b
    return result


def validate_captions(captions, duration):
    if not isinstance(captions, list) or len(captions) > 20000:
        raise WorkflowError('字幕应是列表，最多 20000 条。')
    result = []
    previous = 0.0
    for item in captions:
        if not isinstance(item, dict):
            raise WorkflowError('字幕项格式错误。')
        a, b = number(item.get('start')), number(item.get('end'))
        text, english = item.get('text', ''), item.get('english', '')
        if not isinstance(text, str) or not isinstance(english, str) or not text.strip():
            raise WorkflowError('每条字幕都需要原文 text，英文 english 可以留空。')
        if len(text) > 500 or len(english) > 1000 or any(ord(c) < 32 and c not in '\n\t' for c in text + english):
            raise WorkflowError('字幕过长或含控制字符。')
        if a < previous - .001 or not 0 <= a < b <= duration + .05:
            raise WorkflowError('字幕时间须排序、不重叠，且在原片时长内。')
        result.append({'start': a, 'end': min(b, duration), 'text': text.strip(), 'english': english.strip()})
        previous = b
    return result


def validate_edit(edit, duration):
    if not isinstance(edit, dict):
        raise WorkflowError('剪辑方案必须是对象。')
    keep = validate_keep(edit.get('keep'), duration)
    aspect, fit = edit.get('aspect', 'original'), edit.get('fit', 'fit')
    if aspect not in ('original', '16:9', '9:16') or fit not in ('fit', 'fill'):
        raise WorkflowError('画幅或构图模式无效。')
    return {'keep': keep, 'aspect': aspect, 'fit': fit,
            'captions': validate_captions(edit.get('captions', []), duration)}


def map_captions(captions, keep):
    """Reject partial cue removal: segment text cannot be inferred at a cut."""
    result, offset = [], 0.0
    for a, b in keep:
        for cue in captions:
            if cue['end'] <= a + .001 or cue['start'] >= b - .001:
                continue
            if cue['start'] < a - .001 or cue['end'] > b + .001:
                raise WorkflowError(f"切点穿过字幕“{cue['text'][:24]}”。请先在原片时间轴拆分/修正这条字幕，避免保留错误文字。")
            result.append({**cue, 'start': offset + max(0, cue['start'] - a),
                           'end': offset + min(b - a, cue['end'] - a)})
        offset += b - a
    return result


def srt_time(t):
    ms = round(t * 1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'


def to_srt(captions, language='text'):
    blocks = []
    for cue in captions:
        text = cue.get(language, '').strip()
        if text:
            blocks.append(f"{len(blocks)+1}\n{srt_time(cue['start'])} --> {srt_time(cue['end'])}\n{text}")
    return '\n\n'.join(blocks) + ('\n' if blocks else '')


def parse_srt(text):
    result = []
    pattern = r'(\d{1,3}):(\d{2}):(\d{2})[,.](\d{3})'
    def clock(match):
        h, m, s, ms = map(int, match)
        if m > 59 or s > 59:
            raise WorkflowError('SRT 分钟和秒必须小于 60。')
        return h * 3600 + m * 60 + s + ms / 1000
    for block in re.split(r'\n\s*\n', text.replace('\r\n', '\n').strip().lstrip('\ufeff')):
        if not block.strip():
            continue
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines = lines[1:]
        if len(lines) < 2:
            raise WorkflowError('SRT 缺少时间或字幕文字。')
        m = re.fullmatch(pattern + r'\s*-->\s*' + pattern, lines[0].strip())
        if not m:
            raise WorkflowError('SRT 时间格式应为 00:00:01,000 --> 00:00:02,000。')
        groups = m.groups()
        result.append({'start': clock(groups[:4]), 'end': clock(groups[4:]),
                       'text': '\n'.join(lines[1:]), 'english': ''})
    return result


def escape_ass(text):
    return text.replace('\\', '／').replace('{', '（').replace('}', '）').replace('\r', '').replace('\n', r'\N')


def write_ass(path, captions, width, height, language, font=None):
    size = max(14, round(min(width, height) * .052))
    margin = round(height * .13)
    font = os.environ.get('VIDEO_FONT', font or 'Arial').replace(',', ' ').replace('\n', ' ')
    lines = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {width}', f'PlayResY: {height}',
             'WrapStyle: 0', 'ScaledBorderAndShadow: yes', '[V4+ Styles]',
             'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
             f'Style: Default,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00202020,&H00000000,0,0,0,0,100,100,0,0,1,1.5,0,2,{round(width*.07)},{round(width*.07)},{margin},1',
             '[Events]', 'Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
    def stamp(t):
        cs = round(t * 100)
        return f'{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}'
    for cue in captions:
        if cue.get(language):
            lines.append(f"Dialogue: 0,{stamp(cue['start'])},{stamp(cue['end'])},Default,,0,0,0,,{escape_ass(cue[language])}")
    Path(path).write_text('\n'.join(lines) + '\n', encoding='utf-8')


def prepare_font(folder):
    """Load a readable local font explicitly; never ship its binary in the export."""
    directory = folder / 'fonts'
    directory.mkdir()
    override = os.environ.get('VIDEO_FONT_FILE')
    candidates = [(Path(override), os.environ.get('VIDEO_FONT', 'Arial'))] if override else [
        (Path('/System/Library/Fonts/STHeiti Medium.ttc'), 'Heiti SC'),
        (Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'msyh.ttc', 'Microsoft YaHei'),
        (Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'), 'Noto Sans CJK SC'),
        (Path('/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc'), 'Noto Sans CJK SC'),
    ]
    for file, family in candidates:
        if file.is_file():
            if file.suffix.lower() not in ('.ttf', '.otf', '.ttc'):
                raise WorkflowError('VIDEO_FONT_FILE 应是 TTF、OTF 或 TTC 字体文件。')
            shutil.copyfile(file, directory / ('local-font' + file.suffix.lower()))
            return {'family': os.environ.get('VIDEO_FONT', family), 'sha256': digest(file)}
    if override:
        raise WorkflowError('VIDEO_FONT_FILE 指向的字体不存在。')
    return {'family': os.environ.get('VIDEO_FONT', 'Arial'), 'sha256': None}


class Workspace:
    def __init__(self, root='data'):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def folder(self, project_id):
        if not re.fullmatch(r'[0-9a-f]{32}', project_id):
            raise WorkflowError('项目编号格式无效。')
        path = self.root / project_id
        if not (path / 'project.json').is_file():
            raise WorkflowError('找不到项目。')
        return path

    def load(self, project_id):
        return json.loads((self.folder(project_id) / 'project.json').read_text(encoding='utf-8'))

    def list(self):
        projects = []
        for path in sorted(self.root.glob('*/project.json')):
            p = json.loads(path.read_text(encoding='utf-8'))
            projects.append({k: p[k] for k in ('id', 'title', 'created_at')})
        return sorted(projects, key=lambda p: p['created_at'], reverse=True)

    @contextmanager
    def lock(self, project_id):
        lock = self.folder(project_id) / '.busy'
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise WorkflowError('此项目正在处理。若进程异常退出，请确认任务已停止后移除项目目录中的 .busy 文件。') from None
        try:
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            yield
        finally:
            lock.unlink(missing_ok=True)

    def persist(self, p):
        save(self.folder(p['id']) / 'project.json', p)

    def source(self, p):
        source = self.folder(p['id']) / p['source']['file']
        if digest(source) != p['source']['sha256']:
            raise WorkflowError('原片哈希改变，请创建新项目；不会套用旧字幕或剪辑方案。')
        return source

    def create(self, source, title='新视频'):
        source = Path(source).resolve()
        if not source.is_file() or source.suffix.lower() not in ('.mp4', '.mov', '.mkv', '.webm', '.m4v'):
            raise WorkflowError('请选择本地 MP4、MOV、MKV、WebM 或 M4V 视频。')
        project_id = uuid.uuid4().hex
        folder = self.root / project_id
        folder.mkdir()
        try:
            target = folder / ('source' + source.suffix.lower())
            shutil.copy2(source, target)
            info = probe(target)
            p = {'schema_version': 1, 'id': project_id, 'title': str(title)[:200], 'created_at': now(),
                 'source': {'file': target.name, 'sha256': digest(target), **info},
                 'edit': {'keep': [[0, info['duration']]], 'aspect': 'original', 'fit': 'fit', 'captions': []},
                 'suggestions': [], 'storyboard': [], 'exports': []}
            save(folder / 'project.json', p)
            return p
        except BaseException:
            shutil.rmtree(folder)
            raise

    def update(self, project_id, edit, *, expected_hash):
        with self.lock(project_id):
            p = self.load(project_id)
            self.source(p)
            actual = digest(self.folder(project_id) / 'project.json')
            if expected_hash != actual:
                raise WorkflowError('项目已被其他操作更新，请刷新后重试。')
            checked = validate_edit(edit, p['source']['duration'])
            map_captions(checked['captions'], checked['keep'])
            save(self.folder(project_id) / 'history' / (uuid.uuid4().hex + '.json'), p)
            p['edit'] = checked
            self.persist(p)
            return p

    def analyze(self, project_id):
        with self.lock(project_id):
            p = self.load(project_id)
            source = self.source(p)
            if not p['source']['has_audio']:
                raise WorkflowError('此视频没有音轨，不能分析静音。')
            process = run(['-i', source, '-vn', '-af', 'silencedetect=n=-35dB:d=0.5', '-f', 'null', '-'])
            start, proposals = None, []
            events = re.findall(r'silence_(start|end):\s*([\d.]+)', process.stderr)
            for kind, value in events:
                if kind == 'start':
                    start = float(value)
                elif start is not None:
                    a, b = max(0, start + .18), min(p['source']['duration'], float(value) - .18)
                    if b - a >= .2:
                        proposals.append({'start': round(a, 3), 'end': round(b, 3), 'kind': 'silence',
                                          'reason': '低音量候选范围；可能是有意义的停顿，需听原声确认。'})
                    start = None
            p['suggestions'] = proposals
            self.persist(p)
            return proposals

    def export(self, project_id, burn='text'):
        if burn not in ('text', 'english', 'none'):
            raise WorkflowError('字幕选项无效。')
        with self.lock(project_id):
            p = self.load(project_id)
            source = self.source(p)
            edit = validate_edit(p['edit'], p['source']['duration'])
            captions = map_captions(edit['captions'], edit['keep'])
            if burn == 'english' and any(not c['english'] for c in captions):
                raise WorkflowError('有字幕缺少英文翻译，请补全后再导出英文版。')
            if burn != 'none' and not captions:
                raise WorkflowError('没有字幕。请先导入/填写字幕，或选择不烧录字幕。')
            width, height = {'16:9': (1920, 1080), '9:16': (1080, 1920)}.get(edit['aspect'],
                           (p['source']['width'] // 2 * 2, p['source']['height'] // 2 * 2))
            audio = p['source']['has_audio']
            graph, inputs = [], []
            for i, (a, b) in enumerate(edit['keep']):
                graph.append(f'[0:v:0]trim=start={a:.6f}:end={b:.6f},setpts=PTS-STARTPTS[v{i}]')
                if audio:
                    graph.append(f'[0:a:0]atrim=start={a:.6f}:end={b:.6f},asetpts=PTS-STARTPTS[a{i}]')
                inputs.append(f'[v{i}]' + (f'[a{i}]' if audio else ''))
            graph.append(''.join(inputs) + f'concat=n={len(inputs)}:v=1:a={int(audio)}[cut]' + ('[sound]' if audio else ''))
            sizing = (f'scale={width}:{height}:force_original_aspect_ratio=decrease,'
                      f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2') if edit['fit'] == 'fit' else (
                      f'scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}')
            # An output-local safe filename avoids filtergraph path injection on all platforms.
            graph.append(f'[cut]{sizing},setsar=1' + (",ass=filename=captions.ass:fontsdir=fonts" if burn != 'none' else '') + '[picture]')
            revision = uuid.uuid4().hex
            parent = self.folder(project_id) / 'exports'
            parent.mkdir(exist_ok=True)
            temporary = Path(tempfile.mkdtemp(prefix='.render-', dir=parent))
            try:
                font_info = None
                if burn != 'none':
                    font_info = prepare_font(temporary)
                    write_ass(temporary / 'captions.ass', captions, width, height, burn, font_info['family'])
                (temporary / 'captions.srt').write_text(to_srt(captions), encoding='utf-8')
                (temporary / 'english.srt').write_text(to_srt(captions, 'english'), encoding='utf-8')
                (temporary / 'filter.txt').write_text(';\n'.join(graph), encoding='utf-8')
                output = temporary / 'video.mp4'
                args = ['-y', '-v', 'warning', '-i', source, '-filter_complex', ';'.join(graph), '-map', '[picture]']
                if audio:
                    args += ['-map', '[sound]', '-c:a', 'aac', '-b:a', '192k']
                args += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                         '-fps_mode', 'vfr', '-movflags', '+faststart', output]
                log = run(args, cwd=temporary)
                if 'failed to find any fallback with glyph' in log.stderr:
                    raise WorkflowError('字幕缺少可用字形。请安装中文字体，或用 VIDEO_FONT_FILE 指定本机字体文件，再重启导出。')
                shutil.rmtree(temporary / 'fonts', ignore_errors=True)
                (temporary / 'render.log').write_text(log.stderr, encoding='utf-8')
                run(['-v', 'error', '-xerror', '-i', output, '-map', '0:v:0', '-map', '0:a?', '-f', 'null', '-'])
                info = probe(output)
                expected = sum(b - a for a, b in edit['keep'])
                tolerance = max(.15, 2 / max(1, p['source']['fps']))
                if abs(info['duration'] - expected) > tolerance or info['has_audio'] != audio or (info['width'], info['height']) != (width, height):
                    raise WorkflowError('输出的时长、音轨或尺寸未通过校验。')
                run(['-y', '-v', 'error', '-ss', min(.3, expected / 2), '-i', output,
                     '-frames:v', '1', '-update', '1', temporary / 'cover.png'])
                record = {'id': revision, 'created_at': now(), 'source_sha256': p['source']['sha256'],
                          'video_sha256': digest(output), 'edit': edit, 'burn': burn,
                          'captions': captions, 'storyboard': p['storyboard'], 'media': info, 'font': font_info,
                          'verified': {'full_decode': True, 'duration_tolerance_seconds': tolerance},
                          'ffmpeg_version': run(['-version']).stdout.splitlines()[0]}
                save(temporary / 'manifest.json', record)
                os.rename(temporary, parent / revision)
                p['exports'].append({k: record[k] for k in ('id', 'created_at', 'video_sha256', 'media', 'burn')})
                self.persist(p)
                return record
            except BaseException:
                shutil.rmtree(temporary, ignore_errors=True)
                raise


def demo(workspace):
    """Four seconds of synthetic media. No uploads, accounts or AI calls."""
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / 'demo.mp4'
        run(['-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=360x640:rate=25:duration=4',
             '-f', 'lavfi', '-i', "aevalsrc=if(between(t\\,1.6\\,2.2)\\,0\\,0.15*sin(2*PI*440*t)):s=48000:d=4",
             '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', source])
        p = workspace.create(source, '四秒示例 · 无需 API')
    p['edit']['keep'] = [[0, 1.6], [2.2, 4]]
    p['edit']['captions'] = [{'start': .2, 'end': 1.4, 'text': '这是本地剪辑示例', 'english': 'A local editing demo'},
                             {'start': 2.4, 'end': 3.6, 'text': '字幕随剪辑同步', 'english': 'Captions follow the edit'}]
    workspace.persist(p)
    return p
