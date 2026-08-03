# Biomedical Evidence Video Studio

一个面向 Codex 的生物医学证据视频工作流插件：先审计动物模型证据与混杂因素，再把通过科学审核的结论制作成带引用的中文动画解说视频，并可选用即梦生成经过审计的概念视觉。

## 包含内容

- `find-animal-model-confounders`：检索并审计动物疾病模型中的混杂因素、效应修饰因素、报告缺口和外部效度问题。
- `orchestrate-biomedical-evidence-video`：维护 `project-status.yaml`，协调文献审计、科学审批、即梦概念图、视频制作、审片和发布。
- `produce-biomedical-evidence-video`：生成定时解说稿、中文配音、逐字字幕、可审计的即梦概念图、Remotion 动画、论文图许可台账和发布材料。
- `biomedical-evidence-video-director`：负责调用上述三个 Skill 的自定义调度 Agent。

## 工作流

```text
研究问题
  → 文献检索与动物模型混杂因素审计
  → 证据结论人工批准
  → 90–180 秒中文脚本
  → 论文图审计与可选的即梦概念图
  → 配音、逐字字幕与 Remotion 动画
  → 时间点审片修订
  → 封面、简介、参考文献与免责声明
```

两个关键人工审批点：

1. 证据结论是否足以进入传播阶段。
2. 成片是否通过科学、声音、字幕和视觉检查。

解说稿与正式 TTS 由导演执行版本化内部质量门。每个独立视频项目默认授权 4 次即梦提交，每次最多 1 张；第 5 次或任何多图提交必须再次取得用户批准。实际提交无论成功、失败或排队均计数，预检、dry-run、查询和下载不计数。

## 目录

```text
.codex-plugin/plugin.json
assets/custom-agents/
scripts/install_custom_agent.py
skills/
  find-animal-model-confounders/
  orchestrate-biomedical-evidence-video/
  produce-biomedical-evidence-video/
```

## 安装

克隆仓库：

```powershell
git clone https://github.com/KR0817/biomedical-evidence-video-studio.git
cd biomedical-evidence-video-studio
```

在支持本地插件或个人 marketplace 的 Codex 中，将仓库根目录作为插件源。若只想安装其中的独立 Skill，可把 `skills` 下对应目录复制到 `~/.codex/skills/`。

安装自定义 Agent：

```powershell
python .\scripts\install_custom_agent.py
```

如目标位置已经存在不同版本，确认需要覆盖后使用：

```powershell
python .\scripts\install_custom_agent.py --force
```

## 使用示例

- “用一个新主题启动完整的动物模型证据视频流程。”
- “审计这篇动物模型论文的混杂因素，并判断是否值得做成视频。”
- “读取 `project-status.yaml`，告诉我目前阶段和下一步。”
- “根据时间点审片意见修改字幕、配音和画面。”
- “为当前视频规划即梦概念图；前四次按默认额度执行，第五次前向我申请。”

## 依赖

具体依赖取决于所执行的阶段，通常包括：

- Python 3
- FFmpeg
- Edge TTS 或其他中文语音工具
- Node.js、Remotion
- PubMed / Europe PMC 等文献数据源
- 即梦 CLI（可选，仅用于概念视觉）

## 研究与合规说明

该项目用于研究辅助、证据整理和科学传播，不构成医疗建议。使用论文原图前必须核对版权、开放许可和署名要求；生成内容应接受领域专家复核，并保留结论不确定性、模型局限和参考文献。即梦图像只能作为概念视觉，不能冒充论文图、病理图、患者照片、实验数据或解剖学事实。

## License

[MIT](LICENSE)
