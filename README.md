# 仿生机械蝴蝶 · MORPHO 01

曲柄转一圈，翅膀如何完成一次扑动？这个模型用四连杆把连续旋转变成往复摆动，再通过一对齿轮让两侧机翼镜像运动。输入为 90 转/分，单翼在一个周期内摆动约 72.3°。

**[下载完整项目 ZIP](https://github.com/zhangjixiong/morpho-bionic-butterfly/releases/download/v1.0.0/MORPHO_01_full.zip)** · [40 秒竖屏讲解](https://github.com/zhangjixiong/morpho-bionic-butterfly/releases/download/v1.0.0/MORPHO_01_XHS.mp4) · [STEP 模型](MORPHO_01.step) · [分析报告](MORPHO_01.pdf)

![机械蝴蝶扑翼与传动机构的动画预览](preview.webp)

## 怎么看

- **看运动**：用 Blender 打开 `MORPHO_01.blend`，在视图中按空格播放。隐藏 `Foil_left` 和 `Foil_right` 可观察内部连杆。
- **看结构**：[整机](hero.png) · [传动特写](drive.png) · [爆炸图](exploded.png)。STEP 为毫米制静态模型，含 65 个实体。
- **看数据**：`cycle.csv` 按输入轴每 0.5° 记录一次；`metrics.json` 给出翼角极值和上下扑时间。复算入口是 `src/kin.py`，依赖见 `src/requirements.txt`。
- **看视频**：`MORPHO_01_clean.mp4` 为 12 秒横屏无字无声版。40 秒讲解版在上方完整 ZIP 和 [Releases](https://github.com/zhangjixiong/morpho-bionic-butterfly/releases/tag/v1.0.0) 中，GitHub 的 Code → Download ZIP 不含该视频。

完整操作步骤见 [使用说明](使用说明.txt)。分析报告也放在项目根目录。

这是运动学概念模型，不是实物或比赛原型复刻。未验证飞行、寿命和承载能力；STEP 不含加工公差，不能直接作为生产图纸。
