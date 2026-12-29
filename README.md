# PRESS 02 · 双膜压入与回弹

同样的球头、同一段行程，两张膜只改弹簧静止长度。看第 57 帧，左侧已经弹到夹框平面上方，右侧仍在下方。

[下载完整交付包](PRESS_02_Delivery.zip) · [四秒预览](PRESS_motion.mp4) · [原生工程](PRESS_02.blend) · [运行日志](RUN.txt)

![第 37 帧 · 两个球头同步下压，保压阶段](37-Compare.png)

## 打开工程

解压后用 Blender 5.3.1 打开 `PRESS_02.blend`。按空格播放，或在时间轴输入帧号。无需联网、安装插件或允许脚本自启动。两套原生软体缓存都在工程内，网格、修改器、碰撞体、行程和材质保留可编辑状态。运动由压头关键帧和软体模拟共同产生，无骨骼或几何节点依赖。

| [第 1 帧 · 初始](01-Compare.png) | [第 37 帧 · 接触](37-Detail.png) | [第 57 帧 · 回弹](57-Profile.png) |
| --- | --- | --- |
| ![初始位置](01-Compare.png) | ![球头接触细节](37-Detail.png) | ![两张膜的回弹高度](57-Profile.png) |
| 球心高度均为 1.06 | 两膜中心高度均低于 −0.60 | A 为 +0.200967，B 为 −0.081593 |

## 复测

在解压目录内运行下列命令，单线程从原工程读出 96 帧，再从空场景生成独立工程，重新烘焙并读取。后两条命令仅在需要复建时运行。请选择全新解压目录，避免覆盖之前生成的结果。

```text
blender -b -q --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P verify.py -- PRESS_02.blend checked.json
blender -b -q --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P source/build.py -- PRESS_rebuilt.blend
blender -b -q --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P verify.py -- source/PRESS_rebuilt.blend rebuilt.json
```

[实测记录](RUN.txt)含版本、命令、输出和退出码。参考数据、解压件和复建件的逐帧结果完全一致。离散帧间距检验只针对这个模拟场景，不能用于材料标定。

- [操作、修改方法与拆题验收](README_zh.md)
- [来源及训练、评测、改写许可](ORIGIN_zh.md)
- [逐帧数据](response.json) · [自动核验](verify.py) · [重建代码](source/)
- [包内文件校验表](SHA256SUMS.txt)

完整 ZIP 内含 14 个文件，包括上表所列原片、原生工程、说明和脚本。仓库根目录另附本页与运行日志。ZIP 共 5,496,759 字节，SHA-256 为 `4b92061928a88e8effd4e31cdb6cba3175587d09113758d7487e61fcc550bd34`。
