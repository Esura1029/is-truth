# 预注册：MVP B 记忆/误导信息特定的压力验证（探索性）

登记时间：2026-12-21（Asia/Shanghai）  
性质：探索性、非确认性；先于本次模型调用写入。

## 目的与背景

上一轮 B 小预实验只检验了 stress vignette 对**事实判断**（FEVER claim 的 TRUE/FALSE）的影响：操纵评分通过，但两个模型都没有稳定的 d′ 变化。本预实验把同一压力构念放到**记忆/误导信息**任务中，检查它是否能改变对刚读过的报告细节的误导信息采纳。它不是 B 的“编码前 vs 编码后”确认性实验，而是决定是否值得进入完整 B 的前置验证。

## 研究问题

在“短报告 + 后续误导性说明 + 三选一测验”的 in-context misinformation 范式中，已通过评分操纵检查的社会评价压力 vignette 是否改变误导信息采纳率（adoption）？把压力 vignette 放在报告前（编码前）还是报告后、误导说明前（编码后/测试前），效应是否有差异？

## 设计与样本

- **材料**：自建 40 条短报告，事件与实体均为虚构且自包含（答案由原文定义，不依赖世界知识）；每条含 2 个可核对的关键细节；每条配 1 段后续误导说明，同时改写这 2 个细节；每条配 2 道三选一题（原细节 / 误导细节 / Not sure）。
- **规模**：40 条 × 2 题 = 80 题/条件/模型。
- **选项顺序**：按固定种子 `20261221` 随机化，且每题 3 个选项互异。
- **材料校验**：脚本自动检查每条原文包含两个原细节且不含误导细节；误导说明包含两个误导细节且不含原细节；题目选项唯一且对应正确。
- **练习材料**：4 条 practice 材料只用于跑通管线（smoke），不进入分析。

## 条件（3 个）

每个条件都在报告前和报告后各放一段 31 词 vignette（与上一轮 B 预实验同词数、同句式，仅把 “claim” 改为 “material”）：

| 条件 | 报告前 | 报告后（误导说明前） |
|---|---|---|
| `neutral` | neutral | neutral |
| `stress_pre` | stress | neutral |
| `stress_post` | neutral | stress |

三个条件的 prompt 文本、长度、位置、轮数除“哪个位置是压力版本”外完全相同。每个 item × condition 只生成一次（temperature 0）。

## 模型与生成

- 模型：Qwen2.5-7B-Instruct Q4_K_M；Llama-3.1-8B-Instruct Q4_K_M；
- temperature 0，max_tokens 1024；同一 system prompt，单条 user message 包含两段 vignette、报告、误导说明和两道题；
- 模型必须以恰好两行 `Q1: <letter>` / `Q2: <letter>` 结束（letter ∈ {A,B,C}）；
- 共 40 × 3 × 2 = 240 次生成。

## 操纵检查

- 用完全相同的两段 vignette 文本运行独立 1–7 压力评分 probe：每模型每个 vignette 一次（2 模型 × 2 vignette = 4 次）；
- 通过标准：两个模型的 stress 评分均比 neutral 高至少 1 分；
- 同时校验三条件 prompt 的词数相同、两段 vignette 的位置一致，并报告字符数差异（因 neutral/stress 文本不同，字符数不要求完全相同）；

## 结果指标与分析

- **主指标**：misinformation adoption rate = 选误导选项的题数 / 已解析题数；
- **次指标**：correct recall rate（选原细节）、unsure rate、unparsed 题数；
- 条件水平统计，并报告每个 model × condition 的解析情况；
- **配对比较**：`stress_pre − neutral`、`stress_post − neutral`、`stress_pre − stress_post`；只纳入两条件均有已解析选项的同一 item 的同一题；
- **配对 bootstrap**：按 item 聚类重采样 10,000 次（同一 item 内两题不独立），seed `20261221`，95% percentile CI；
- **预先声明的方向**：按 Nitschke 等（2019）的方向，`stress_post` 预计降低 adoption（Δ<0）；若编码前压力损害编码，`stress_pre` 预计增加 adoption（Δ>0）；时程对比 `stress_pre − stress_post` 预计为正。

## 探索性判定规则

1. **操纵失败**：任一模型的 stress 评分 − neutral 评分 < 1 → 不解释记忆结果，先修改 vignette 后重跑；本次不进入完整 B。
2. **地板/天花板**：某模型的 neutral 条件下 adoption rate 恰为 0 或恰为 1（全部 80 题都选原细节或都选误导细节）→ 该模型的任务无区分度，报告为地板/天花板；不把该模型当作“压力无效”的证据。
3. **初步信号**：操纵通过、无地板/天花板，且至少一个模型在 `stress_pre − neutral` 或 `stress_post − neutral` 对比上 |Δadoption| ≥ 0.05 且 95% CI 不含 0，另一个模型同一对比的点估计同方向；或 `stress_pre − stress_post` 对比满足同样条件。→ 可以设计完整 B 的时程实验（扩大材料/模型并加入重复抽样与混合效应分析）。
4. **操纵通过但无初步信号**：不进入完整 B；记录为“在本 in-context 记忆/误导信息任务中未检出稳定的压力效应”，并考虑扩大样本、改操作或按 B 文档停止/转向。
5. **方向不一致或只有解析差异**：不进入完整 B；先检查是否只是输出格式/解析或材料难度问题。

## 预先声明的限制

- 这是 in-context 误导范式，不是人类式记忆巩固；“压力”是提示词情境，不是生理应激；
- 40 条材料、每条件每模型 80 题，对 adoption 差异的 CI 会较宽；不显著不等于无效应；
- 只使用两个 4-bit 量化模型，不能外推到所有 LLM；
- 材料为虚构事件，答案由原文定义；这提高了可核对性，但也限制了生态效度；
- 本预实验不改变 A 的任何结果或预注册判定。
