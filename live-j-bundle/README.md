# 直播切片 J 风格：素材包

用 Claude（video-editor 技能）或直接跑 `run_all.sh`，把 Lelong 直播里的五支切片做成 1080x1920 竖屏成片：
标题在带框的 4:5 画面上方，字幕在框下方，带音效。

## 包里有什么
- `1-cut/`：切片脚本 `cut_framed.py`、切片时间 `clips.json`、人脸追踪 `faces_live.npy`、圆角遮罩 `mask_round.png`、直播文字稿 `tx.json`
- `2-style/`：五支的内容设定 `spec1..5.json`（标题、字幕、卡片、数字，都已人工校对）、生成脚本 `specs.py`、网页渲染引擎 `web/`（引擎、字体、渲染脚本）
- `3-sfx/add_sfx.py`：按特效时间点合成并混入音效（咻、齿轮、金币、pop）
- `run_all.sh`：一键跑完整流程

## 需要你自己准备的
- **直播原片**：`lelong talk 40.mp4`（约 642 MB，没放进包里）。放到 `1-cut/live.mp4`，名字必须是 `live.mp4`。原片请找我们团队的共享 Drive 要。

## 环境
- ffmpeg（能用 `-filter_complex`、`loudnorm`、`alimiter`）
- Google Chrome（渲染用）
- Python 3，pip 安装：`playwright numpy RangeHTTPServer`，然后 `playwright install chromium`（或用本机 Chrome）

## 运行
```
bash run_all.sh          # 五支全跑
bash run_all.sh 2 3      # 只跑第 2、3 支
```
成片在 `out/J_clip1.mp4` ～ `out/J_clip5.mp4`。每支大约 8 分钟（渲染占大部分时间）。

## 改内容
直接改 `2-style/spec*.json`：
- `look.title1` / `title2`：框上方的两行标题
- `events`：`sub` 是字幕（有时间点，不会发声）；`hook` 是大标题（咻）；`cards` 是卡片（齿轮，`at` 是每张卡片出现的时间）；`feature` 是数字重点（金币）；`outro` 是结尾（pop）

改完重跑对应那一支即可。注意：字幕的时间必须和 `1-cut/clips.json` 里的切片时间对得上。
