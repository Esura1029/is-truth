# 文献与检索记录（截至 2026-12-15）

> 用途：阶段一核实、阶段二/三引用的文献汇总，便于阶段六整理“必须核实的 10 篇关键文献”。
> 标注：`[已核实]` = 已通过 DOI / 公开接口核对元数据或摘要（未通读全文）；`[用户提供]` = 由用户提供、尚未由我独立核验；具体数值引用前需查原文。
> 检索方式：OpenAlex / arXiv / Europe PMC / Crossref 公开接口（2026-12-14）。当时 `web_search` 因余额不足（HTTP 402）不可用，后续用户已处理。

## 按主题汇总

### 压力、认知负荷与真假判断

1. **The Truth About the Truth: A Meta-Analytic Review of the Truth Effect** — *Pers Soc Psychol Rev*，OpenAlex 记 2009，739 次引用。DOI: `10.1177/1088868309352251`。`[已核实元数据]`
2. **Bago, Rand & Pennycook (2020). Fake news, fast and slow: Deliberation reduces belief in false (but not true) news headlines** — *J Exp Psychol Gen*，748 次引用。DOI: `10.1037/xge0000729`。`[已核实元数据]`
3. **Sultan, Tump, Geers, Lorenz-Spreen, Herzog & Kurvers (2022). Time pressure reduces misinformation discrimination ability but does not alter response bias** — *Sci Rep* 12:22416。DOI: `10.1038/s41598-022-26209-8`。`[已核实摘要]`
4. **Shields, Sazma & Yonelinas (2016). The effects of acute stress on core executive functions: A meta-analysis and comparison with cortisol** — *Neurosci Biobehav Rev* 68:651–668，1105 次引用。DOI: `10.1016/j.neubiorev.2016.06.038`。`[已核实摘要]`
5. **Nitschke, Chu, Pruessner, Bartz & Sheldon (2019). Post-learning stress reduces the misinformation effect: effects of psychosocial stress on memory updating** — *Psychoneuroendocrinology* 102:164–171。DOI: `10.1016/j.psyneuen.2018.12.008`。研究范式为记忆更新，非判断任务。`[已核实摘要]`
6. **Shevchenko, Buchanan & Reips (2026). AI-supported real-time news evaluation reveals effects of time constraint on misinformation discernment** — *Sci Rep* 16:6362。DOI: `10.1038/s41598-026-39555-8`。存在勘误：DOI `10.1038/s41598-026-43330-0`。`[已核实摘要]`
7. **Biddlestone, Green, Douglas, Azevedo, Sutton & Cichocka (2024/2025). Reasons to believe: A systematic review and meta-analytic synthesis of the motives associated with conspiracy beliefs** — *Psychological Bulletin*。DOI: `10.1037/bul0000463`。用户提供：279 项独立研究、971 个效应量、N=137,406；正式卷期为 2025 年。`[用户提供]`
8. **Turcan & McKeown (2019). Dreaddit: A Reddit Dataset for Stress Analysis in Social Media** — arXiv:1911.00133。190K 帖、3.5K 段人工标注、5 类社区。`[已核实摘要]`

### LLM 模拟被试 / 效度

9. **Griffin, Kleinberg, Mozes, Mai, Vau, Caldwell, Marvor-Parker (2023). Susceptibility to Influence of Large Language Models** — arXiv:2303.06074。1000 人类 vs 1000 模拟被试复现 illusory truth；另复现 15 国 7286 人民生活民粹框架实验的部分效应。`[已核实摘要]`
10. **Amirova, Fteropoulli, Ahmed, Cowie & Leibo (2023). Framework-Based Qualitative Analysis of Free Responses of Large Language Models: Algorithmic Fidelity** — arXiv:2309.06364。GPT-3.5 保真度不足，主题相似但结构/语气差异大，存在 hyper-accuracy distortion。`[已核实摘要]`
11. **Lee et al. (2024). Can Large Language Models Capture Public Opinion about Global Warming? An Empirical Assessment of Algorithmic Fidelity and Bias** — *PLOS Climate*。DOI: `10.1371/journal.pclm.0000429`（arXiv:2311.00217）。`[已核实元数据/摘要]`
12. **Schelb, Borin, Garcia & Spitz (2025). R.U.Psycho? Robust Unified Psychometric Testing of Language Models** — arXiv:2503.10229。强调提示/参数敏感性与可复现性。`[已核实摘要]`

### 2026 年 LLM 受压基准（用户提供）

13. **Au & Noronha (2026). Beyond Social Pressure: Benchmarking Epistemic Attack in Large Language Models (PPT-Bench)** — arXiv:2604.07749。DOI: `10.48550/arXiv.2604.07749`。`[用户提供]`
14. **Abtahi et al. (2026). MEDLEY-BENCH: Benchmarking Behavioural Metacognition and Belief Revision Under Social Pressure in Large Language Models** — arXiv:2604.16009。DOI: `10.48550/arXiv.2604.16009`。`[用户提供]`
15. **Guo & Cui (2026). BeliefScope: Diagnosing Evidence-Driven Revision and Pressure-Induced Shifts in Large Language Models** — arXiv:2610.11305。DOI: `10.48550/arXiv.2610.11305`。`[用户提供]`
16. **Peng et al. (2026). SycoEval-EM: Sycophancy Evaluation of Large Language Models in Simulated Clinical Encounters for Emergency Care** — arXiv:2601.16529。DOI: `10.48550/arXiv.2601.16529`。`[用户提供]`

### 占位与相关协议

17. **OSF study registration: The Credibility of Artificial Intelligence and Human-Generated Texts Under Cognitive Load: An Experimental Investigation on Truth Discernment** — OSF 平台元数据 `article_doi` 为 null；OpenAlex 记录 DOI `10.17605/osf.io/u8bfe`（待核对）。`[已核实-占位，待核对]`
18. **OSF protocol: Neural and Cognitive Processing of Misinformation Corrections Under Stress: A Scoping Review Protocol** — DOI `10.17605/osf.io/kh27d`。状态待核实。`[待核实]`

## 仍需人工核实

- LIAR、FEVER 的当前版本、许可、字段与标签分布；
- FakeNewsNet、TruthfulQA 及谄媚 / 从众评测集的具体版本与许可；
- Sultan 等（2022）与 Nitschke 等（2019）的效应量数值（用于成功阈值校准）；
- Biddlestone 等（2024/2025）的效应量与发表状态（用户提供，建议以 DOI 再核对）；
- OSF 注册（AI 文本可信度 × 认知负荷）是否已有结果；`[待核实]`
- 2026 年各 LLM 基准中“事实判断”嵌入的具体范围（用户已确认覆盖以嵌入形式存在，非独立范式）。

## 检索式草稿（阶段六复用）

- `("acute stress" OR stress OR "time pressure" OR "cognitive load") AND ("fake news" OR misinformation OR veracity) AND (discernment OR "truth judgment" OR "response bias")`
- `("illusory truth" OR "truth effect") AND (LLM OR "language model") AND ("simulated participant" OR "silicon sample")`
- `("misinformation effect" OR "memory updating") AND stress AND (encoding OR retention OR timing)`
- `("simulated participants" OR "algorithmic fidelity") AND ("language models") AND (validity OR replication OR "effect size")`
- `(stress OR "cognitive load") AND ("fact-checking" OR correction) AND (format OR source)`
- 中文：`(压力 OR 应激 OR 时间压力) AND (假新闻 OR 错误信息 OR 事实核查) AND (辨别 OR 判断)`
