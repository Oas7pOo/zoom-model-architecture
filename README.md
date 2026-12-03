# 模型架构缩放地图 · Zoom Model Architecture

把论文或模型代码变成一张可离线打开的交互式 HTML：缩小看整个计算流程，放大看张量维度，点击矩阵格追踪参与计算的输入与权重。

Turn a model paper or implementation into a self-contained, zoomable HTML explainer. Follow one input to a concrete output, then inspect individual tensor cells.

## 开始使用

- **先看效果：**下载后在浏览器里打开 [AlphaGenome 2 示例](examples/AlphaGenome2.html) 或[双输出卷积示例](examples/sensor.html)。
- **作为 Skill 使用：**将整个仓库目录交给支持 Skill 的助手，或把该目录安装到助手的技能目录；入口是 [SKILL.md](SKILL.md)。没有 Skill 功能的助手也可以读取此目录和目标论文。
- **自己生成：**参考 [JSON 规格](references/spec.md) 准备模型描述，然后运行：

```sh
python3 scripts/build.py examples/sensor.json sensor-explainer.html
```
