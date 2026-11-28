# score-to-midi

把钢琴谱的照片或扫描件转成经过验证的 MIDI 文件，用 Audiveris 光学乐谱识别加 music21 修复与验证。

Turn photos or scans of piano sheet music into a verified MIDI file, using Audiveris optical music recognition plus music21 repair and verification.

这是给 AI 智能体用的 skill（Muse、Claude、Codex 或任何能从目录加载 skill 的智能体）。它是从三首真实曲子完整转换的过程中沉淀出来的，同样的步骤做出了这三首。

This is a skill for an AI agent (Muse, Claude, Codex, or any agent that loads skills from a directory). It was built from three real pieces converted end to end, and the same steps produced all three.

---

## 功能 | What it does

- 读谱面图片，按小节号排好页序，记下速度、拍号和调号。
- Read score images, order the pages by measure number, and note the tempo, time signature, and key signature.
- 预处理每一页（灰度、放大、300 DPI），用 Audiveris 无界面批量模式跑出 MusicXML。
- Preprocess each page (grayscale, upscale, 300 DPI) and run Audiveris in headless batch mode to get MusicXML.
- 逐小节核对时值，列出所有有问题的小节。
- Check every measure against the expected beat count and list the bad ones.
- 对照原图裁图和重复出现的平行小节，逐个诊断并手工修复问题小节。
- Diagnose each bad measure against a crop of the original image and against parallel measures, then repair it by hand.
- 把所有页拼成一首完整的谱，写出 MIDI，并用 `小节数 × 每小节拍数 × 60 / 速度` 验算总时长。
- Merge all pages into one score, write the MIDI, and verify the total duration against `measures * beats * 60 / tempo`.
- 需要时用 numpy 钢琴合成渲染一个 MP3 试听。
- Optionally render an MP3 preview with a small numpy piano synthesis.

## 环境要求 | Requirements

- **Audiveris 5.11.0**。从 [Audiveris GitHub releases](https://github.com/Audiveris/audiveris/releases) 下载 ubuntu24.04 的 `.deb`，用 `dpkg-deb -x audiveris-5.11.0-ubuntu24.04-x86_64.deb <目录>` 解包。skill 用它自带的 JRE 运行，不需要系统 Java。
- Download the ubuntu24.04 `.deb` from the [Audiveris GitHub releases](https://github.com/Audiveris/audiveris/releases) and unpack it with `dpkg-deb -x audiveris-5.11.0-ubuntu24.04-x86_64.deb <dir>`. The skill runs it with its bundled JRE, so no system Java is needed.
- **Python 3，装好 music21 和 pretty_midi**。`pip install music21 pretty_midi`。只有要出 MP3 试听时才需要 ffmpeg。
- **Python 3 with music21 and pretty_midi.** `pip install music21 pretty_midi`. ffmpeg is needed only for the MP3 preview.

## 安装 | Install

把这个文件夹复制到智能体的自定义 skill 目录，名字用 `score_to_midi`：

Copy this folder into your agent's custom skills directory as `score_to_midi`:

```bash
git clone https://github.com/Chuengjerry/score-to-midi.git
cp -r score-to-midi ~/workspace/custom-skills/score_to_midi
```

文件夹名必须用下划线（`score_to_midi`），和 `skill.yaml` 里的一致。

The folder name must use underscores (`score_to_midi`) to match `skill.yaml`.

## 用法 | Use

直接让智能体转谱就行，比如说：“把这些谱子图片转成 MIDI 文件。”智能体会按 `SKILL.md` 一步步做：

Ask the agent to convert a score, for example: "Turn these score images into a MIDI file." The agent follows `SKILL.md`:

1. 读谱、按小节号排页序。Read the score and order the pages by measure number.
2. 预处理并跑 Audiveris（`scripts/prep-pages.py`、`scripts/run-audiveris.sh`）。Preprocess and run Audiveris.
3. 检查每一小节（`scripts/check-measures.py`），有问题的 dump 出来对照原图诊断（`scripts/dump-measure.py`、`scripts/crop-page.py`）。Check every measure and diagnose the bad ones.
4. 按 `references/repair-patterns.md` 里的 patterns 修错，注意 `references/music21-pitfalls.md` 里的 music21 坑。Repair the bad measures using the patterns, minding the music21 pitfalls.
5. 合并验证（`scripts/merge-template.py`），需要就渲染试听（`scripts/render-preview.py`）。Merge and verify, render a preview if wanted.

## 文件说明 | What is inside

| 路径 Path | 说明 What it is |
| --- | --- |
| `SKILL.md` | 完整流程，按顺序走。The full workflow, in order. |
| `skill.yaml` | skill 元数据（名字、标题、描述）。Skill metadata (name, title, description). |
| `scripts/run-audiveris.sh` | 无界面批量跑 Audiveris 5.11.0，导出 MusicXML。Runs Audiveris 5.11.0 in headless batch mode and exports MusicXML. |
| `scripts/prep-pages.py` | 灰度、放大，存成 300 DPI 的 PNG。Grayscale, upscale, and save pages as 300 DPI PNGs. |
| `scripts/check-measures.py` | 报每页小节数和所有时值不对的小节。Reports per-page measure counts and every off measure. |
| `scripts/dump-measure.py` | 打印某一小节的偏移、时值和音高，用于诊断。Dumps one measure's offset, duration, and pitches for diagnosis. |
| `scripts/crop-page.py` | 按坐标裁谱面图片，用于对照检查。Crops a region of a score image for visual checking. |
| `scripts/merge-template.py` | 合并模板：修错、拼谱、写 MIDI、验证。Merge template: repairs, score assembly, MIDI write, and verification. |
| `scripts/render-preview.py` | 用 numpy 钢琴合成把 MIDI 渲染成 WAV 试听。Renders a MIDI file to a WAV preview with numpy piano synthesis. |
| `references/repair-patterns.md` | 真实曲子里遇到的 8 种 OMR 错法和修法。Eight OMR error patterns seen in real pieces, and how to fix each. |
| `references/music21-pitfalls.md` | 合并时容易悄悄搞坏结果的 music21 陷阱。The music21 traps that silently corrupt a merge. |

## 已知局限 | Known limits

- 连音线在 MIDI 里是按重新触键处理的，skill 会先把它清掉而不是合并。
- Ties sound as fresh attacks in MIDI; the skill clears them rather than merging.
- 十六分音符多的密集段落是按原图手工重建的，个别音仍可能有错。报小节号就能对照原谱再改。
- Dense passages with many sixteenth notes are rebuilt by hand from the image, so a wrong note is possible. Report the bar number and it can be fixed against the original.
- 识别质量跟着图片质量走。清晰端正的扫描件比模糊的照片少修得多。
- Recognition quality follows image quality. A clean, straight scan needs far fewer repairs than a blurry photo.

## 来源 | Provenance

2026 年 11 月从三首钢琴谱完整转换中沉淀：Deemo 一首（116 小节）、一首 168 小节中途变速的、一首 102 小节末尾两小节被并成一小节的。三首最后都交付了验证过的 MIDI 文件。

Built from three piano scores converted in November 2026: a Deemo piece (116 measures), a 168-measure piece with a mid-piece tempo change, and a 102-measure piece with merged final measures. All three shipped as verified MIDI files.
