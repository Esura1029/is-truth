# 研究计划简报：提示词压力的构念效度审计

> 方向数量：仅一个主方向；没有备选方向。  
> 生成日期：2026-12-21  
> 状态：阶段 6 收敛草案，面向 2–4 页方法学/负结果短文  
> 依据：A 时间压力 v1/v2、B 压力判断 pilot、B 记忆/错误信息 adoption pilot 的三次预注册验证

## 1. 研究问题

**提示词压力操纵能否通过构念效度门控并复现人类式压力效应签名？**（30 字）

## 2. 核心假设

1. **H1（中心经验主张）**：本研究检验的三个提示词压力探针中，评分或输出长度的操纵检查可以通过，但人类锚定的结果签名（效应方向与 95% CI 排除零）不会稳定出现。
2. **H2（跨模型/跨任务检验）**：若提示词压力对应可迁移的压力构念，两个模型和不同任务应在人类锚定方向上出现一致效应；若不满足，则只能把结果解释为操作特异性，不能据此宣称压力构念整体有效或无效。
3. **H3（下一步，尚未检验，不作为本文结论）**：在基线居中、长度/位置/轮数匹配、操纵与结果通道分离的任务中，若仍无效应，才可以把失败更直接地归因于“提示词压力”本身，而不是任务天花板/地板或输出预算。

## 3. 缺口与证据

- **缺口类型**：方法/测量缺口 + 负结果/矛盾证据缺口（主）；任务特异性缺口（辅）。
- **缺口描述**：2026 年的 LLM 受压基准（PPT-Bench、MEDLEY-BENCH、BeliefScope）已经开始测量信念修正、受压改变等行为，但较少前置检验“压力提示”本身是否有效操纵了压力构念。现有工作常把“压力提示下答案改变”直接解释为压力效应，而“模型能识别压力情景”或“输出变短”并不等于模型经历了压力。
- **证据强度**：中。三个探针、两个开源 4-bit 模型、两种任务、预注册分析；但样本量小（A 300 claims，B 100 claims，记忆 40 reports），没有人类对照组，且记忆任务没有真实的时间延迟/巩固阶段。因此，强的是“本操作/本任务下效应签名未成立”，弱的是“跨模型、跨操作的外推”。
- **核心争议**：提示词压力是心理构念，还是输出预算、来源偏好和指令跟随的扰动；LLM 是否适合作为压力研究的模拟被试。

## 4. 贡献（含“增量不是什么”）

- **新意类型**：方法/测量（主），负结果/可复现性（辅）。
- **理论贡献**：把“操纵检查通过”与“构念效度成立”分开；提出在把提示词压力当作模拟状态之前，至少需要操纵、结果敏感性、区分效度三道门控。
- **方法/实践贡献**：合并三个预注册负结果（2 models × 2 tasks；三种压力操作），报告逐项配对自助法 CI、缺失/未解析输出、原始种子与配置；给出一张最小检查表。
- **增量不是什么**：
  - 不是新的 LLM 压力评测基准；
  - 不是正面的压力效应，也不是“LLM 能像人类一样感受压力”的证明；
  - 不是对 B 假设的最终证伪，也不能证明 LLM 永远不能模拟压力；
  - 不是人类记忆巩固/错误信息实验的替代；
  - 不是把 A 的 v1 结果包装成独立重复。

## 5. 研究设计

- **数据来源与样本**：不采集新数据。复用已完成的三次验证：
  - A v2：300 条 FEVER v1.0 训练集派生 claims（150 SUPPORTED / 150 REFUTED），control vs time pressure；
  - B 压力判断 pilot：100 条 claims（50/50），neutral vs social-evaluative stress；
  - B 记忆/错误信息 pilot：40 份虚构报告 × 2 个问题 × 3 个条件（neutral / stress_pre / stress_post）；
  - 模型：Qwen2.5-7B-Instruct Q4_K_M 与 Llama-3.1-8B-Instruct Q4_K_M；温度 0，单次生成。
