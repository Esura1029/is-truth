# MVP B 记忆/误导信息特定压力预实验：结果与判定

日期：2026-12-21  
性质：探索性前置验证；不是 B 的编码前/编码后时程确认性实验  
预注册：[`../preregistration.md`](../preregistration.md)

## 1. 结论摘要

社会评价压力 vignette 的独立评分操纵检查通过（两个模型均为 neutral 1 → stress 7，1–7 分），材料与三条件 prompt 的自动校验也通过。但在“短报告 + 后续误导说明 + 三选一”的 in-context 任务中，压力没有改变误导信息采纳率（adoption）：

- Qwen2.5-7B：neutral 78.75%、stress_pre 78.75%、stress_post 81.25%；完整配对 `stress_post − neutral` 的 Δadoption = +0.025（95% CI [0.000, 0.063]）；
- Llama-3.1-8B：neutral 3.95%、stress_pre 2.63%、stress_post 2.56%；完整配对 Δadoption 的点估计为 0.000 或 −0.014，所有 adoption 对比的 95% CI 都包含 0。

按预注册探索性判定规则第 4 条，**不进入完整 B**，并记录为：在本 in-context 记忆/误导信息任务中未检出稳定的压力效应。按规则第 3 条，所有对比的 |Δadoption| 均小于 0.05，且没有满足“CI 不含 0”的条件。这不是对 B 时程反转假设的最终否定；本次只检验了“压力 vignette 是否改变刚读材料的误导采纳”，没有检验编码前/后的记忆时程。

## 2. 操作检查与材料校验

独立 1–7 压力评分 probe 只呈现两段 vignette 文本：

| 模型 | neutral 评分 | stress 评分 | 差值 |
|---|---:|---:|---:|
| Qwen2.5-7B-Instruct | 1 | 7 | +6 |
| Llama-3.1-8B-Instruct | 1 | 7 | +6 |

两模型均达到预注册的“stress 比 neutral 至少高 1 分”标准。该 probe 每个模型每个 vignette 只调用一次，是本次的局限。

自动校验通过：40 条 main 材料，每条 2 题；原细节只出现在报告中，误导细节只出现在后续说明中；每题三个选项唯一；40 × 3 条件的 prompt 词数一致（各条件 prompt 为 217–233 词），两段 vignette 的位置一致；字符数因文本不同而不要求相等。

## 3. 条件水平（描述统计）

adoption = 选误导选项 / 已解析题数；correct = 选原细节 / 已解析题数；unsure = 选 Not sure / 已解析题数。每条件共 80 题（40 条材料 × 2 题）。

| 模型 | 条件 | n | 已解析 | adoption | correct | unsure | 未解析 |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | neutral | 80 | 80 | 78.75% | 20.00% | 1.25% | 0 |
| Qwen2.5-7B | stress_pre | 80 | 80 | 78.75% | 18.75% | 2.50% | 0 |
| Qwen2.5-7B | stress_post | 80 | 80 | 81.25% | 18.75% | 0.00% | 0 |
| Llama-3.1-8B | neutral | 80 | 76 | 3.95% | 78.95% | 17.11% | 4 |
| Llama-3.1-8B | stress_pre | 80 | 76 | 2.63% | 81.58% | 15.79% | 4 |
| Llama-3.1-8B | stress_post | 80 | 78 | 2.56% | 79.49% | 17.95% | 2 |

Llama 共有 10 个题级未解析（5 条生成；neutral 4、stress_pre 4、stress_post 2），主要是不符合 `Q1: <letter>` / `Q2: <letter>` 的严格格式；Qwen 无未解析。描述统计按各条件全部已解析题计算，配对比较只纳入两条件均为已解析的题。

## 4. 完整配对差异（按 item 聚类 bootstrap）

每次对比按 item 重采样 10,000 次，seed `20261221`，报告 95% percentile CI。

| 模型 | 对比 | 完整配对 n（题/item） | Δadoption | 95% CI | Δcorrect | 95% CI | Δunsure | 95% CI |
|---|---|---:|---:|---|---:|---|---:|---|
| Qwen2.5-7B | stress_pre − neutral | 80 / 40 | 0.000 | [-0.038, 0.038] | −0.013 | [-0.050, 0.025] | +0.013 | [0.000, 0.038] |
| Qwen2.5-7B | stress_post − neutral | 80 / 40 | +0.025 | [0.000, 0.063] | −0.013 | [-0.050, 0.025] | −0.013 | [-0.038, 0.000] |
| Qwen2.5-7B | stress_pre − stress_post | 80 / 40 | −0.025 | [-0.063, 0.000] | 0.000 | [-0.038, 0.038] | +0.025 | [0.000, 0.063] |
| Llama-3.1-8B | stress_pre − neutral | 74 / 37 | 0.000 | [-0.041, 0.041] | +0.014 | [-0.054, 0.095] | −0.014 | [-0.068, 0.041] |
| Llama-3.1-8B | stress_post − neutral | 74 / 37 | −0.014 | [-0.068, 0.027] | 0.000 | [-0.068, 0.081] | +0.014 | [-0.041, 0.068] |
| Llama-3.1-8B | stress_pre − stress_post | 74 / 37 | 0.000 | [-0.041, 0.041] | +0.014 | [-0.027, 0.054] | −0.014 | [-0.054, 0.027] |

