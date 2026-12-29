# Demo Film Studio · 项目演示片导演与剪辑

一个面向竞赛答辩和软件产品实录的中文 Codex Skill。用同一份作业、同一张工单或同一条报警，串起电脑端的发起、移动端的接手和最终的回查。

它把录制、剪辑、声音、字幕和验收拆成可独立使用的步骤。可以只要分镜、两分钟核心闭环或一段节点动画，也可以在已有工程上继续剪辑。

## 安装

在已安装 Git 的电脑上，将这个仓库克隆到个人技能目录。已有同名技能时先检查路径，避免覆盖本机定制版本。

~~~sh
git clone https://github.com/YLJ109/demo-film-studio.git "$HOME/.agents/skills/demo-film-studio"
~~~

在 Codex 中调用 `$demo-film-studio`。若当前会话未发现新技能，可新开会话。也可以在仓库内直接阅读 [SKILL.md](SKILL.md)，按需独立运行脚本。

## 从一个需求开始

> 使用 $demo-film-studio，参考溯光的教学闭环，给我的课程平台写 120 秒分镜。每镜写清开始状态、操作、结果和必须保留的原声。先停在台本。

> 使用 $demo-film-studio，参考守望的跨端交接，把我提供的桌面录屏和安卓实录剪成五分钟以内的演示片。手机保留完整竖屏，接单和回执要能对上同一个事件。先核验原片，再安排镜头。

## 制作指南

| 阶段 | 内容 |
|---|---|
| [案例拆解](references/cases.md) | 溯光的作业复核与学习计划、守望的报警到历史取证 |
| [导演与分镜](references/direct.md) | 时间预算、拍摄日志、补录判断、20 秒交接试片 |
| [桌面和安卓录制](references/capture.md) | OBS 多轨、竖屏原比例、音画同步、真实帧率检查 |
| [ChatCut 工程](references/edit.md) | 轨道、源入点、分屏、长短版本和章节 |
| [特效与动画](references/motion.md) | 浅色教学、蓝橙竞技场、卡片回收与节点推进 |
| [声音与字幕](references/sound-text.md) | 原声让位、音乐接缝、白橙强调字幕和响度 |
| [成片验收](references/check.md) | 媒体属性、重复帧、越界、目标设备播放检查 |
| [参考资料](references/sources.md) | 工具选型和官方文档 |

## 试运行

在仓库根目录运行。镜头表与字幕工具可用 Python 3.10+ 标准库。媒体分析、源时长核对与动画渲染还需 PATH 内的 FFmpeg 和 ffprobe。检查工具只读取输入，生成文件时请选用新文件名。

~~~sh
python scripts/timeline.py assets/core120.csv --frames 7200 --meta chapters.txt
python scripts/captions.py assets/sample.srt --keywords assets/keywords.txt --out sample.ass --duration 9
~~~

第一条验证九个示例镜头是否覆盖 120 秒，第二条生成白字与橙色强调字幕。镜头表的媒体名是拍摄计划，换上自己的文件后再加 `--require-files` 核对源时长。

使用自己的录屏检查运动区间、音轨和解码情况。下例检查从第 3 秒开始的 5 秒，另对全片测响度并做解码检查。

~~~sh
python scripts/inspect_media.py take.mp4 --sample 3 5 --loudness --decode
~~~

节点动画另需 Playwright 与浏览器。在独立 Python 环境中安装 Playwright。已有 Chrome 时可直接使用默认配置，无 Chrome 时可安装 Playwright Chromium 并加 `--channel chromium`。

~~~sh
python -m pip install playwright
~~~

复制 [bridge.json](assets/bridge.json) 到素材目录，改成实际文件和时间点。主题选 `light` 或 `arena`，起始节点从 0 计数。以下命令产生 168 帧的无声 MP4，卡片使用真实视频取帧，转场按帧渲染。

~~~sh
python scripts/node_cut.py path/to/bridge.json bridge.mp4 --fps 60 --frames 168
~~~

## 适用范围

本仓库提供技能、脚本、示例排程和动画模板。使用者自行提供有权处理的录屏、字体与音视频。仓库不含案例原片、项目源码、账号或第三方音乐。请在隔离环境完成涉及通知或派单的演示，并在发布前核实脱敏、素材权利和技术陈述。输出帧率与真实动作更新频率需要分别验证。
