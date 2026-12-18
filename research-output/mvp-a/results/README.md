# 运行产物

`scripts/smoke_test.py` 默认把结果写到本目录的 `smoke_results.json`。

该文件是测试产物，不是论文结果；正式实验应在数据版本、模型配置和预注册事项核实后单独保存。

`scripts/run_experiment.py` 写入 `<run-name>_results.jsonl`（逐条原始回答、解析结果、token 用量和耗时）和 `<run-name>_summary.json`（条件汇总）。当前已保存 `pilot50`：25 真 + 25 假，seed `20261219`，Qwen2.5-7B-Instruct Q4_K_M，control/pressure 各 50 次。它仍是 pilot，不是最终论文结果；正式 300 条运行前需确认条件措辞、配对模型和预注册事项。

`pilot50_bootstrap.json` 保存以 claim 为单位的配对 bootstrap（10,000 次，seed `20261219`）95% 区间；用于检查 pilot 的 d′/criterion 差异不确定性，不替代正式预注册分析。
