# score-to-midi

[English](README.en.md)

把钢琴谱的照片或扫描件转成经过验证的 MIDI 文件，用 Audiveris 光学乐谱识别加 music21 修复与验证。

这是给 AI 智能体用的 skill（Muse、Claude、Codex 或任何能从目录加载 skill 的智能体）。它是从三首真实曲子完整转换的过程中沉淀出来的，同样的步骤做出了这三首。

## 功能

- 读谱面图片，按小节号排好页序，记下速度、拍号和调号。
- 预处理每一页（灰度、放大、300 DPI），用 Audiveris 无界面批量模式跑出 MusicXML。
- 逐小节核对时值，列出所有有问题的小节。
- 对照原图裁图和重复出现的平行小节，逐个诊断并手工修复问题小节。
- 把所有页拼成一首完整的谱，写出 MIDI，并用 `小节数 × 每小节拍数 × 60 / 速度` 验算总时长。
- 需要时用 numpy 钢琴合成渲染一个 MP3 试听。

## 环境要求

- **Audiveris 5.11.0**。从 [Audiveris GitHub releases](https://github.com/Audiveris/audiveris/releases) 下载 ubuntu24.04 的 `.deb`，用 `dpkg-deb -x audiveris-5.11.0-ubuntu24.04-x86_64.deb <目录>` 解包。skill 用它自带的 JRE 运行，不需要系统 Java。
- **Python 3，装好 music21 和 pretty_midi**。`pip install music21 pretty_midi`。只有要出 MP3 试听时才需要 ffmpeg。

## 安装

把这个文件夹复制到智能体的自定义 skill 目录，名字用 `score_to_midi`：

```bash
git clone https://github.com/Chuengjerry/score-to-midi.git
cp -r score-to-midi ~/workspace/custom-skills/score_to_midi
```

文件夹名必须用下划线（`score_to_midi`），和 `skill.yaml` 里的一致。

## 用法

直接让智能体转谱就行，比如说：“把这些谱子图片转成 MIDI 文件。”智能体会按 `SKILL.md` 一步步做：

1. 读谱、按小节号排页序。
2. 预处理并跑 Audiveris（`scripts/prep-pages.py`、`scripts/run-audiveris.sh`）。
3. 检查每一小节（`scripts/check-measures.py`），有问题的 dump 出来对照原图诊断（`scripts/dump-measure.py`、`scripts/crop-page.py`）。
4. 按 `references/repair-patterns.md` 里的 patterns 修错，注意 `references/music21-pitfalls.md` 里的 music21 坑。
5. 合并验证（`scripts/merge-template.py`），需要就渲染试听（`scripts/render-preview.py`）。

## 文件说明

| 路径 | 说明 |
| --- | --- |
| `SKILL.md` | 完整流程，按顺序走。 |
| `skill.yaml` | skill 元数据（名字、标题、描述）。 |
| `scripts/run-audiveris.sh` | 无界面批量跑 Audiveris 5.11.0，导出 MusicXML。 |
| `scripts/prep-pages.py` | 灰度、放大，存成 300 DPI 的 PNG。 |
| `scripts/check-measures.py` | 报每页小节数和所有时值不对的小节。 |
| `scripts/dump-measure.py` | 打印某一小节的偏移、时值和音高，用于诊断。 |
| `scripts/crop-page.py` | 按坐标裁谱面图片，用于对照检查。 |
| `scripts/merge-template.py` | 合并模板：修错、拼谱、写 MIDI、验证。 |
| `scripts/render-preview.py` | 用 numpy 钢琴合成把 MIDI 渲染成 WAV 试听。 |
| `references/repair-patterns.md` | 真实曲子里遇到的 8 种 OMR 错法和修法。 |
| `references/music21-pitfalls.md` | 合并时容易悄悄搞坏结果的 music21 陷阱。 |

## 已知局限

- 连音线在 MIDI 里是按重新触键处理的，skill 会先把它清掉而不是合并。
- 十六分音符多的密集段落是按原图手工重建的，个别音仍可能有错。报小节号就能对照原谱再改。
- 识别质量跟着图片质量走。清晰端正的扫描件比模糊的照片少修得多。

## 来源

2026 年 11 月从三首钢琴谱完整转换中沉淀：Deemo 一首（116 小节）、一首 168 小节中途变速的、一首 102 小节末尾两小节被并成一小节的。三首最后都交付了验证过的 MIDI 文件。
