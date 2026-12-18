# MVP A 测试文件

本目录放 **MVP A（LLM 受压判断效度锚定）** 的测试代码、配置和正式数据构建脚本。模型原始文件不提交；数据集原始文件按需下载并加入 `.gitignore`。300 条正式数据由脚本生成并随仓库提交。

## 目录

| 路径 | 用途 |
|---|---|
| `src/config.py` | 读取 JSON 配置、解析分片 GGUF 路径 |
| `src/llm_client.py` | 直接加载 GGUF（llama.cpp）或调用 OpenAI 兼容服务 |
| `src/data.py` | 读取规范 JSONL 数据并校验标签 |
| `src/parsing.py` | 从模型回答解析 TRUE/FALSE |
| `src/sdt.py` | 计算 SDT 的 d′ 与 criterion |
| `configs/smoke.json` | 冒烟测试默认配置 |
| `configs/llama31.json` | Llama-3.1-8B-Instruct Q4_K_M 的配置 |
| `configs/conditions.json` | 对照/压力条件的提示词与生成 token 上限 |
| `configs/conditions_v2.json` | v2 预注册修订：control 上限 2048、强制末尾 TRUE/FALSE；pressure 不变 |
| `data/smoke_claims.jsonl` | 6 条测试claim（3 真、3 假） |
| `data/formal_claims.jsonl` | 300 条正式 claim（150 真、150 假，长度配对） |
| `data/formal_claims_manifest.json` | 正式数据的来源、许可、种子、抽样与长度统计 |
| `scripts/prepare_formal_data.py` | 下载/读取 FEVER v1.0 并生成 300 条正式数据 |
| `scripts/check_env.py` | 环境、模型、数据与后端连通性检查 |
| `scripts/smoke_test.py` | 端到端冒烟测试（读取 claim → 模型判断 → SDT） |
| `scripts/run_experiment.py` | 按条件运行正式实验，记录原始回答、token 用量和 SDT 汇总 |
| `tests/` | 不需要模型即可运行的单元测试 |
| `results/` | 冒烟测试输出目录（运行时自动创建） |

## 1. 准备模型

当前本地模型保存在仓库根目录的 `models/`，配置默认指向：

```
models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf
models/qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf
```

把这两个文件上传到新服务器后，可以：

1. 保持服务器仓库的 `models/` 相对路径不变；或
2. 在 `configs/smoke.json` 里把 `model_path` 改成服务器绝对路径；或
3. 设置环境变量 `MVP_A_MODEL_PATH` 覆盖。

也可以只指向第一名分片，或指向包含该模型的目录；代码会自动识别 `-00001-of-00002` 这种分片命名并校验全部 shard 是否存在。

## 2. 两种运行方式

### 方式 A：直接加载 GGUF（需要 llama-cpp-python）

```bash
python scripts/check_env.py
python scripts/smoke_test.py --backend llama_cpp
```

在 CUDA 服务器上建议使用与 CUDA 版本匹配的 `llama-cpp-python` 预编译 wheel；如果本机没有 CUDA 版 `llama-cpp-python`，不要用方式 A。

### 方式 B：调用 llama-server / vLLM 的 OpenAI 兼容接口（推荐先用这个）

先启动服务（示例，具体命令取决于服务器上 llama.cpp 或 vLLM 的安装方式），例如：

```bash
llama-server -m /path/to/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf \
  --host 127.0.0.1 --port 8000 -ngl 99
```

然后：

```bash
python scripts/smoke_test.py --backend openai \
  --api-base http://127.0.0.1:8000/v1 \
  --api-model qwen2.5-7b-instruct
```

配置里的 `api_key_env` 默认是 `OPENAI_API_KEY`：本地 llama-server 可不需要 key；如果服务要求 key，设置该环境变量即可（不要把 key 写进配置文件）。

## 3. 检查与测试

```bash
cd research-output/mvp-a
python -m unittest discover -s tests -v
python scripts/check_env.py
python scripts/smoke_test.py --backend llama_cpp
```

- `check_env.py` 默认只报告、不因缺少模型而返回失败；加 `--strict` 时，任一必需项不为 OK 则退出码为 1。必需项包括 Python、后端、模型、数据。
- 加 `--json` 可输出机器可读报告。
- 首次冒烟可先加 `--limit 2` 快速确认链路。
- 冒烟结果默认写入 `results/smoke_results.json`，包含每条 claim 的标签、预测、原始回答、耗时和 SDT 结果。
- 如果模型没有按要求只回答 TRUE/FALSE，脚本会记录 `prediction: null`；可通过 `--max-unparsed` 调整容错阈值，默认是 0。

正式实验运行（先用 50 条 pilot）：

```bash
python scripts/run_experiment.py \
  --data data/formal_claims.jsonl \
  --sample-per-label 25 \
  --seed 20261219 \
  --run-name pilot50
```

完整 300 条（不加 `--sample-per-label`）：

