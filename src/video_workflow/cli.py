import argparse
import json
from pathlib import Path
import sys
import subprocess
import hashlib

from .core import WorkflowError, Workspace, demo, digest


def main():
    parser = argparse.ArgumentParser(description='本地视频剪辑工作流；不自动调用付费服务。')
    parser.add_argument('--version', action='version', version='%(prog)s 0.1.0')
    parser.add_argument('--workspace', default='data', help='素材和输出目录；不要提交到 GitHub')
    commands = parser.add_subparsers(dest='command', required=True)
    serve = commands.add_parser('serve', help='打开本地网页工作台')
    serve.add_argument('--port', type=int, default=8765)
    serve.add_argument('--no-browser', action='store_true')
    commands.add_parser('demo', help='创建无私人素材的四秒示例')
    commands.add_parser('list', help='列出本地项目')
    init = commands.add_parser('init', help='导入本地视频')
    init.add_argument('file', type=Path)
    init.add_argument('--title', default='新视频')
    for name in ('show', 'analyze', 'export', 'update', 'ai'):
        cmd = commands.add_parser(name)
        cmd.add_argument('id')
        if name == 'export':
            cmd.add_argument('--burn', choices=['text', 'english', 'none'], default='text')
        elif name == 'update':
            cmd.add_argument('--plan', type=Path, required=True, help='包含 keep/aspect/fit/captions 的 JSON')
            cmd.add_argument('--expected-hash', required=True, help='show 返回的 project_hash，防止覆盖新版本')
        elif name == 'ai':
            cmd.add_argument('action', choices=['transcribe', 'translate', 'storyboard'])
            cmd.add_argument('--allow-paid', action='store_true', help='允许本次向 OpenAI 传输素材/文字并产生费用')
    args = parser.parse_args()
    try:
        workspace = Workspace(args.workspace)
        if args.command == 'serve':
            from .server import serve
            serve(workspace, args.port, not args.no_browser)
            return
        if args.command == 'demo':
            result = demo(workspace)
        elif args.command == 'list':
            result = workspace.list()
        elif args.command == 'init':
            result = workspace.create(args.file, args.title)
        elif args.command == 'show':
            raw = (workspace.folder(args.id) / 'project.json').read_bytes()
            result = {'project': json.loads(raw), 'project_hash': hashlib.sha256(raw).hexdigest()}
        elif args.command == 'update':
            result = workspace.update(args.id, json.loads(args.plan.read_text(encoding='utf-8')), expected_hash=args.expected_hash)
        elif args.command == 'analyze':
            result = workspace.analyze(args.id)
        elif args.command == 'export':
            result = workspace.export(args.id, args.burn)
        else:
            from .ai import perform
            result = perform(workspace, args.id, args.action, allow_paid=args.allow_paid)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (WorkflowError, OSError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        print(f'未完成：{exc}', file=sys.stderr)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
