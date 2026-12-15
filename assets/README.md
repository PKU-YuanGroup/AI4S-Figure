# 效果预览

本目录存放按 Skill 标准生成的成品预览图，供三方平台/用户快速了解输出效果。所有图均由 `templates/` 中对应脚本生成，遵循四项重绘原则与默认导出契约（300 dpi RGB JPG）。

## chart-atlas/
每个图型的标准输出预览，与 `templates/` 脚本一一对应（当前收录代表性图型，可按需扩充）：

| 预览 | 来源脚本 |
|---|---|
| `bar_chart.jpg` | `templates/bar_chart.py` |
| `grouped_bar.jpg` | `templates/grouped_bar.py` |
| `pie_chart.jpg` | `templates/pie_chart.py` |
| `heat_map.jpg` | `templates/heat_map.py` |
| `scatter_line.jpg` | `templates/scatter_line.py` |
| `hist.jpg` | `templates/hist.py` |

重新生成：
```bash
python templates/<name>.py --output assets/chart-atlas/<name>
```

## demo/
项目整体演示视频（`overview.mp4`，46 秒），封面为 `overview-poster.jpg`。README 中以封面图链接到仓库内视频，点击即可在线播放。

## gallery/
论文风格成品案例，用于风格对齐展示（待补，按需添加）。