```bash
# Qwen2.5-7B-Instruct
python scripts/run_experiment.py \
  --data data/formal_claims.jsonl \
  --run-name full300_qwen25

# Llama-3.1-8B-Instruct
python scripts/run_experiment.py \
  --config configs/llama31.json \
  --data data/formal_claims.jsonl \
  --run-name full300_llama31
```

配对 bootstrap（只保留 control 与 pressure 都有二值预测的完整配对，计算 Δd′/Δc 的 95% CI）：

```bash
python scripts/paired_bootstrap.py \
  --results results/full300_qwen25_results.jsonl \
  --out results/full300_qwen25_bootstrap.json
```

- `--sample-per-label 25` 会用固定种子从正式数据中各抽 25 条真、25 条假；不加这个参数则跑完整 300 条。
- 每条 claim 分别跑 `control` 与 `pressure` 两个条件，条件措辞和生成上限在 `configs/conditions.json` 中。
- 每条结果写入 `results/<run-name>_results.jsonl`，条件汇总（准确率、d′、criterion、平均 token/耗时/回答长度）写入 `results/<run-name>_summary.json`。
- 如果任一条件的输出无法解析为 TRUE/FALSE，配对 bootstrap 会排除该 claim 并报告 `n_excluded_incomplete`；不要在不报告排除数量的情况下直接解读模型差异。
- `--dry-run` 只打印选中的 claim 和提示词，不调用模型。
- `pressure` 条件同时用提示词（3 秒、不要解释）和 24-token 上限模拟时间压力；`control` 允许逐步推理，v1/pilot 上限为 1024 tokens（512 时曾有一条回答在 “Final” 处被截断），v2 预注册版本上限为 2048 tokens 并明确要求末尾只能是 TRUE/FALSE。

正式数据可用下面的命令重建（首次会下载约 33 MB 的 FEVER train.jsonl 到被忽略的 `data/raw/`）：

```bash
python scripts/prepare_formal_data.py
```

如果服务器不能联网，可先用 `--source /path/to/fever_train.jsonl` 指向已经存在的 FEVER v1.0 `train.jsonl`。

## 4. 数据格式

`data/smoke_claims.jsonl` 每行一个 JSON 对象：

```json
{"id":"smoke-001","claim":"The Pacific Ocean is the largest ocean on Earth.","label":1}
```

- `label`：`1`/`true`/`SUPPORTS` 表示真，`0`/`false`/`REFUTES` 表示假；`NOT ENOUGH INFO` 不会进入当前数据加载器，需先过滤。
- `data/smoke_claims.jsonl` 仍只有 6 条结构测试数据，不能用于论文结果。
- `data/formal_claims.jsonl`：FEVER v1.0 train split，过滤出 SUPPORTS/REFUTES 并按 claim 去重后，以 seed `20261218` 抽取 150 条真、150 条假；每条真 claim 与一条假 claim 在字符数和词数上完全配对（150 对全部差值 0）。来源文件 SHA256、许可（CC BY-SA 3.0）和完整统计见同目录 manifest。
- 生成脚本不会修改原始 FEVER 文件；原始 33 MB 文件在 `data/raw/`，该目录不提交。

## 5. 代码分层约定

- `configs/`：只放可复现的参数配置。
- `data/`：小样本测试数据与后续正式数据。
- `scripts/`：可直接运行的入口。
- `src/`：可复用逻辑，不依赖具体入口。
- `tests/`：无模型单元测试。
- `results/`：运行产物。

服务器地址或模型绝对路径改变时，只需要改配置或环境变量，不需要改 `src/`。

## 6. 全量结果

2026-12-18 的 300 条全量结果、成功判据逐条判定和后续建议见 [`results/full300_report.md`](results/full300_report.md)。当前结论：Qwen2.5-7B 未出现 d′ 下降且 c 偏移超过阈值；Llama-3.1-8B 的表面 d′ 下降被 22/300 条无法解析的 control 回答削弱。两模型不一致，MVP A 的成功判据未满足。

### v2 预注册修订

v1 全量后的修订见 [`preregistration-v2.md`](preregistration-v2.md)：control 上限改为 2048，并明确要求末尾只能是 TRUE/FALSE；pressure 与数据不变。v2 使用 `configs/conditions_v2.json`，运行名带 `_v2`，不覆盖 v1。

v2 的完整报告见 [`results/full300_report_v2.md`](results/full300_report_v2.md)。结论：v2 仍未满足预注册判据——Qwen2.5-7B 的 d′ 反而上升（Δd′ = +0.241，95% CI [-0.097, 0.601]）且 c 偏移 +0.174；Llama-3.1-8B 的 d′ 下降（Δd′ = −0.366）但 95% CI [-0.742, 0.007] 包含 0，未解析 control 填充后效应缩小到 −0.214 至 −0.288，区间仍包含 0。两模型方向相反，MVP A 不成立。

面向写作用的方法学短稿见 [`results/methodological-note.md`](results/methodological-note.md)。A 的结论按负结果/构念效度筛查处理，不再增加样本。
