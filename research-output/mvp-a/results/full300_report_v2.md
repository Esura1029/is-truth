# MVP A v2 预注册复核结果

日期：2026-12-18  
数据：FEVER v1.0 衍生 300 条 claim（150 真/150 假，长度配对，seed `20261218`）  
模型：Qwen2.5-7B-Instruct Q4_K_M、Llama-3.1-8B-Instruct Q4_K_M  
运行 seed：`20261219`，temperature 0  
预注册文件：[`preregistration-v2.md`](../preregistration-v2.md)  
条件文件：[`configs/conditions_v2.json`](../configs/conditions_v2.json)

## 1. 修订内容

v2 是在看到 v1 全量结果后作出的**确认性再检验**，不覆盖 v1：

- `control.max_tokens`：1024 → 2048；
- `control` 提示词明确要求最后一行只能是 `Final answer: TRUE` 或 `Final answer: FALSE`，不得输出 `UNKNOWN`，不确定也必须二选一，最后一行之后不得写文字；
- `pressure` 与 v1 完全相同（3 秒、不解释、上限 24 tokens）；
- 数据、模型、抽样、seed、temperature 不变。

## 2. 结果

### 2.1 条件水平描述统计

| 模型 | 条件 | n | 已解析 | 未解析 | d′ | c | accuracy | mean completion tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | control | 300 | 300 | 0 | 1.4871 | 0.3672 | 0.7567 | 129.54 |
| Qwen2.5-7B | pressure | 300 | 300 | 0 | 1.7281 | 0.5410 | 0.7733 | 2.35 |
| Llama-3.1-8B | control | 300 | 285 | 15 | 1.9962 | 0.1565 | 0.8386 | 249.97 |
| Llama-3.1-8B | pressure | 300 | 300 | 0 | 1.6303 | 0.1850 | 0.7895 | 4.00 |

### 2.2 配对 bootstrap（10,000 次，seed 20261219，95% percentile CI）

主分析只使用 control 与 pressure 都有二值预测的完整配对：

| 模型 | 完整配对 n | Δd′ `pressure − control` | Δd′ 95% CI | Δc | Δc 95% CI | Δaccuracy | Δaccuracy 95% CI |
|---|---:|---:|---|---:|---|---:|---|
| Qwen2.5-7B | 300 | **+0.2410** | [-0.0965, 0.6005] | **+0.1738** | [0.0052, 0.3550] | +0.0167 | [-0.0267, 0.0567] |
| Llama-3.1-8B | 285 | **−0.3658** | [-0.7423, 0.0073] | +0.0285 | [-0.1549, 0.2171] | −0.0491 | [-0.0982, 0.0000] |

## 3. 预注册判据逐条判定

| 预注册判据 | Qwen2.5-7B | Llama-3.1-8B | 判定 |
|---|---|---|---|
| Δd′ ≤ −0.25 | Δd′ = +0.2410，方向相反 | Δd′ = −0.3658，满足幅度 | **失败**（Qwen 不满足） |
| Δd′ 的 95% CI 不含 0 | CI 包含 0 且为正 | CI 包含 0（上界 +0.0073） | **失败**（两模型都不满足） |
| ｜Δc｜ ≤ 0.15 | Δc = +0.1738，超出 | Δc = +0.0285，满足 | **失败**（Qwen 不满足） |
| 两模型方向一致 | d′ 上升 | d′ 下降 | **失败** |
| 操纵检查：pressure 的平均 tokens 明显低于 control | 2.35 vs 129.54 | 4.00 vs 249.97 | 通过（很强） |
| 每模型每条件解析率 ≥95%（≥285/300） | control 300/300；pressure 300/300 | control 285/300 = 95.0%；pressure 300/300 | 按预注册的解析口径通过，但 Llama control 恰好压线 |

**总体判定：v2 未满足预注册成功判据。** 两模型方向相反，且两个模型的 d′ 差值 95% CI 都包含 0，Qwen 的 c 偏移还超过 0.15。

## 4. 未解析输出的敏感性分析

Qwen v2 没有未解析输出。Llama v2 的 15 条未解析全部在 control 条件。按预注册方案分别将未解析 control 全部填为 TRUE 或 FALSE 后重算（配对 bootstrap 同为 10,000 次、seed 20261219）：

| Llama 处理方式 | n | Δd′ | Δd′ 95% CI | Δc | Δc 95% CI |
|---|---:|---:|---|---:|---|
| 完整配对（主分析） | 285 | −0.3658 | [-0.7423, 0.0073] | +0.0285 | [-0.1549, 0.2171] |
| 未解析 control 全填 TRUE | 300 | −0.2875 | [-0.6680, 0.0815] | +0.1437 | [-0.0400, 0.3336] |
| 未解析 control 全填 FALSE | 300 | −0.2140 | [-0.5872, 0.1470] | −0.0457 | [-0.2277, 0.1329] |

三种处理下 d′ 差值的 95% CI 都包含 0。填充 TRUE 时 Δc 接近 0.15，但区间仍跨 0。**结论不因缺失值处理而改变，不能靠填充把 Llama 的 d′ 下降判为显著。**

