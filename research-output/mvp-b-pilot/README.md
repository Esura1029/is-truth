# MVP B stress 小预实验

本目录是 B 方向的**探索性小预实验**，只回答一个前置问题：一个与中性 vignette 在长度、位置和句式上匹配的社会评价压力 vignette，是否真的会改变 LLM 的事实判断？它不检验 B 的核心“时程反转（编码前 vs 编码后）”假设，也不使用 misinformation 材料。

这个预实验是在 MVP A 的负结果之后启动的：A 的 time-pressure 操作主要压缩了输出长度，未能复现人类 SDT 签名。因此在投入 B 的完整材料构建前，先检查 stress vignette 能否产生可检测的判断变化；若没有，就不进入完整 B，或改用记忆/编码特定范式重新验证。

**状态：已完成（2026-12-18）。** 操纵检查通过（Qwen 1→6，Llama 1→7），但两个模型都没有得到稳定的 d′ 变化；按预注册规则不进入完整 B。结果与判定见 [`results/stress-probe-report.md`](results/stress-probe-report.md)。

后续的记忆/误导信息特定压力验证已完成（2026-12-21），见 [`../mvp-b-memory-pilot/results/memory-pilot-report.md`](../mvp-b-memory-pilot/results/memory-pilot-report.md)：操纵评分通过（1→7），但两模型的 misinformation adoption 均无稳定压力效应，按预注册同样不进入完整 B。

## 文件

| 路径 | 用途 |
|---|---|
| `preregistration.md` | 预注册的探索性方案、判据和限制 |
| `configs/stress_vignettes.json` | 中性 / 压力 vignette 文本与词数统计 |
| `configs/conditions_stress_probe.json` | 两个条件的完整系统提示词（vignette + 相同判断指令） |
| `scripts/stress_rating_probe.py` | 独立操作检查：让模型给 vignette 的“压力程度”打 1–7 分 |
| `results/` | 运行输出（运行后生成） |

已生成的结果报告：[`results/stress-probe-report.md`](results/stress-probe-report.md)。

## 设计

- 100 条 FEVER 衍生 claim（50 真 / 50 假），来自 `../mvp-a/data/formal_claims.jsonl`，seed `20261219`；
- 条件：`neutral`（中性 vignette）和 `stress`（压力 vignette）；
- 两个 vignette 均为 31 词、同一位置，只有内容不同；不包含明确的时间限制；
- 模型：Qwen2.5-7B-Instruct Q4_K_M 与 Llama-3.1-8B-Instruct Q4_K_M，temperature 0，最多 2048 tokens；
- 主指标：d′、c、accuracy；配对 bootstrap 10,000 次；
- 操作检查：独立评分 probe，每个 vignette 每个模型评 1–7。

## 运行

在服务器仓库根目录下，先同步本目录，然后运行（Qwen 和 Llama 可以并行，分别使用一张 GPU）：

```bash
cd research-output/mvp-b-pilot

python ../mvp-a/scripts/run_experiment.py \
  --config ../mvp-a/configs/smoke.json \
  --data ../mvp-a/data/formal_claims.jsonl \
  --conditions configs/conditions_stress_probe.json \
  --sample-per-label 50 \
  --seed 20261219 \
  --output-dir results \
  --run-name stress_probe_qwen25

python ../mvp-a/scripts/run_experiment.py \
  --config ../mvp-a/configs/llama31.json \
  --data ../mvp-a/data/formal_claims.jsonl \
  --conditions configs/conditions_stress_probe.json \
  --sample-per-label 50 \
  --seed 20261219 \
  --output-dir results \
  --run-name stress_probe_llama31
```

配对 bootstrap（条件名不是 control/pressure，需显式指定）：

```bash
python ../mvp-a/scripts/paired_bootstrap.py \
  --results results/stress_probe_qwen25_results.jsonl \
  --control neutral \
  --pressure stress \
  --out results/stress_probe_qwen25_bootstrap.json

python ../mvp-a/scripts/paired_bootstrap.py \
  --results results/stress_probe_llama31_results.jsonl \
  --control neutral \
  --pressure stress \
  --out results/stress_probe_llama31_bootstrap.json
```

操作检查：

```bash
python scripts/stress_rating_probe.py \
  --config ../mvp-a/configs/smoke.json \
  --out results/stress_ratings_qwen25.json

python scripts/stress_rating_probe.py \
  --config ../mvp-a/configs/llama31.json \
  --out results/stress_ratings_llama31.json
```

## 解释边界

- 本预实验只检查“压力 vignette 是否改变事实判断”，不检查 misinformation 采纳、编码时点或巩固机制；
- 100 条 claim 是探索性规模，CI 会较宽，不能把“未检出”当作不存在；
- 如果评分操纵检查失败，判断结果没有解释力，应先修 vignette；
- 即使出现 d′ 下降，也不能直接推出 B 的时程反转成立；需要下一步专门的材料与位置控制预实验。
