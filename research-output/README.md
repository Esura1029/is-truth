# 研究方向侦察工作区

> 项目：用户压力与事实判断（小算力路线）
> 更新：2026-12-21
> 流程来源：`research-direction-scout/SKILL.md`（阶段化工作流，不编造文献，区分事实/推断/假设，每阶段等待用户反馈）

## 状态

| 阶段 | 文件 | 状态 |
|---|---|---|
| 0 研究画像 | [00-research-profile.md](00-research-profile.md) | 完成 |
| 1 知识地图 | [01-knowledge-map.md](01-knowledge-map.md) | 完成（含核实修订） |
| 2 缺口矩阵 | [02-gap-matrix.md](02-gap-matrix.md) | 完成，10 个候选（C1–C10） |
| 3 贡献展开 | [03-contribution-expansion.md](03-contribution-expansion.md) | 完成，4 个候选（A–D，原 C3/C5/C7/C8） |
| 4 红队审查 | [04-red-team-review.md](04-red-team-review.md) | 完成，保留 A、B |
| 5 最小可行研究 | [05-mvp-a-validity-anchoring.md](05-mvp-a-validity-anchoring.md)、[05-mvp-b-timing-reversal.md](05-mvp-b-timing-reversal.md) | 完成；A 已运行 v1/v2 且未通过预注册效度锚定（见 `mvp-a/results/full300_report_v2.md` 与方法学说明）；B 的 stress 小预实验已完成，按预注册不进入完整 B；B 的记忆/误导信息特定压力预实验也已完成，未检出稳定 adoption 效应，同样不进入完整 B（见 `mvp-b-memory-pilot/results/memory-pilot-report.md`） |
| 6 收敛输出 | [research-direction-brief.md](06-convergence/research-direction-brief.md)、[paper-draft.md](06-convergence/paper-draft.md)、[paper-draft-zh.md](06-convergence/paper-draft-zh.md) | 完成；阶段六收敛为唯一主方向“提示词压力的构念效度审计”，含方法学/负结果短文草稿（英文原版与中文版） |

## 当前保留的两个方向

- **A：LLM 受压判断的效度锚定审计**（原 C3）
  - 新意类型：方法/测量（主）
  - MVP 周期：约 1 周
  - 定位：方法学短文/workshop；核心是“LLM 在已知人类锚效应上能否复现 d′ 降、c 不变的签名”
- **B：时程反转——压力施加在编码前还是编码后**（原 C5）
  - 新意类型：理论/机制（主）
  - MVP 周期：约 2 周
  - 定位：条件保留；必须解决位置/邻近度混淆，并匹配轮数与长度

**阶段六主方向（唯一）：提示词压力的构念效度审计**——把 A v2、B stress、B 记忆三次预注册负结果收敛为一篇方法学/负结果短文；不再新增样本。

## 下一步

1. 收尾 A：负结果/方法学说明见 `mvp-a/results/methodological-note.md`；A 不再加样本。
2. B 前置检查已完成，见 `mvp-b-pilot/results/stress-probe-report.md`：操纵检查通过，但两模型 Δd′ 的 95% CI 都包含 0 且方向不一致，按预注册不进入完整 B。随后按上一步建议完成记忆/误导信息特定压力验证：操纵评分通过（1→7），但两模型的 adoption 均无稳定压力效应（Qwen neutral 78.75%、stress_post 81.25%，Δ CI 含 0；Llama neutral 3.95%、stress_post 2.56%，Δ CI 含 0），按预注册不进入完整 B。见 `mvp-b-memory-pilot/results/memory-pilot-report.md`。若继续压力—判断路线，需先找中性 adoption 居中的任务或调整操作；否则转向阶段二补候选/方法学写作。
3. 阶段六已生成简报与论文草稿（含中文版）；下一步为文献/引用最终核对、补充材料整理与目标 workshop 投稿。
4. 所有标 `[待核实]` 的条目在引用前逐条用 DOI 核实；2026 三篇 arXiv 基准已于 2026-12-21 核对摘要。

## 证据标签约定

- `[已核实]`：已通过 DOI / 公开接口核对元数据或摘要。
- `[共识]`、`[争议]`、`[推断]`、`[待核实]`、`[假设]`：沿用 skill 的证据类型标注。
- 未读全文、未提取效应量的地方已注明；不得把摘要结论当精确效应量使用。

## 相关数据与硬件约束

- 公开数据：A 使用 FEVER v1.0 train split（CC BY-SA 3.0；300 条真假各半、字符/词数完全配对）；LIAR 备选；Dreaddit（arXiv:1911.00133）可用于方向 B 的扩展。
- 硬件：原计划单张 RTX 4090（24GB）；当前 2×A10 服务器已跑通 MVP A 冒烟测试。
- 无真人被试；只能用 LLM 模拟用户。
