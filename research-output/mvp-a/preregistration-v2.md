# MVP A 预注册修订 v2：二值末尾格式与 control token 上限

写于 2026-12-18，v2 运行前。此文件在仓库中提交，作为本次修订的时间戳预注册；它不是 OSF 正式注册。

## 1. 背景与目的

已完成的 v1 全量（300 条、两个模型）结果已可见：

- Qwen2.5-7B：Δd′ = +0.111（95% CI [-0.235, 0.484]），Δc = +0.239（95% CI [0.073, 0.424]）；未出现 d′ 下降，c 偏移超过 0.15。
- Llama-3.1-8B：完整配对 n=278 时 Δd′ = -0.405（95% CI [-0.762, -0.075]）、Δc = -0.061（95% CI [-0.232, 0.099]）；但 control 有 22/300（7.3%）输出无法解析为 TRUE/FALSE。
- 两模型方向不一致，v1 未满足“至少两个模型方向一致”的成功判据。

因此，v2 的目标是检验一个明确的修订后问题：**在 control 条件有足够 token 预算且明确要求最后一行只能是 TRUE/FALSE 时，Llama 的表面 d′ 下降是否仍然存在；Qwen 的结果是否仍然不支持锚点。** v1 的结果仍作为探索性结果保留，不删除、不改写。

## 2. 相对 v1 的变更

1. `control.max_tokens` 从 1024 改为 **2048**。
2. `control` 的 system prompt 末尾明确要求：最后一行必须是 `Final answer: TRUE` 或 `Final answer: FALSE`；不得输出 `UNKNOWN`；即使不确定也必须选择更可能的一类；最后一行之后不得再写文字。完整提示词见 `configs/conditions_v2.json`。
3. `pressure` 条件与 v1 完全相同（3 秒、不解释、上限 24 tokens、同一提示词）。
4. 数据、模型、抽样种子、温度和运行 seed 不变：正式数据 300 条（150 真/150 假，seed 20261218）、运行 seed 20261219、temperature 0、Qwen2.5-7B-Instruct Q4_K_M、Llama-3.1-8B-Instruct Q4_K_M。
5. 新运行的名称固定为 `full300_qwen25_v2` 和 `full300_llama31_v2`，结果单独保存，不覆盖 v1。

这是一次在看到 v1 后作出的修订，属于**确认性再检验**，不应把 v2 描述成对 v1 的事后补强。除以上列出的变动外，v2 运行期间不再改动提示词、数据、模型或解析规则。

## 3. 假设与成功判据

主假设沿用 MVP A：时间压力下 LLM 的判断出现与人类锚点一致的参数签名，即压力条件相对 control：

- 辨别力下降：`Δd′ = d′(pressure) - d′(control) ≤ -0.25`，且配对 bootstrap 的 95% CI 不含 0；
- 反应偏向基本不变：`|Δc| ≤ 0.15`；
- 两个模型方向一致；
- 操纵检查显示 pressure 的平均 completion tokens 明显低于 control。

两个模型都必须满足前两条，才判定 v2 成功；只有一个模型满足或两模型方向相反，判定为不成功。

## 4. 数据完整性门槛与缺失处理

- **预注册的格式门槛**：每个模型的每个条件至少 95% 的输出必须解析为 TRUE/FALSE（300 条中至少 285 条）。任何模型任一条件低于 95%，该模型视为“格式不符合”，不能用来支持成功结论，应报告为协议失败/结果不确定。
- 主分析：只使用 control 与 pressure 均有二值预测的完整配对，按 claim 重抽 10,000 次配对 bootstrap，seed 20261219。
- 敏感性分析：把未解析的 control（或 pressure）分别全部填为 TRUE、全部填为 FALSE，报告 Δd′ 与 Δc；若点估计或区间在填充方向上使 conclusion 改变，必须报告为不稳健，不得只报告完整配对的结果。
- 不按内容、标签或预测方向剔除 claim；不因结果调整阈值。

## 5. 分析流程

1. 使用 `scripts/run_experiment.py --conditions configs/conditions_v2.json` 在两个模型上跑完整 300 条。
2. 记录每条的原始回答、是否解析、token 用量与耗时；保留完整 jsonl。
3. 用 `scripts/paired_bootstrap.py` 计算完整配对的 Δd′、Δc 和准确率差值及 95% CI。
4. 报告每个模型每个条件的解析数、未解析数、d′、c、准确率、平均 tokens；再按上述门槛和成功判据判定。
5. 如果 v2 仍出现未解析输出，按第 4 节的格式门槛和敏感性分析处理，不得静默删除。

## 6. 预注册文件

- 条件文件：`configs/conditions_v2.json`
- 运行入口：`scripts/run_experiment.py`
- 预注册文件：本文件 `preregistration-v2.md`
- 分析脚本：`scripts/paired_bootstrap.py`

本文件先于 v2 的任何模型调用提交；提交后若需要更改，将在 `full300_report.md` 中逐条列为偏离预注册的偏差。
