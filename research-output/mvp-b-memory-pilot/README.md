# MVP B 记忆/误导信息特定压力预实验

本目录是 B 方向的**探索性前置验证**：检查已通过评分操纵检查的社会评价压力 vignette，是否会改变“刚读过的短报告细节”对后续误导说明的采纳率（in-context misinformation adoption）。它不检验 B 的核心“编码前 vs 编码后”记忆时程假设。

**状态：已完成（2026-12-21）。** 操纵检查通过（Qwen 1→7，Llama 1→7），材料与条件校验通过；但两模型的 adoption 都没有稳定压力效应。按预注册规则第 4 条，不进入完整 B。结果与判定见 [`results/memory-pilot-report.md`](results/memory-pilot-report.md)。

## 设计

- 自建 40 条虚构短报告，每条含 2 个可核对细节（共 80 题/条件/模型），每篇配 1 段同时改写两个细节的后续误导说明，每题三选一：原细节 / 误导细节 / Not sure；
- 选项顺序由 seed `20261221` 随机化；自动校验原细节只出现在报告、误导细节只出现在说明；
- 条件：`neutral`、`stress_pre`、`stress_post`；三个条件都在报告前后各放一段 31 词 vignette，仅“哪个位置使用压力版本”不同；
- 模型：Qwen2.5-7B-Instruct Q4_K_M、Llama-3.1-8B-Instruct Q4_K_M；temperature 0，max_tokens 1024；
- 每模型 40 × 3 = 120 次生成，共 240 次；主指标为 adoption；配对 bootstrap 10,000 次、按 item 聚类、seed `20261221`；
- 独立评分 probe 用同一批 vignette，让模型给压力程度打 1–7 分。

## 文件

| 路径 | 用途 |
|---|---|
| `preregistration.md` | 预注册方案、判据与限制 |
| `configs/vignettes_memory.json` | 中性/压力 vignette |
| `configs/conditions_memory.json` | 三条件说明 |
| `data/memory_items.jsonl` | 40 条 main + 4 条 practice 材料 |
| `scripts/prepare_memory_items.py` | 生成材料并写 manifest |
| `scripts/run_memory_experiment.py` | 运行三轮/两模型生成 |
| `scripts/analyze_memory_probe.py` | 条件水平与配对 bootstrap 分析 |
| `results/memory-pilot-report.md` | 结果报告与判定 |

## 运行

在服务器仓库根目录下（`Qwen` 与 `Llama` 可分别用一张 GPU 并行）：

```bash
cd research-output/mvp-b-memory-pilot

python scripts/run_memory_experiment.py \
  --config ../mvp-a/configs/smoke.json \
  --split main \
  --run-name qwen25_memory_pilot \
  --overwrite

python scripts/run_memory_experiment.py \
  --config ../mvp-a/configs/llama31.json \
  --split main \
  --run-name llama31_memory_pilot \
  --overwrite

python scripts/analyze_memory_probe.py \
  --results results/qwen25_memory_pilot.jsonl \
  --results results/llama31_memory_pilot.jsonl \
  --out results/analysis_main.json
```

操作检查（使用上一轮 B 预实验的评分脚本）：

```bash
python ../mvp-b-pilot/scripts/stress_rating_probe.py \
  --vignettes configs/vignettes_memory.json \
  --config ../mvp-a/configs/smoke.json \
  --out results/rating_qwen25.json

python ../mvp-b-pilot/scripts/stress_rating_probe.py \
  --vignettes configs/vignettes_memory.json \
  --config ../mvp-a/configs/llama31.json \
  --out results/rating_llama31.json
```

## 解释边界

- 本次是探索性规模（40 条材料、两个 4-bit 模型），CI 较宽，不能把“未检出”当作不存在；
- 压力是提示词情境，不是生理应激；任务是 in-context 误导，不是人类式记忆巩固；
- Qwen 在 neutral 下已高采纳误导说明，Llama 在 neutral 下高选择原报告；这更像来源竞争，而非压力操纵；
- 按预注册不进入完整 B；若要继续，需要先找到中性 adoption 居中的任务，或按 B 文档停止/转向。