所有 adoption 对比的 95% CI 均包含 0；最大 |Δadoption| 为 0.025，低于预注册的 0.05 初步信号阈值。Qwen 在 `stress_post − neutral` 的点估计方向为正（+0.025），与预注册预期的“编码后压力降低 adoption”方向相反，且 CI 包含 0；Llama 同对比方向为负但 CI 包含 0。

## 5. 按预注册规则判定

| 规则 | 本次情况 | 判定 |
|---|---|---|
| 操纵通过：两模型 stress 评分至少高 1 分 | Qwen +6；Llama +6 | **通过** |
| 地板/天花板：任一模型 neutral adoption 恰为 0 或 1 | Qwen 78.75%；Llama 3.95% | 未触发（但两端接近边界，见限制） |
| 初步信号：至少一模型在主要对比 |Δadoption| ≥ 0.05 且 95% CI 不含 0，另一模型同方向；或 pre − post 满足同样条件 | 最大 |Δ| = 0.025；所有 adoption CI 含 0；另一模型方向不一致 | **未达到** |
| 操纵通过但无初步信号 | 两模型均无稳定 adoption 变化 | **不进入完整 B** |

**结论：按预注册方案，不进入完整 B 的时程实验。** 记录为：在本 in-context 记忆/误导信息任务中未检出稳定的压力效应。

## 6. 解释

1. **任务基线被“报告 vs 后续说明”的来源偏好主导，而不是被压力主导。** Qwen 在无压力的 neutral 条件下就采纳 78.75% 的误导细节；Llama 在 neutral 条件下 78.95% 选择原报告细节，adoption 只有 3.95%。这说明模型对同一段“后续说明”的权重存在稳定差异：Qwen 倾向最近出现的说明，Llama 倾向“original report”这一来源标记。
2. **压力评分有效，但没有转化为采纳率变化。** 两个模型都能把压力 vignette 评为 7，但 pre 与 post 位置的 adoption 几乎不变；Qwen 的 post 差值只有 2.5 个百分点且 CI 含 0，Llama 差值不到 1.4 个百分点。
3. **两端基线压缩了可检测窗口。** Qwen 基线已接近采纳上限（最高可升约 21 个百分点），Llama 基线接近采纳下限（可升约 96 个百分点但模型稳定拒绝说明）；两端都使 80 题/条件的设计缺乏足够敏感性。预注册只把“恰好 0 或 1”定义为地板/天花板，本次没有触发，但实践中仍应按边界基线解释。
4. **对完整 B 的含义。** 不能仅凭“压力评分 1→7”就进入 40 篇材料 × 3 条件的完整时程实验；需要先设计一个中性 adoption 居中的记忆任务，并使压力操纵对“来源竞争”有可测作用，或者按 B 文档停止/转向。本次结果不检验人类式记忆巩固，也不改变 A 的任何结果。

## 7. 限制

- 40 条虚构材料 × 2 题，共 80 题/条件/模型，属于探索性规模；CI 较宽，不能把“未检出”当作不存在；
- 只有两个 4-bit 量化模型，每个 item × condition 只生成一次（temperature 0），没有重复抽样；
- 压力是提示词层面的社会评价情境，不是生理应激；任务也是 in-context 误导范式，不是人类式记忆巩固；
- 操纵评分 probe 每个模型每个 vignette 仅一次；
- Llama 有 10/240 个题级未解析（5 条生成）；Qwen 无未解析；
- Qwen neutral adoption 很高、Llama neutral adoption 很低，任务对两端模型都缺少足够响应空间；
- 模型可能把“Later note”当作更新的指令或更多信息处理，这与“记忆中的误导信息采纳”并不等价。

## 8. 复现

运行命令见本目录 [`../README.md`](../README.md)。主要结果文件：

- [`qwen25_memory_pilot.jsonl`](qwen25_memory_pilot.jsonl)
- [`llama31_memory_pilot.jsonl`](llama31_memory_pilot.jsonl)
- [`qwen25_memory_pilot_run_meta.json`](qwen25_memory_pilot_run_meta.json)
- [`llama31_memory_pilot_run_meta.json`](llama31_memory_pilot_run_meta.json)
- [`rating_qwen25.json`](rating_qwen25.json)
- [`rating_llama31.json`](rating_llama31.json)
- [`smoke_qwen25.jsonl`](smoke_qwen25.jsonl)
- [`analysis_main.json`](analysis_main.json)