## 5. 末尾格式合规性（非预注册成功判据，但需报告）

逐条检查最后一行是否恰为 `Final answer: TRUE` 或 `Final answer: FALSE`：

| 模型 | control | pressure |
|---|---:|---:|
| Qwen2.5-7B | 260/300 | 135/300 |
| Llama-3.1-8B | 274/300 | 300/300 |

Qwen 的 pressure 条件有大量输出直接是裸 `FALSE`（165 条），不是要求的 `Final answer: FALSE`；这些仍被解析器识别为二值预测，因此预注册的**解析率**门槛通过，但提示词的原样遵守率并不等于 100%。Llama control 的 15 条未解析中有 13 条达到 2048-token 上限、5 条输出 `UNKNOWN`、4 条结尾未形成可解析的最终答案（部分可同时属于多类）。

## 6. 解释

1. **Qwen 没有复现人类时间压力的参数签名。** 在 v2 中，pressure 相对 control 的 d′ 反而上升（+0.2410，CI 跨 0），同时 c 上升（+0.1738，CI 整个在 0 上方）。这与 Sultan et al. (2022) 的人类时间压力模式——d′ 下降、c 基本不变——相反。无论把 c 解读为更偏向 FALSE，还是把差异归因于 reasoning 被压缩，Qwen 都不能当作该人类锚点的有效 LLM 模拟。

2. **Llama 的表面对称性不稳健。** 点估计方向与人类锚点一致（d′ 下降 −0.366），但 95% CI 包含 0；未解析填充后效应缩小到 −0.214 至 −0.288，CI 仍包含 0。v1 中 Llama 的完整配对结果曾排除 0，但那是在 22/300 control 未解析、且 control 上限只有 1024 的条件下得到的；v2 放宽上限并要求二值末尾后，这一显著性没有保留下来。

3. **“时间压力”在 LLM 中主要约束了输出长度，而不是可确认的应激状态。** 操纵检查非常强：pressure 的平均 tokens 只有 2–4，control 是 130–250。这说明条件确实改变了生成预算和推理展开，但不能证明 LLM 处于类似人类的急性压力；pressure 可能同时删除了 reasoning、改变了回答风格，并引入格式效应。因此即使某个模型出现 d′ 下降，也需要先区分“压力”与“剥夺推理/改变输出分布”的混杂。

4. **结论：MVP A 未成立。** 这不是“两模型都不显著”的单一问题，而是方向上的一致性和显著性的双重失败：Qwen 反向且 c 越界；Llama 方向对但 d′ CI 跨 0，且缺失值填充不改变结论。

## 7. 限制

- 仅两个 4-bit 量化模型、一个数据集（FEVER 衍生 claim，300 条），外推到其他模型和真实新闻判断需谨慎；
- LLM 的 “time pressure” 只能通过提示词和 token 上限操作，不能等同于人类生理/心理应激；
- Qwen 的 pressure 输出末尾格式合规率仅 45%，虽然解析率 100%，但格式偏离可能影响行为解释；
- v2 是看到 v1 后的预注册再检验，不是独立的外部重复；
- 未进行人类被试对照；人类锚点来自已发表文献而非本次实测。

## 8. 运行与复现

```bash
cd research-output/mvp-a

# v2 条件与数据
python scripts/run_experiment.py \
  --data data/formal_claims.jsonl \
  --conditions configs/conditions_v2.json \
  --seed 20261219 \
  --run-name full300_qwen25_v2

python scripts/run_experiment.py \
  --config configs/llama31.json \
  --data data/formal_claims.jsonl \
  --conditions configs/conditions_v2.json \
  --seed 20261219 \
  --run-name full300_llama31_v2

# 配对 bootstrap
python scripts/paired_bootstrap.py \
  --results results/full300_qwen25_v2_results.jsonl \
  --out results/full300_qwen25_v2_bootstrap.json

python scripts/paired_bootstrap.py \
  --results results/full300_llama31_v2_results.jsonl \
  --out results/full300_llama31_v2_bootstrap.json
```

结果文件：

- [`full300_qwen25_v2_results.jsonl`](full300_qwen25_v2_results.jsonl)
- [`full300_qwen25_v2_summary.json`](full300_qwen25_v2_summary.json)
- [`full300_qwen25_v2_bootstrap.json`](full300_qwen25_v2_bootstrap.json)
- [`full300_llama31_v2_results.jsonl`](full300_llama31_v2_results.jsonl)
- [`full300_llama31_v2_summary.json`](full300_llama31_v2_summary.json)
- [`full300_llama31_v2_bootstrap.json`](full300_llama31_v2_bootstrap.json)

## 9. 预注册偏离

未发现需要报告的偏离。v2 的模型调用在预注册 commit `e166f41` 之后执行；v2 未按内容或结果删除 claim；未解析输出全部保留并按预注册方案分析。`scripts/paired_bootstrap.py` 的主分析口径为“完整配对”，排除的任何 claim 都在 JSON 中通过 `n_excluded_incomplete` 报告。