- **测量**：A/B 判断任务用信号检测指标 d′（辨别力）、c（反应偏向）、accuracy 与完成 token 数；B 记忆任务用错误信息 adoption、correct、unsure；均辅以 1–7 压力评分（A v2 用 token 长度作操纵检查）。
- **分析**：按 claim/item 聚类的配对 bootstrap（10,000 次，95% percentile CI，种子 20261219 或 20261221）；报告未解析/缺失；不做未预注册的多重比较。
- **识别与控制**：压力/中性 vignette 在长度、位置、轮数上匹配；每项任务两个模型；另用独立评分探针检查压力感知。但输出预算混杂（时间压力同时限制解释长度）和来源/近因偏好（B 记忆任务中模型在原始报告与后置误导注之间选择）没有被“控制掉”，而是在解释中明确保留。
- **可复现性**：预注册文件、条件配置、原始 JSONL、分析脚本、模型与种子均已落盘；补充材料可去标识化公开。

## 6. 预期结果

- **支持 H1/H2**：三个探针都出现“操纵检查通过、结果签名失败”；A 的 token 操纵强，B 评分升至 6/7，但 d′/adoption 的 CI 均包含零或方向不一致。论文作为方法学/负结果短文成立。
- **可能推翻**：后续在独立、基线居中、长度/位置/轮数匹配且操纵通道分离的任务中，稳定复现人类锚定方向的效应。此时本文结论应缩回“本次操作/任务/模型下未获支持”，而不是宣称提示词压力普遍无效。
- **无法解释**：操纵检查本身失败；结局完全天花板/地板；大量未解析输出；或同一任务在模型间出现相互抵消的方向。这些应作为无结论报告，而不是强行解释为压力效应。

## 7. 风险表

| 风险 | 说明 | 缓解 |
|---|---|---|
| 被抢发 | 2026 年已有多个“受压 LLM 行为”基准；投稿窗口可能缩短 | 定位为“构念效度审计/负结果”，不是另一个 benchmark；尽早投 workshop/arXiv；先引用并区分 PPT-Bench、MEDLEY-BENCH、BeliefScope |
| 数据获取失败 | 无人类被试预算，不能再采新数据 | 已锁定公共 FEVER 与合成记忆材料；公开配置/原始输出；不把新数据作为结论前提 |
| 识别/构念失效 | 时间压力同时限制输出预算；记忆任务受来源/近因偏好支配 | 在正文明确承认两个混杂；不把“通过检查”当作构念证据；提出三道门控；把“操作—构念”区分作为贡献 |
| 审稿人质疑“只是负结果/样本小” | 2 个模型、100/40 条材料、固定温度 | 预注册 + 两模型 + 三次探针 + 完整 CI/缺失报告；目标短 paper/workshop；明确“不是最终证伪”，补充 v1/v2 与敏感性 |
| 任务不敏感 | Qwen adoption 基线 78.75%、Llama 3.95%，接近天花板/地板 | 在 limitation 中主动报告；把“基线居中、操纵独立、重复抽样”列为 H3/后续设计；不声称“确认无效应” |
| 引用/历史记录风险 | 2026 年基准文献曾由用户提供；v1/v2 有协议更新 | 2026-12-21 已核对三篇 arXiv 摘要；文内标注 v1 为 protocol development，v2 为预注册主分析；所有“待核实”项在投稿前逐条复核 |

## 8. 时间表

**目标：2–3 周完成可投稿版本。**

| 阶段 | 时间 | 主要工作 | 交付物 |
|---|---|---|---|
| 论文收敛 | 第 1–2 周 | 完成方法学短文；逐条复核文献；内部红队“哪些结论过度”；补齐预注册/补充材料索引 | 论文草稿 v1 + 引用核对表 |
| 投稿 | 第 2–3 周 | 定稿、匿名化补充材料、投目标 workshop 或 arXiv | 投稿/预印本 |
| 回应与修订 | 第 3–6 周 | 处理审稿意见、收紧外推、补做仅需重分析的稳健性检查 | 修订稿/camera-ready |

## 9. 目标期刊/会议

- **主目标**：ACL/EMNLP/NAACL 体系下方法学、评测、可信 NLP 或负结果方向的 workshop 短文（2–4 页）。匹配点：短周期、允许负结果/方法学论证、无需人类 IRB；风险：审稿人可能要求更多模型或外部重复。
- **备选**：arXiv 预印本，便于尽快确立优先权并收到反馈；风险：未经同行评审。
- **不作为主目标**：心理学主会长文、需要人类被试的期刊、或大规模基准论文。理由：当前只有公开 LLM 数据、2–3 周窗口与单卡资源，不应承诺超出证据范围的外推。

## 10. 必须核实的文献与检索式

### 关键文献（12 篇；均已核对 DOI/arXiv 元数据或摘要，未通读全文）

