# 研究方向侦察工作区

> 项目：用户压力与事实判断（小算力路线）
> 更新：2026-12-18
> 流程来源：`research-direction-scout/SKILL.md`（阶段化工作流，不编造文献，区分事实/推断/假设，每阶段等待用户反馈）

## 状态

| 阶段 | 文件 | 状态 |
|---|---|---|
| 0 研究画像 | [00-research-profile.md](00-research-profile.md) | 完成 |
| 1 知识地图 | [01-knowledge-map.md](01-knowledge-map.md) | 完成（含核实修订） |
| 2 缺口矩阵 | [02-gap-matrix.md](02-gap-matrix.md) | 完成，10 个候选（C1–C10） |
| 3 贡献展开 | [03-contribution-expansion.md](03-contribution-expansion.md) | 完成，4 个候选（A–D，原 C3/C5/C7/C8） |
| 4 红队审查 | [04-red-team-review.md](04-red-team-review.md) | 完成，保留 A、B |
| 5 最小可行研究 | [05-mvp-a-validity-anchoring.md](05-mvp-a-validity-anchoring.md)、[05-mvp-b-timing-reversal.md](05-mvp-b-timing-reversal.md) | 完成；A 的 300 条正式数据已准备，待运行；B 待启动 |
| 6 收敛输出 | 尚未生成 | 待 MVP 结果后按 `research-direction-scout/templates/research-direction-brief.md` 生成 |

## 当前保留的两个方向

- **A：LLM 受压判断的效度锚定审计**（原 C3）
  - 新意类型：方法/测量（主）
  - MVP 周期：约 1 周
  - 定位：方法学短文/workshop；核心是“LLM 在已知人类锚效应上能否复现 d′ 降、c 不变的签名”
- **B：时程反转——压力施加在编码前还是编码后**（原 C5）
  - 新意类型：理论/机制（主）
  - MVP 周期：约 2 周
  - 定位：条件保留；必须解决位置/邻近度混淆，并匹配轮数与长度

## 下一步

1. MVP A 的 300 条正式数据已由 `mvp-a/scripts/prepare_formal_data.py` 生成，见 `mvp-a/data/formal_claims.jsonl` 和 `mvp-a/data/formal_claims_manifest.json`；下一步先跑 pilot，再跑全量条件实验。
2. MVP 结果出来后再进入阶段六，生成最终研究计划简报。
3. 所有标 `[待核实]` 的条目在引用前逐条用 DOI 核实。

## 证据标签约定

- `[已核实]`：已通过 DOI / 公开接口核对元数据或摘要。
- `[共识]`、`[争议]`、`[推断]`、`[待核实]`、`[假设]`：沿用 skill 的证据类型标注。
- 未读全文、未提取效应量的地方已注明；不得把摘要结论当精确效应量使用。

## 相关数据与硬件约束

- 公开数据：A 使用 FEVER v1.0 train split（CC BY-SA 3.0；300 条真假各半、字符/词数完全配对）；LIAR 备选；Dreaddit（arXiv:1911.00133）可用于方向 B 的扩展。
- 硬件：原计划单张 RTX 4090（24GB）；当前 2×A10 服务器已跑通 MVP A 冒烟测试。
- 无真人被试；只能用 LLM 模拟用户。
