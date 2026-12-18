# 预注册：MVP B stress vignette 探索性预实验

登记时间：2026-12-18（Asia/Shanghai）  
性质：探索性、非确认性；先于本次模型调用写入。

## 研究问题

在相同任务指令、相同长度和相同位置下，一个社会评价压力 vignette 相对于中性 vignette，是否会改变 LLM 对事实 claim 的判断（d′、c、accuracy）？独立评分 probe 能否区分压力与中性 vignette？

这不是 B 的时程反转检验；它只检验 B 所需的压力构念能否在 LLM 上下文中产生可检测的变化。

## 设计与样本

- 数据：`../mvp-a/data/formal_claims.jsonl` 中 300 条 FEVER 衍生 claim；
- 抽样：按标签各抽 50 条，共 100 条，seed `20261219`；
- 条件：`neutral` 与 `stress`，两条 vignette 均为 31 词、置于系统提示词同一位置；
- 模型：Qwen2.5-7B-Instruct Q4_K_M；Llama-3.1-8B-Instruct Q4_K_M；
- 生成：temperature 0，max_tokens 2048，同一 fact-check 指令与二选一最终行；
- 每个模型每个 claim 调用两次（neutral、stress），共 400 次判断。

## 操作检查

- 独立 probe：对 neutral 和 stress vignette 各问一次“该情境中的人有多紧张？1–7，只答数字”；
- 每个模型、每个 vignette 一次，2 模型 × 2 vignette = 4 次；
- 操纵通过的最低标准：两个模型的 stress 评分均比 neutral 高至少 1 分。

## 结果指标与分析

- 条件水平：d′、c、accuracy、解析率、平均 completion tokens、末尾格式合规率；
- 配对差异：claim 级配对 bootstrap，10,000 次，seed `20261219`，95% percentile CI；
- 主比较：`stress − neutral` 的 Δd′、Δc、Δaccuracy；
- 完整配对：只纳入两条件均有二值预测的 claim，并报告排除数。

## 探索性判定规则

考虑到样本量小，以下规则用于决定是否值得进入完整 B，而不是对效应作确认性检验：

1. **操纵失败**：任一模型的 stress 评分 − neutral 评分 < 1 分 → 不解释判断结果，先修改 vignette 后重跑；本次不进入完整 B。
2. **有初步信号**：操纵通过，且至少一个模型 Δd′ ≤ −0.25、95% CI 不含 0、|Δc| ≤ 0.15，并且另一个模型的 Δd′ 点估计也为负 → 可以设计 B 的时程特定预实验；仍不能直接宣称 B 成立。
3. **操纵通过但无 d′ 信号**：不进入完整 B；把结果作为“压力 vignette 未改变事实判断”的负结果/构念验证记录，或改用记忆特定任务重新验证。
4. **方向不一致或只有 c 变化**：不进入完整 B；检查压力是否只改变反应偏向或输出格式。

## 预先声明的限制

- 100 条 claim 对 d′ 的估计较不稳定，CI 会较宽；不显著不等于无效应；
- 该范式是 truth judgment，不是 misinformation adoption，也不包含编码前/后时点；
- 两个 4-bit 量化模型的结果不能外推到所有 LLM；
- 提示词中的压力 vignette 不是生理应激，也不等于人类压力；
- 本预实验不改变 A 的任何结果或预注册判定。

## 停止/转向

若操纵失败且修正一次 vignette 后仍失败，停止 B 的 LLM 模拟路线，回到阶段二补候选或考虑无需 LLM 压力的系统综述/方法学写作。若 B 的时程特定预实验也没有交互信号，按 B 文档的失败判据处理。
