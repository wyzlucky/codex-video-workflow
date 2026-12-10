# Codex Video Workflow

[English](README.en.md) · [快速开始](#快速开始) · [真实案例](#真实案例原片与成片对照) · [迭代计划](ROADMAP.md) · [参考项目](docs/REFERENCES.md)

**一个本地运行、先复核再处理的视频剪辑工作流。** 从导入原片，到剪辑范围、构图、字幕、分镜建议和成片导出。可以用浏览器，也可以让 Codex 调用命令行操作。

> v0.1 是根据既有剪辑流程重新实现的独立入门版，不是原私有工作台的完整迁移。它不连接原服务器，不包含原私有源码、账户、素材或模型权重。基本剪辑和示例不需要 API；AI 功能单独选择、单独付费。参见[迁移范围](docs/MIGRATION.md)。

## 适合谁

适合有口播原片、希望自己复核剪辑点和字幕，并用浏览器或 Codex 操作的创作者。先用无需账户的四秒示例跑通，再导入自己的素材。

**当前版本：v0.1.0。** 基础剪辑本地运行；可选 AI 会向 OpenAI 发送音频或文字，并可能计费。高阶案例图形效果仍在[迭代计划](ROADMAP.md)中。

## 可以做什么

- 导入本机 MP4 / MOV / MKV / WebM / M4V，保留原片，检查源文件哈希。
- 分析低音量范围，提供静音候选；由人试听并决定保留范围，不自动删掉口误或停顿。
- 按明确保留的原片时间剪接，同步处理画面和原声。
- 保留原画幅，或输出 16:9 / 9:16；完整画面加黑边，或明确选择居中裁切。
- 导入、编辑原文/英文 SRT；字幕按剪辑同步到输出时间轴。切点穿过字幕时阻止导出，要求先修正字幕。
- 导出 H.264/AAC MP4、两种语言的 SRT、封面帧、带哈希和校验结果的 JSON 记录。
- 可选调用 OpenAI：原片语音转写、英文翻译、分镜方案。默认不调用，也不自动购买素材或发布视频。

**当前不包含：**逐字强制对齐、自动语义去重、人脸追踪、动画/贴纸合成、配乐混音、声音克隆、数字人、多人账户、线上托管或平台发布。分镜只是文字方案，不会自动插入画面。封面是普通视频截图，不是可编辑设计稿。

## 真实案例：原片与成片对照

![原片与成片总览：1 张原片与 5 张成片](docs/cases/finished-gallery.jpg)

[观看 24 秒同步对照](docs/cases/comparison-preview.mp4) · [查看原片与 5 张成片截图](docs/cases/FINISHED_GALLERY.md) · [案例说明](docs/CASES.md)

案例是用户提供的**原私有工作流效果参考**，并非独立版 v0.1 自动生成。中英同框字幕、章节导航、人物贴纸、信息图和人物小窗中，部分能力尚未迁移；请以上方功能范围为准。案例媒体不受代码 MIT 许可授权，见[媒体说明](docs/cases/LICENSE.txt)。

## 快速开始

需要 **Python 3.11 或更新版本**。在项目文件夹中打开终端。

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
video-workflow serve
```

Windows PowerShell（不要求更改执行策略）：

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\video-workflow.exe serve
```

安装会下载 `imageio-ffmpeg` 及其打包的 FFmpeg。也可优先使用已在 PATH 中的 FFmpeg，或设置 `VIDEO_FFMPEG` 为完整可执行文件路径。项目不要求单独安装 FFprobe；如安装了，会优先使用其 JSON 探测。

程序会打开仅本机可访问的网页。在左侧点 **体验四秒示例**，再点 **6 导出 → 开始本地导出**。这个示例使用合成色卡和声音，不需要任何账户，不产生 API 费用。

启动终端打印的完整地址包含临时访问凭证，只用于本机，不要分享。保持终端运行；按 Ctrl+C 退出。素材默认保存在当前目录的 `data/`，不进入 GitHub。

```bash
# 指定素材目录和端口
video-workflow --workspace "/path/to/my-videos" serve --port 8765
```

如需中文字幕，系统必须有可用的中文字体。应用会尝试加载本机可读的中文字体：macOS Heiti、Windows 微软雅黑、Linux Noto Sans CJK。Linux 若未安装，需先安装 Noto Sans CJK。也可设置 `VIDEO_FONT_FILE` 指向你自己的 `.ttf/.otf/.ttc` 文件，并用 `VIDEO_FONT` 指定字体家族。字体只临时用于本地渲染，不保存在导出目录或源码包。缺失字形时会阻止导出。

## 剪一条自己的视频

1. 点击「导入自己的视频」，等待复制和读取完成。网页导入上限 2 GiB。
2. 在「剪辑复核」填写保留的原片秒数范围，例如 `0–12.5`、`15–40`；可以试听，也可以先分析静音候选。
3. 在「构图」选择画幅；首次建议保留原画幅和完整画面。
4. 在「字幕」导入原文 SRT，或逐条填写。英文 SRT 的条数和时间必须与原文一致。也可以不添加字幕。
5. 「分镜」可跳过。AI 方案的素材来源、使用权、时间与画面效果需另行确认。
6. 「导出」选择原文、英文或不烧录字幕。完成后查看成片，下载视频和配套文件。

**所有编辑时间和导入 SRT 都对应原片，不是已经剪短的成片。** 输出 SRT 则使用成片时间。调整剪辑点不能自动推断半句话对应哪些文字；遇到阻止提示，请先在字幕中拆句、修正时间或修改切点。

保存方案不等于重新导出。历史成片不被覆盖；修改方案后须重新导出，才能看到新效果。

## 可选 AI 功能

不启用 AI 也能使用整个手动剪辑、字幕导入、导出流程。启用后数据会发送至 **OpenAI API**；API 调用按服务方计费，本项目不承诺费用或结果质量。没有自动重试，避免重复计费。

在**启动应用的终端环境中**配置：

```bash
export OPENAI_API_KEY="YOUR_API_KEY"
# 翻译与分镜才需要；替换为你的账号支持、且支持 Responses JSON 输出的模型 ID。
export OPENAI_TEXT_MODEL="YOUR_SUPPORTED_TEXT_MODEL"
video-workflow serve
```

Windows 使用 `$env:OPENAI_API_KEY="YOUR_API_KEY"` 及 `$env:OPENAI_TEXT_MODEL="YOUR_SUPPORTED_TEXT_MODEL"`，然后运行同一虚拟环境内的启动程序。占位符不是可用密钥。

- **转写**：当前固定使用 `whisper-1` 的分段时间码，每 5 分钟音频分一次请求。会上传原片的完整音频，即使已经填写剪辑范围。长片可能产生多次调用。
- **翻译**：每批最多 40 条原片字幕，保留时间不变。
- **分镜**：发送原片字幕文本，生成原片时间轴上的文字方案。不会生成或下载素材。
- 网页上每次操作都要勾选数据传输和费用确认；命令行每次都须加 `--allow-paid`。
- 密钥不通过网页输入、不写入项目 JSON。请勿提交真实 `.env`。项目不会自动读取 `.env` 文件。
- 如果中途失败，已完成的 API 请求仍可能计费；本地字幕/分镜不会部分写入，请查账单后再重试。

这些接口按[官方语音文档](https://developers.openai.com/api/docs/guides/speech-to-text)和[Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create)实现；交付时只做模拟响应测试，**没有进行真实付费 API 验证**。

## 用 Codex 或命令行操作

```bash
video-workflow demo
video-workflow list
video-workflow show PROJECT_ID
video-workflow analyze PROJECT_ID
video-workflow export PROJECT_ID --burn text
# 无字幕视频使用 --burn none
```

`init` 导入文件，`show` 返回项目与版本哈希。`update` 需要包含 `keep/aspect/fit/captions` 的 JSON 方案，以及 `show` 的 `project_hash`，防止覆盖别人刚保存的方案。完整示例见[Codex 操作说明](docs/CODEX_GUIDE.md)。

## 数据与验证

```text
data/<project-id>/
  source.mp4                 # 原片副本，扩展名随来源
  project.json               # 原片时长、哈希、剪辑/字幕方案、历史导出索引
  history/*.json             # 手动保存前的方案快照
  exports/<export-id>/
    video.mp4
    captions.srt             # 成片时间轴
    english.srt              # 未填写英文时为空
    cover.png
    manifest.json            # 源/输出哈希、方案、字幕、FFmpeg 版本、校验结果
    captions.ass             # 有烧录字幕时生成
    filter.txt
    render.log
```

导出后完整解码检查视频，并比对尺寸、音轨存在性和时长。保留原片是文件层面不覆盖；导出的音视频会重编码，不保证与原始包逐字节一致，也不保证剪辑点不吞字，仍需听看成片。

应用只监听 `127.0.0.1`，包含临时访问凭证、来源与 Host 检查。**不是多用户服务器，不要直接反向代理或暴露到公网。** 没有断点续传；进行中的后台任务无法在进程重启后恢复。历史成片和方案文件会保留。故障处理见[常见问题](docs/TROUBLESHOOTING.md)。

## 开发与检查

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

测试包含真实合成媒体导出、字幕时间同步、静音建议不自动应用、源哈希变化拦截、版本冲突、无音轨视频、付费操作拦截、模拟 AI 输出，以及本地 HTTP 权限/范围读取。CI 配置包含 Ubuntu 与 macOS，不代表其他平台已在交付机器上实测。

- [迭代计划](ROADMAP.md)
- [更新记录](CHANGELOG.md)
- [参考项目与定位](docs/REFERENCES.md)
- [功能迁移范围](docs/MIGRATION.md)
- [发布到 GitHub](docs/GITHUB_RELEASE.md)
- [贡献说明](CONTRIBUTING.md)
- [English quick start](README.en.md)

## 许可与来源

这个独立实现采用 [MIT License](LICENSE)。交接资料仅用于了解流程；原私有源码包、生产配置、素材、账户、第三方模型和字体不在本仓库中，也不受本仓库许可证重新授权。FFmpeg / imageio-ffmpeg 等依赖保留各自许可证；详见 [NOTICE.md](NOTICE.md)。

## Codex Skill

已提供 [codex-video-editing Skill](docs/SKILL.md)。在 Codex 中发送：“使用 skill-installer 安装 https://github.com/wyzlucky/codex-video-workflow/tree/main/.agents/skills/codex-video-editing”。下一轮对话即可调用 `$codex-video-editing`。需另外安装本地 Python 程序；不包含私人服务器、动画模板和克隆声音。
