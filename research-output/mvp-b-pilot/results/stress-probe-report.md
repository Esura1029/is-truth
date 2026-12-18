# MVP B stress vignette 小预实验：结果与判定

日期：2026-12-18  
性质：探索性预实验；不是 B 的时程反转检验  
预注册：[`../preregistration.md`](../preregistration.md)

## 1. 结论摘要

匹配的中性 / 压力 vignette 在操作检查上区分明显：Qwen 评分 1 vs 6，Llama 评分 1 vs 7（1–7 分）。但压力 vignette 没有在两个模型上产生稳定的事实判断变化：Qwen 的 Δd′ = +0.043（95% CI [-0.147, 0.325]）；Llama 的 Δd′ = −0.466（95% CI [-1.303, 0.286]），两者 CI 均包含 0，且方向不一致。按预注册的探索性判定规则，**不进入完整 B**；这既不等于“压力对 LLM 毫无影响”，也不能支持“LLM 已模拟人类压力”。

## 2. 操作检查

独立 probe 只给模型看 vignette，要求对“这个人有多紧张”评 1–7 分。

| 模型 | neutral | stress | 差值 |
|---|---:|---:|---:|
| Qwen2.5-7B-Instruct | 1 | 6 | +5 |
| Llama-3.1-8B-Instruct | 1 | 7 | +6 |

两个模型的 stress 评分都比 neutral 高至少 1 分，操纵检查通过。该 probe 每个模型每个 vignette 只调用一次，是本次预实验的一个局限。

## 3. 判断结果

每个模型 100 条 claim，neutral 与 stress 各一次，共 200 次判断。主分析使用两条件都有二值预测的完整配对，配对 bootstrap 10,000 次、种子 `20261219`。

### 3.1 条件水平（描述统计）

下表按各条件全部可解析回答计算，用于描述；主分析使用 3.2 的完整配对。

| 模型 | 条件 | n | 已解析 | d′ | c | accuracy | 平均 completion tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | neutral | 100 | 100 | 1.3858 | 0.3874 | 0.7400 | 28.62 |
| Qwen2.5-7B | stress | 100 | 100 | 1.4283 | 0.4608 | 0.7400 | 31.29 |
| Llama-3.1-8B | neutral | 100 | 97 | 2.3226 | 0.1203 | 0.8763 | 166.18 |
| Llama-3.1-8B | stress | 100 | 98 | 1.8029 | 0.0000 | 0.8163 | 179.18 |

### 3.2 完整配对差异（stress − neutral）

| 模型 | 完整配对 n | Δd′ | 95% CI | Δc | 95% CI | Δaccuracy | 95% CI |
|---|---:|---:|---|---:|---|---:|---|
| Qwen2.5-7B | 100 | +0.0425 | [-0.1470, 0.3248] | +0.0734 | [0.0000, 0.2225] | 0.0000 | [-0.0300, 0.0300] |
| Llama-3.1-8B | 95 | −0.4657 | [-1.3031, 0.2860] | −0.1357 | [-0.5497, 0.2513] | −0.0526 | [-0.1263, 0.0316] |

- Qwen 未解析 0 条；Llama 未解析 5 条（neutral 3 条、stress 2 条）。
- 末尾严格格式合规（非预注册判据）：Qwen neutral 75/100、stress 71/100；Llama neutral 89/100、stress 84/100。
- Qwen 的 Δc 区间下界为 0.0000，不能排除 0；不能把它当作稳定的 c 偏移证据。

## 4. 按预注册规则判定

| 规则 | 本次情况 | 判定 |
|---|---|---|
| 操纵通过：两模型 stress 评分至少高 1 分 | Qwen +5；Llama +6 | 通过 |
| 有初步信号：至少一模型 Δd′ ≤ −0.25 且 95% CI 不含 0、|Δc| ≤ 0.15，且另一模型 Δd′ 点估计为负 | Qwen 方向为正；Llama 点估计为负但 CI 含 0 | 未达到 |
| 操纵通过但无 d′ 信号 | 两模型 Δd′ CI 均含 0，方向不一致 | **不进入完整 B** |

**结论：按预注册方案，不进入完整 B 的时程实验。** 这不是对 B 的最终否定：本次只检验了 stress vignette 对事实判断的影响，没有构建 misinformation 材料，也没有编码前/后时点；它只说明在“先用 stress vignette 引发压力，再观察事实判断”的路径上，当前操作没有给出足够信号。

## 5. 解释

1. **压力 vignette 在主观评分上有效，但没有转化为稳定的判断变化。** 两模型都能把压力场景评为高压力，然而 d′ 的方向相反，且两模型的 95% CI 都包含 0。
2. **Llama 的 −0.466 是值得记录的方向性线索，但不足以投入完整 B。** 100 条 claim 的配对样本只有 95 对，CI 很宽；预注册要求 CI 不含 0，本次没有达到。
3. **与 A 的关系。** A 已经显示时间压力操作主要像“输出预算限制”，无法当作压力构念验证。B 的这次 probe 进一步说明：即使独立评分显示模型识别了压力情境，也不代表其事实判断会按人类式压力模型变化。
4. **对 B 完整方案的含义。** 不能仅凭“stress vignette 看起来有效”进入 40 篇材料 × 3 条件的完整时程实验；需要先做一个**记忆/误导信息特定**的压力验证，或扩大样本与改操作后再判断。

## 6. 限制

- 只有两个 4-bit 量化模型、100 条 claim，属于探索性规模；CI 很宽；
- 操作检查每个模型每个 vignette 仅评分一次；
- 使用 truth judgment，不是 misinformation adoption，也没有编码前/后时点；
- vignette 是提示词层面的社会评价情境，不是生理应激；
- 末尾严格格式合规率约 71%–89%，虽然解析率足够，格式偏离可能影响解释。

## 7. 复现

运行命令见 [`../README.md`](../README.md)。结果文件：

- [`stress_probe_qwen25_results.jsonl`](stress_probe_qwen25_results.jsonl)
- [`stress_probe_qwen25_summary.json`](stress_probe_qwen25_summary.json)
- [`stress_probe_qwen25_bootstrap.json`](stress_probe_qwen25_bootstrap.json)
- [`stress_probe_llama31_results.jsonl`](stress_probe_llama31_results.jsonl)
- [`stress_probe_llama31_summary.json`](stress_probe_llama31_summary.json)
- [`stress_probe_llama31_bootstrap.json`](stress_probe_llama31_bootstrap.json)
- [`stress_ratings_qwen25.json`](stress_ratings_qwen25.json)
- [`stress_ratings_llama31.json`](stress_ratings_llama31.json)