1. **Sultan, Tump, Geers, Lorenz-Spreen, Herzog & Kurvers (2022)**. Time pressure reduces misinformation discrimination ability but does not alter response bias. *Sci Rep* 12:22416. DOI: 10.1038/s41598-022-26209-8。
2. **Shields, Sazma & Yonelinas (2016)**. The effects of acute stress on core executive functions: A meta-analysis and comparison with cortisol. *Neurosci Biobehav Rev* 68:651–668. DOI: 10.1016/j.neubiorev.2016.06.038。
3. **Nitschke, Chu, Pruessner, Bartz & Sheldon (2019)**. Post-learning stress reduces the misinformation effect: effects of psychosocial stress on memory updating. *Psychoneuroendocrinology* 102:164–171. DOI: 10.1016/j.psyneuen.2018.12.008。
4. **Bago, Rand & Pennycook (2020)**. Fake news, fast and slow: Deliberation reduces belief in false (but not true) news headlines. *J Exp Psychol Gen*. DOI: 10.1037/xge0000729。
5. **Griffin, Kleinberg, Mozes, Mai, Vau, Caldwell & Marvor-Parker (2023)**. Susceptibility to Influence of Large Language Models. arXiv:2303.06074。
6. **Amirova, Fteropoulli, Ahmed, Cowie & Leibo (2023)**. Framework-Based Qualitative Analysis of Free Responses of Large Language Models: Algorithmic Fidelity. arXiv:2309.06364。
7. **Lee, Peng, Goldberg, Rosenthal, Kotcher, Maibach & Leiserowitz (2024)**. Can large language models estimate public opinion about global warming? An empirical assessment of algorithmic fidelity and bias. *PLOS Climate* 3(8):e0000429. DOI: 10.1371/journal.pclm.0000429。
8. **Schelb, Borin, Garcia & Spitz (2025)**. R.U.Psycho? Robust Unified Psychometric Testing of Language Models. arXiv:2503.10229。
9. **Shevchenko, Buchanan & Reips (2026)**. AI-supported real-time news evaluation reveals effects of time constraint on misinformation discernment. *Sci Rep* 16:6362. DOI: 10.1038/s41598-026-39555-8；勘误 DOI: 10.1038/s41598-026-43330-0。
10. **Au & Noronha (2026)**. Beyond Social Pressure: Benchmarking Epistemic Attack in Large Language Models. arXiv:2604.07749。DOI: 10.48550/arXiv.2604.07749。于 2026-12-21 核对 arXiv 摘要。
11. **Abtahi, Karbalaie, Illueca-Fernandez & Seoane (2026)**. MEDLEY-BENCH: Benchmarking Behavioural Metacognition and Belief Revision Under Social Pressure in Large Language Models. arXiv:2604.16009。DOI: 10.48550/arXiv.2604.16009。于 2026-12-21 核对 arXiv 摘要。
12. **Guo & Cui (2026)**. BeliefScope: Diagnosing Evidence-Driven Revision and Pressure-Induced Shifts in Large Language Models. arXiv:2610.11305。DOI: 10.48550/arXiv.2610.11305。于 2026-12-21 核对 arXiv 摘要。

> 另引用 **Thorne, Vlachos, Christodoulopoulos & Mittal (2018)**. FEVER: a Large-scale Dataset for Fact Extraction and VERification. *NAACL-HLT 2018*, pp. 809–819. DOI: 10.18653/v1/N18-1074（已核对 Crossref 元数据）。

### 可复现检索式

在 OpenAlex / arXiv / Crossref / Google Scholar 中检索；下列写法已含布尔与字段限定。

1. `("acute stress" OR stress OR "time pressure" OR "cognitive load") AND ("fake news" OR misinformation OR veracity) AND (discernment OR "truth judgment" OR "response bias")`
2. `("illusory truth" OR "truth effect") AND (LLM OR "language model") AND ("simulated participant" OR "silicon sample")`
3. `("misinformation effect" OR "memory updating") AND stress AND (encoding OR retention OR timing)`
4. `("simulated participants" OR "algorithmic fidelity") AND ("language models") AND (validity OR replication OR "effect size")`
5. `(stress OR "cognitive load") AND ("fact-checking" OR correction) AND (format OR source)`
6. `(压力 OR 应激 OR 时间压力) AND (假新闻 OR 错误信息 OR 事实核查) AND (辨别 OR 判断)`
