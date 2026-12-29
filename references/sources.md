# 官方资料与工具选型

按问题查询。界面和参数有版本差异时以本机帮助、实际渲染和对应版本文档为准。镜头长度、配色、响度起点是本技能为项目演示设计的建议。成片测量另见 [案例](cases.md)。

## 工具搭配

| 情况 | 首选 | 补充或替代 |
|---|---|---|
| 桌面操作需要真实鼠标和内部声 | OBS 独立场景和多轨 | Playwright 驱动重复操作，OBS 负责画面与声音 |
| 手机完整屏幕 | scrcpy 设备直录 | 模拟器自带入口或 adb 录屏，另外核实音轨 |
| 跨端实录与多版本 | ChatCut Desktop | 既有工程若在 Premiere 或 Resolve 就延续原工具 |
| 节点、目录、技术讲解 | 本地模板、编辑器动效 | Canvas / GSAP、Remotion、After Effects。按使用者能否继续编辑选择 |
| 字幕校对、旁白、混音 | ChatCut 分轨、Aegisub | 复杂对白分轨用 Resolve/Fairlight 或已有音频工作站 |
| 质检、封装、批处理 | FFmpeg、ffprobe | 加目标机、投影与手机外放复验 |

## 录制与时基

- [OBS 录制与重新封装](https://obsproject.com/kb/standard-recording-output-guide) · [高级录制参数](https://obsproject.com/kb/advanced-recording-settings-guide) · [渲染与编码过载](https://obsproject.com/kb/encoding-performance-troubleshooting)。分别查容器、硬件编码器和过载定位。
- [OBS 多轨音频](https://obsproject.com/kb/multiple-audio-track-recording-guide) · [应用音频捕获](https://obsproject.com/kb/application-audio-capture-guide)。查混合轨、单独轨和重复采集。
- [scrcpy 设备录制](https://github.com/Genymobile/scrcpy/blob/master/doc/recording.md) · [视频帧率与码率](https://github.com/Genymobile/scrcpy/blob/master/doc/video.md) · [音频转发条件](https://github.com/Genymobile/scrcpy/blob/master/doc/audio.md)。检查指定版本能否录制系统声及时间戳来源。
- [Android ADB](https://developer.android.com/tools/adb) · [安卓模拟器录制](https://developer.android.com/studio/run/emulator-record-screen)。查 screenrecord、pull、原生限制和备用路径。
- [Playwright 测试录像](https://playwright.dev/docs/videos) · [MDN 视频帧回调](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback)。核对视口、录制尺寸与实际呈现，不能从测试录像推断原生捕获能力。

## 多轨与后期

- [ChatCut 版本与工作区](https://chatcut.com.cn/docs/what-is-chatcut) · [多时间线和轨道](https://chatcut.io/zh/docs/timeline) · [转写与字幕](https://chatcut.io/zh/docs/transcript-and-captions) · [特效与转场](https://chatcut.io/zh/docs/ai-effects)。工具字段以本次 Desktop 连接器说明为准，桌面端与网页端能力有差异。
- [Adobe 声画错开剪辑](https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/perform-j-cuts-and-l-cuts.html) · [代理流程](https://helpx.adobe.com/premiere-pro/using/ingest-proxy-workflow.html) · [自动闪避](https://helpx.adobe.com/premiere/desktop/add-audio-effects/adjust-volume-and-levels/automatically-duck-audio.html) · [示波器](https://helpx.adobe.com/premiere/desktop/correct-color/monitor-and-compare-color/working-with-video-scopes.html)。迁移声音先行、尾音延续、淡化、关键帧与校色原则。
- [DaVinci Resolve 官方课程](https://www.blackmagicdesign.com/products/davinciresolve/training)。需要系统调色、Fusion 图形或 Fairlight 声音处理时再选用。

## 动效、文字与可读性

- [After Effects 速度曲线](https://helpx.adobe.com/after-effects/using/speed.html) · [GSAP Timeline](https://gsap.com/docs/v3/GSAP/Timeline/) · [Remotion 逐帧驱动](https://www.remotion.dev/docs/animating-properties) · [转场序列](https://www.remotion.dev/docs/transitions/transitionseries)。查帧驱动、缓动和转场重叠。
- [Aegisub ASS 标签](https://aegisub.org/docs/latest/ass_tags/) · [WebVTT](https://www.w3.org/TR/webvtt1/) · [Netflix 简体中文样式](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215986007-Chinese-Simplified-Timed-Text-Style-Guide)。Netflix 的每行 16 字属于其平台交付示例，比赛另看赛制。
- [W3C 字幕与非语言声音](https://www.w3.org/WAI/media/av/captions/) · [对比度](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [闪烁的可访问性](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)。动态背景要在最亮和最暗帧各看一次，优先用移动遮罩替代闪屏。

## 声音与导出

- [ITU-R BS.1770](https://www.itu.int/rec/R-REC-BS.1770/en) 与 [EBU R128](https://tech.ebu.ch/publications/r128) 区分测量算法与广播目标。
- [FFmpeg 滤镜](https://ffmpeg.org/ffmpeg-filters.html) · [ffprobe](https://ffmpeg.org/ffprobe.html) · [封装和 FFmetadata](https://ffmpeg.org/ffmpeg-formats.html) · [命令参数](https://ffmpeg.org/ffmpeg.html)。可查 loudnorm、acrossfade、silencedetect、blackdetect、freezedetect、showinfo、ass、xfade 与 faststart。
- [YouTube 上传编码示例](https://support.google.com/youtube/answer/1722171?hl=zh-Hans) 用来区分 SDR 色彩管理、帧率和上传码率参考。现场离线文件不必照搬平台码率。[PowerPoint 媒体兼容性](https://support.microsoft.com/en-us/office/video-and-audio-file-formats-supported-in-powerpoint-d8b12450-26db-4c7b-a5c1-593d3418fb59) 用于选择答辩播放副本，仍需实机试播。
