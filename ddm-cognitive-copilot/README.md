# DDM Cognitive Copilot

一个面向认知建模的 WorkBuddy Skill：把心理学认知效应翻译为可检验的 DDM（漂移扩散模型）参数命题，支持 ANN×DDM 拟合方案设计、类人行为三层检验与参数回译。

## 使用场景

- 用 DDM / EAM 拟合真人被试的决策数据（反应时 + 正确性）
- 研究基于认知决策的神经网络，需要把认知机制落到计算模型
- 把认知效应（速度-准确性权衡、锚定、损失厌恶、Stroop 冲突等）翻译成参数假设
- 判断一个模型是否"类人"，并把参数写回心理学语言

## 目录结构

```
.
├── SKILL.md                         技能主文件：五步工作流与触发条件
├── references/
│   ├── ddm-parameters.md            DDM 参数字典与心理学含义
│   ├── effects-to-parameters.md     认知效应到参数变化的映射表
│   ├── fitting-guide.md             拟合真人数据的实操流程
│   ├── ann-ddm-integration.md       ANN 与 DDM 结合的三种路线
│   └── human-likeness-checklist.md  类人性三层检验清单
└── scripts/
    ├── check_trial_data.py          trial-level 数据体检
    └── make_report_skeleton.py      生成研究报告骨架
```

## 五步工作流

1. 理论假设 → DDM 参数命题
2. 数据与模型选择
3. ANN×DDM 拟合方案
4. 类人性检验（分布层 / 效应层 / 机制层）
5. 参数回译成心理学语言

## 脚本用法

```bash
# 数据体检
python scripts/check_trial_data.py your_data.csv

# 生成报告骨架
python scripts/make_report_skeleton.py report.md --subject "研究主题"
```

数据需含列：`subj_id, condition, choice, rt`。

## 边界声明

本技能输出研究方案与解释，不构成心理诊断或治疗建议；涉及真人被试数据须符合知情同意与伦理审查要求。
