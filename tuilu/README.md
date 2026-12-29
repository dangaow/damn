# 退路 · MV

画面由 `render(t)` 逐帧画出，做法和 `mv/`（《谎话》）一样：Canvas + WebGL，无头 Chrome 逐帧渲染，FFmpeg 合成。
歌曲、歌词和 `data.js` 不入库，需要自己放 `song.wav`、`song.mp3`、`lyrics.lrc`。

| 文件 | 用途 |
| --- | --- |
| `js/world.js` | 时间线：车退了多远、每句歌词发生什么、镜头 |
| `js/gl.js` | 隧道、水面、天空、火的着色器和后期 |
| `js/shots.js` | 插进来的立体场景：车厢、通道、灯管隧道、楼梯、房间、桥 |
| `js/words.js` | 漆在地上 / 墙上的字、铁轨场、天气、水面歌词、字幕 |
| `analyze/` | 逐字时间和鼓点的分析 |

```bash
# 分析（需要 torch torchaudio demucs transformers pypinyin librosa soundfile）；WORK 里先放 sep/song.wav（16 位）
python analyze/1_separate.py WORK/sep
python analyze/2_drums.py WORK/sep WORK/drums.json
python analyze/3_align.py WORK/sep/vocals.wav lyrics.lrc WORK/alA.json A     # 拼音模型
python analyze/3_align.py WORK/sep/vocals.wav lyrics.lrc WORK/alB.json B     # 汉字模型，互相核对
python analyze/4_merge.py WORK                                               # → data.js
python fonts.py                                                              # 改了画面里的字以后重跑

node export.mjs --audio song.wav --shots 26.7,57.6                           # 截图
node export.mjs --audio song.wav --query s=0.5 --mb 3 --out output/试看.mp4  # 540p60 试看
node export.mjs --audio song.wav --mb 3 --crf 17 --out output/母版.mp4      # 1080p60，可用 --from --to 分段
```
