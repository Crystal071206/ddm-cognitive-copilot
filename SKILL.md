---
name: ddm-cognitive-copilot
description: 认知建模研究搭档，用于把心理学认知效应翻译为可检验的 DDM（漂移扩散模型）参数命题、设计 ANN 与 DDM 的拟合方案、检验模型的类人性，并把拟合参数回译为心理学解释。当用户做基于认知决策的神经网络建模、用 DDM 或 EAM 拟合真人被试数据、讨论漂移率/决策边界/起始点/非决策时间、或需要把速度-准确性权衡、锚定、损失厌恶、Stroop 冲突等认知效应落到计算模型时，应使用本技能。
agent_created: true
---

# DDM Cognitive Copilot

## Overview

以 DDM 拟合真人决策行为、并与神经网络结合的完整研究链路为服务对象。核心作用是把心理学理论与认知效应（一端）和 DDM 参数与 ANN 拟合（另一端）连接起来，使假设可计算、可检验，并使参数可回到心理学语言。

适用范围：二选一/多选决策任务、反应时与正确率数据、HDDM/PyMC/PyTorch 等拟合工具、以及用 ANN 拟合行为或近似 DDM 参数的工作。

每次产出报告时，**必须包含边界声明**：本技能输出的是研究方案与解释，不构成心理诊断或治疗建议；涉及真人被试数据须符合知情同意与伦理审查要求。

## Workflow Decision Tree

按用户需求选择入口：

- "这个效应/现象用 DDM 怎么解释" → 走 Step 1
- "该选哪个模型/怎么拟合我的数据" → 走 Step 2、Step 3
- "怎么把 DDM 和神经网络结合" → 走 Step 3 的 ANN 与 DDM 分支
- "模型拟合好了，算不算类人" → 走 Step 4
- "帮我把参数写成论文里的话" → 走 Step 5
- 完整作业/完整分析 → 从 Step 1 顺序走到 Step 5

## Step 1: 理论假设 → DDM 参数命题

把自然语言描述的认知效应翻译成针对具体参数的可证伪命题。加载 `references/ddm-parameters.md` 查参数含义，加载 `references/effects-to-parameters.md` 查效应到参数的映射。

每条命题输出四项：

1. **效应**：用一句话描述现象。
2. **参数命题**：明确指出哪个参数朝哪个方向变化（如"条件 A 相对条件 B，边界 a 更高"）。
3. **可观测预测**：该命题在反应时分布/正确率/条件差异上应表现为何。
4. **替代解释**：哪个其他参数变化也能产生类似行为，以及如何区分。

铁律：一条效应若不能落到具体参数方向，就不算完成翻译；须承认当前信息不足，并指出还需什么实验条件才能区分。

## Step 2: 数据与模型选择

检查 trial-level 数据是否包含被试编号、条件标签、选择（正确/错误或选项编号）、反应时。运行 `scripts/check_trial_data.py` 做格式体检：

```bash
python scripts/check_trial_data.py <csv_path>
```

加载 `references/fitting-guide.md` 给出模型选型建议，权衡点包括：

- 标准 DDM（v, a, z, t0）vs 含试次间变异的扩展 DDM（sv, sz, st0）。
- 被试内/被试间设计 → 分层（hierarchical）vs 逐被试拟合。
- 频率派（点估计 + AIC/BIC）vs 贝叶斯（后验分布 + 后验预测检查）。
- DDM 不适用的情形（多步策略、学习效应强、非二元选择需扩展为 race 模型）。

## Step 3: ANN 与 DDM 拟合方案

按研究目标选择三条路线，加载 `references/ann-ddm-integration.md` 查实现要点：

1. **ANN 拟合行为，DDM 做解释**：先用 ANN 预测选择/反应时，再用 DDM 参数解释网络学到的表征。
2. **ANN 输出 DDM 参数（amortized inference）**：网络输入试次/被试特征，输出 v、a、z、t0，用 DDM 似然作为损失函数端到端训练。
3. **DDM 作为归纳偏置嵌入网络**：在网络结构中体现证据累积（累积层、边界读出），使表征天然可解释。

每条路线都给出输入输出张量形状、损失函数构成、训练/验证划分，以及判断"网络学到类人机制而非仅拟合分布"的标准。

## Step 4: 类人性检验

拒绝"拟合优度高即类人"的判据。加载 `references/human-likeness-checklist.md`，依次检验三层：

1. **分布层**：是否正确复现反应时分布形状（含长尾）、正确/错误试次的反应时差异。
2. **效应层**：是否复现 Step 1 列出的关键认知效应及其方向。
3. **机制层**：参数是否落在合理区间、网络内部是否编码证据累积与阈值、能否预测未见条件或被试。

输出一张"类人检验表"：检验项、人类数据表现、模型表现、是否通过、若不通过的下一步。

## Step 5: 参数回译

把拟合结果写回心理学语言，供论文讨论使用。每条参数变化配三段式表述：参数层面发生了什么 → 对应的心理过程是什么 → 与既有文献的关系（一致/冲突/新发现）。可用 `scripts/make_report_skeleton.py` 生成报告骨架：

```bash
python scripts/make_report_skeleton.py <output.md> --subject "<研究主题>"
```

生成文本后必须附上 Step 4 的检验表和边界声明。

## Resources

按需求加载，不必一次性全部读入：

| 文件 | 何时加载 |
|------|----------|
| `references/ddm-parameters.md` | Step 1 查参数含义、Step 5 回译参数时 |
| `references/effects-to-parameters.md` | Step 1 把认知效应映射到参数时 |
| `references/fitting-guide.md` | Step 2 选模型、定拟合方法与诊断时 |
| `references/ann-ddm-integration.md` | Step 3 设计 ANN 与 DDM 结合方案时 |
| `references/human-likeness-checklist.md` | Step 4 做类人三层检验时 |
| `scripts/check_trial_data.py` | Step 2 拿到 trial-level CSV 时运行 |
| `scripts/make_report_skeleton.py` | Step 5 需要结构化报告模板时运行 |
