# Use as a Codex Skill

The reusable skill is [`codex-video-editing`](../.agents/skills/codex-video-editing/SKILL.md). It is MIT licensed and operates the portable local editor. The private reference workflow's animations, voice cloning and hosted account are not bundled.

## Install

In Codex, ask:

> Use skill-installer to install https://github.com/wyzlucky/codex-video-workflow/tree/main/.agents/skills/codex-video-editing

The installed skill is available on the next turn. Alternatively, clone this repository and work inside it so Codex can discover `.agents/skills/codex-video-editing`. The Python application is a separate dependency: follow the repository quick start, or ask Codex to prepare an isolated environment for this project.

## Try it

> Use $codex-video-editing to run the synthetic demo in a new workspace and export an MP4 without using paid AI.

Then try your own video:

> Use $codex-video-editing with my local video. Preserve the source, use the original framing, apply only the keep ranges I provide, and export captions and an MP4. Ask before any paid API request.

Use absolute local paths when identifying your files. Never paste access tokens or API keys into public issues.

## 中文说明

在 Codex 中发送：“使用 skill-installer 安装 https://github.com/wyzlucky/codex-video-workflow/tree/main/.agents/skills/codex-video-editing”。安装后下一轮对话即可使用。

先试：“使用 $codex-video-editing，在新工作区运行合成示例并导出，不调用付费 AI。”

Skill 是让 AI 操作开源剪辑程序的说明；Python 程序需另外安装。公开版本支持明确的剪切范围、构图、字幕和导出，未包含私人工作台的动画模板、声音克隆和服务器账户。GitHub 发布不代表已收录到官方精选目录。
