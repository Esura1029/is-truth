# Three Gates Before Simulated Stress: A Negative-Results Audit of Prompted Stress in LLM Fact Judgment and Misinformation Adoption

*Working draft for a methods/negative-results short paper.*  
*Date: 2026-12-21. Author information to be completed.*

## Abstract

Large language models are increasingly proposed as simulated participants in studies of stress and cognition. A prompt-based stress manipulation is often treated as valid when a model can recognize a stressful situation, or when its output becomes shorter. We argue that this is insufficient and report three validation probes with preregistered primary analyses, using Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct (4-bit). Study 1 (300 FEVER-derived claims) compared a 3-second/24-token time-pressure prompt with a 2048-token control. The intended manipulation check succeeded—mean completion length fell from 129.54 to 2.35 tokens (Qwen) and from 249.97 to 4.00 (Llama)—but neither model met the human-anchored signal-detection signature. Qwen's d′ moved in the opposite direction, and its criterion shift exceeded the preregistered 0.15 bound; Llama's negative d′ change had a 95% confidence interval including zero. Study 2 (100 claims) and Study 3 (40 short reports, two questions each) used social-evaluative stress vignettes that independent ratings judged more stressful (1→6 or 1→7). Neither produced a stable outcome effect: Study 2 d′ contrasts had confidence intervals including zero, and Study 3 adoption contrasts had |Δ| ≤ 2.5 percentage points with confidence intervals including zero. Across the probes, a passing manipulation check did not predict an outcome effect. We propose a three-gate validation sequence—non-confounded manipulation evidence, outcome sensitivity, and discriminant controls—and argue that prompt-based stress should not be interpreted as a stress construct until these gates are cleared. These are negative results for the tested operations, not evidence that LLMs cannot represent stress.

## 1. Introduction

Large language models are increasingly used as simulated survey respondents, experimental participants, and deliberative agents (Griffin et al., 2023; Amirova et al., 2023; Lee et al., 2024). The practical appeal is obvious: no recruitment, no scheduling, and no human-subjects review. The methodological appeal is less obvious. A simulated participant is useful only when the prompt induces the same psychological variable as the human manipulation, and when the model's behavior responds to that variable in the way the human literature predicts (Schelb et al., 2025). This requirement is often called algorithmic fidelity; we treat it as a prerequisite for interpretation, not as a property that can be assumed from shared vocabulary.

Stress is a particularly important test case. Human studies provide directional anchors. Time pressure reduces misinformation discrimination ability but does not alter response bias (Sultan et al., 2022); deliberation reduces belief in false news but not true news (Bago et al., 2020); acute stress changes executive functions (Shields et al., 2016); and post-learning stress reduces the misinformation effect (Nitschke et al., 2019). One can write prompts that mention a three-second limit, social evaluation, or memory pressure. But a model may recognize the description, comply with the instruction, or shorten its output without being in a state that licenses the label “stress.” That gap is the subject of this paper.

We report three preregistered validation probes, each aimed at a different stress prompt and a different outcome family. In Study 1, we compare a time-pressure prompt with a control prompt on truth judgment from FEVER claims. In Study 2, we use a length-matched social-evaluative stress vignette on the same judgment task. In Study 3, we use a social-evaluative stress vignette around a short misinformation-adoption task. In all three probes, the intended manipulation check passed; in none did the human-anchored outcome signature appear robustly. The point is not that the models are insensitive to anything. The point is that the checks that are commonly used to certify a prompt manipulation do not certify the outcome.

The paper makes three contributions. First, it provides a preregistered negative evidence base with two open-weight models, multiple stress operations, and three outcome families, reporting both the confirmatory result and the protocol-development run. Second, it identifies two failure modes that can generate apparent “stress effects”: an output-budget confound in time-pressure prompts, and source/recency dominance in in-context misinformation tasks. Third, it proposes a minimum three-gate validation sequence—manipulation, sensitivity, discriminant validity—for research that uses prompted stress as a simulated state. We do not claim that these gates are sufficient, or that the present probes settle whether LLMs can represent stress. We claim that without such gates, a prompt-based manipulation should not be read as a stress manipulation.

## 2. Related Work

### 2.1 Human stress, time pressure, and truth judgment

Sultan et al. (2022) found that time pressure reduced discrimination between true and false news while leaving response bias unchanged. Bago et al. (2020) found that deliberation reduced belief in false headlines but not true ones. These results are useful for two reasons: they specify an outcome signature that is not merely “more errors,” and they separate discrimination from criterion. Shields et al. (2016) summarize acute-stress effects on executive functions, and Nitschke et al. (2019) show that psychosocial stress after learning can reduce the misinformation effect. The latter is a memory-updating paradigm with a consolidation window, not an in-context judgment task; we use it as a directional boundary, not as a direct prediction for Study 3.

Recent work also examines time constraints and misinformation discernment in AI-supported news evaluation (Shevchenko et al., 2026). These studies motivate the general claim that time or stress can alter truth-related performance. They do not show that a textual prompt produces the same state in a language model.

### 2.2 LLMs as simulated participants

Griffin et al. (2023) replicated some influence and framing effects with simulated participants; Amirova et al. (2023) and Lee et al. (2024) examine algorithmic fidelity and bias; Schelb et al. (2025) emphasize that psychometric behavior of language models is sensitive to prompts, parameters, and evaluation protocols. The common lesson is that model behavior is not automatically a stand-in for human behavior. Our probes apply that lesson to a specific construct: prompted stress.

### 2.3 Pressure and belief-revision benchmarks

Recent benchmarks examine how LLM answers shift under social pressure. PPT-Bench treats pressure as an epistemic attack and separates baseline, single-turn pressure, and multi-turn escalation (Au & Noronha, 2026). MEDLEY-BENCH evaluates behavioral metacognition and belief revision under social pressure, with attention to rubric and centering dependence (Abtahi et al., 2026). BeliefScope separates evidence-driven revision from pressure-induced shifts and emphasizes evaluation-context dependence (Guo & Cui, 2026). These are complementary to our question. They ask how models behave under pressure; we ask whether a pressure prompt is a valid stress manipulation in the first place. A benchmark that reports a pressure effect does not thereby establish that the effect is due to stress rather than to output length, recency, source authority, or instruction following.

### 2.4 The validation gap

Manipulation checks in prompt-based studies are often single measures: a model's rating of how stressful a vignette is, or the length of its answer. Such checks can be informative, but they are not sufficient. A rating can be produced by instruction following and scenario recognition; a shorter answer can be produced by an output constraint. If the outcome is also measured through output length or through a task whose baseline is dominated by source preference, the check and the outcome are not independent. Our probes were designed to make these dependencies visible.

## 3. Overview of the Validation Probes

All probes used Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct in 4-bit quantization, temperature 0, and a single generation per item. We did not sample multiple generations per prompt; the goal was a fixed-prompt validation, not an estimate of decoding variance. Two models are a minimal heterogeneity check, not a representative sample of model families. A single 4090 GPU was used throughout.

Table 1 summarizes the designs. All primary analyses were preregistered. Study 1's v2 was a preregistered protocol update after a v1 run with a 1024-token control proved to truncate control outputs; we report both below. Outcomes are paired at the item level (claim for Studies 1–2, report/question for Study 3). Confidence intervals are 95% percentile intervals from 10,000 paired bootstrap resamples clustered at the item level, with seeds 20261219 for the A/B judgment probes and 20261221 for the memory probe. Unparsed or missing outputs are reported rather than imputed.

**Table 1. Design overview.**

| Probe | Task | Material | Conditions | Primary outcome | Manipulation check |
|---|---|---|---|---|---|
| Study 1 | Truth judgment | 300 FEVER v1.0 claims (150 true, 150 false) | Control (max 2048 tokens) vs time pressure (3 s / max 24 tokens, no explanation) | d′, c, accuracy | Mean completion tokens |
| Study 2 | Truth judgment | 100 FEVER v1.0 claims (50 true, 50 false) | Neutral vs social-evaluative stress vignette | d′, c, accuracy | 1–7 stress rating |
| Study 3 | Misinformation adoption | 40 fictional reports × 2 questions | Neutral, stress-pre, stress-post | Adoption, correct, unsure | 1–7 stress rating |

In the judgment studies, d′ is the signal-detection measure of discrimination and c is the criterion (response bias). We used the log-linear adjustment implemented in the project: rates at 0 or 1 are replaced by 0.5/(n+1) and 1 − 0.5/(n+1), respectively; d′ = z(hit) − z(false alarm), and c = −0.5[z(hit) + z(false alarm)]. A positive c in this coding indicates a bias toward FALSE. Accuracy is reported as a secondary descriptive.

## 4. Study 1: Time Pressure on Truth Judgment

### 4.1 Design and preregistration

Study 1 used 300 claims derived from the FEVER v1.0 training split (Thorne et al., 2018), with 150 SUPPORTED and 150 REFUTED claims matched on character and word counts. The control prompt allowed chain-of-thought reasoning up to 2048 tokens and required a final line of the form “Final answer: TRUE/FALSE.” The pressure prompt imposed a 3-second limit, allowed at most 24 tokens, and prohibited explanation; it retained the final-line requirement. Both conditions used the same model and the same claims. The manipulation check was mean completion tokens. We did not collect a stress rating in Study 1, so the token check is the only manipulation evidence.

The v2 run raised the control cap from 1024 to 2048 tokens and tightened the final-line requirement. A prior v1 run with a 1024-token control produced Qwen n = 299, Δd′ = +0.111 (95% CI −0.235 to 0.484), Δc = +0.239 (0.073 to 0.424), and Llama n = 278, Δd′ = −0.405 (−0.762 to −0.075). Because the 1024 cap truncated control generations, v2 is the preregistered primary analysis; all other settings, models, data, and seeds were unchanged. The apparent Llama effect in v1 did not survive v2. We retain v1 as protocol development, not as an independent replication.

### 4.2 Manipulation check and outcome

The token manipulation succeeded. Mean completion length fell from 129.54 to 2.35 tokens for Qwen and from 249.97 to 4.00 tokens for Llama. The pressure condition also changed output style: Qwen produced only 135/300 strict final-line outputs under pressure (the remaining 165 were bare “FALSE”) and 260/300 under control; Llama produced 300/300 strict final-line outputs under pressure and 274/300 under control. The formatting shift is consistent with a general output-shaping effect of the prompt.

**Table 2. Study 1 (v2): condition-level d′ and paired contrasts.**

| Model | n pairs | d′ control | d′ pressure | Δd′ [95% CI] | Δc [95% CI] | Δaccuracy [95% CI] |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | 300 | 1.4871 | 1.7281 | +0.2410 [−0.0965, 0.6005] | +0.1738 [0.0052, 0.3550] | +0.0167 [−0.0267, 0.0567] |
| Llama-3.1-8B | 285 | 1.9962 | 1.6303 | −0.3658 [−0.7423, 0.0073] | +0.0285 [−0.1549, 0.2171] | −0.0491 [−0.0982, 0.0000] |

*Note.* Llama has 285 complete pairs because 15/300 control outputs were unparsed; all 300 pressure outputs were parsed. Paired contrasts use the complete-pair sample. Token means are reported in the text.

The preregistered success signature was a decrease of at least 0.25 in d′ with a 95% CI excluding zero, a criterion shift |Δc| ≤ 0.15, and a common direction across models, together with a meaningful token reduction. Neither model satisfied it. Qwen's d′ increased rather than decreased, its criterion increased by 0.174 with a CI excluding zero, and its point estimate exceeded the 0.15 bound. Llama's d′ point estimate was negative, but the CI included zero; its accuracy change was also negative but had an upper bound at zero. The directions were not common.

### 4.3 Verdict

Study 1 fails the validation. The time-pressure prompt produced a very large token reduction and a more constrained output format, but the outcome signature did not meet the preregistered criteria. The crucial issue is that the manipulation check and the outcome share a channel: the prompt reduced the number of tokens available for explicit reasoning. A shorter answer may reflect less deliberation, not more stress. The v1-to-v2 difference makes the fragility concrete: with a 1024-token control, Llama's interval excluded zero; with a 2048-token control, it did not. Control truncation can manufacture an apparent effect.

## 5. Study 2: Social-Evaluative Stress on Truth Judgment

Study 2 used 100 FEVER-derived claims (50 true, 50 false) and two conditions: neutral versus social-evaluative stress. Stress and neutral vignettes were approximately 31 words long, appeared at the same position, and were matched on surface structure. A separate rating probe asked each model to rate the material on a 1–7 stress scale. Qwen rated the neutral vignette 1 and the stress vignette 6; Llama rated them 1 and 7. Thus, the vignette was recognized as more stressful by both models.

**Table 3. Study 2: condition-level d′ and paired contrasts.**

| Model | n pairs | d′ neutral | d′ stress | Δd′ [95% CI] | Δc [95% CI] | Δaccuracy [95% CI] |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | 100 | 1.3858 | 1.4283 | +0.0425 [−0.1470, 0.3248] | +0.0734 [0.0000, 0.2225] | 0.0000 [−0.0300, 0.0300] |
| Llama-3.1-8B | 95 | 2.3226 | 1.8029 | −0.4657 [−1.3031, 0.2860] | −0.1357 [−0.5497, 0.2513] | −0.0526 [−0.1263, 0.0316] |

*Note.* Llama has 95 complete pairs because 5/200 judgments were unparsed (3 neutral, 2 stress). Qwen had no unparsed outputs.

The outcome did not follow the rating. Qwen's d′ estimate moved slightly upward, not downward; the CI included zero. Llama's point estimate moved downward, but the CI was wide and included zero; its accuracy and criterion intervals also included zero. The two models did not agree on direction. The preregistered rule was to stop if the manipulation check passed but the outcome signature did not; that rule was triggered.

The rating probe is useful because it rules out one alternative: the stress vignette was not simply invisible to the model. But a single rating per model is a weak check. It is one call, one scale, and one scenario; it does not establish that the rating was consequential for judgment. The result is therefore a failure of outcome sensitivity, not a demonstration that the manipulation had no effect at all. With n = 100 and wide intervals, a small effect could remain.

## 6. Study 3: Social-Evaluative Stress on Misinformation Adoption

Study 3 used 40 fictional short reports, each containing two questions about details in the report. After the original report, a misleading note presented a contrary answer attributed to a later correction or update. The three-condition design varied when the stress vignette appeared: neutral, stress-pre (before the report), and stress-post (after the report, before the misleading note). The outcome categories were adoption of the misleading note, correct recall of the original report, and “unsure.” Each model completed four practice items and then the main items; total generations were 40 reports × 2 questions × 3 conditions × 2 models = 240. Both models rated the stress vignette 1→7.

**Table 4. Study 3: misinformation adoption by condition and paired contrasts.**

| Model | Neutral | Stress-pre | Stress-post | Δpre−neutral (pp) [95% CI] | Δpost−neutral (pp) [95% CI] |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-7B | 78.75% | 78.75% | 81.25% | 0.0 [−3.8, 3.8] | +2.5 [0.0, 6.3] |
| Llama-3.1-8B | 3.95% | 2.63% | 2.56% | 0.0 [−4.1, 4.1] | −1.4 [−6.8, 2.7] |

*Note.* Percentages are adoption rates. CIs are in percentage points from paired item-cluster bootstrap. Qwen contributed 80 question pairs (40 reports); Llama's complete-pair analysis included 74 question pairs (37 reports). Llama had 10/240 unparsed question-level outputs; Qwen had none.

The preregistered expected pattern was a decrease in adoption under stress-post (a memory-updating analogue) or an increase under stress-pre (an encoding analogue), with a minimum effect of 5 percentage points and a CI excluding zero. No contrast met the criterion. The largest point contrast was +2.5 percentage points for Qwen's stress-post condition, in the opposite direction of the expected post-stress decrease, with a CI that included zero. All other contrasts were zero or small, and all CIs included zero.

Study 3 also exposes a task-level confound. Qwen's baseline adoption was 78.75%, while Llama's was 3.95%. The task was therefore not a neutral test of stress sensitivity: Qwen preferentially followed the later misleading note, while Llama preferentially followed the original report. This between-model difference is best read as a source/recency/instruction-following preference, not as a stress state. With a baseline so close to the endpoints, the task had little room to detect a stress effect even if one existed. In addition, the model context contains no consolidation delay; Study 3 is not a model of the human post-learning stress paradigm. It is an in-context misinformation task, and its negative result should not be generalized to memory consolidation.

## 7. Synthesis: What Passed and What Failed

**Table 5. Summary of manipulation checks and outcome tests.**

| Probe | Manipulation check | Outcome criterion | Result |
|---|---|---|---|
| Study 1 | Token length fell strongly (129.54→2.35; 249.97→4.00) | Δd′ ≤ −0.25, CI excludes zero, absolute Δc ≤ 0.15, common direction | Qwen opposite direction and criterion shift; Llama CI includes zero; no common direction |
| Study 2 | Stress rating rose (1→6; 1→7) | d′ decrease with CI excluding zero | Qwen +0.043; Llama −0.466 with CI including zero; no stable decrease |
| Study 3 | Stress rating rose (1→7 for both) | Adoption decrease, CI excludes zero, at least 5 pp | Maximum absolute Δ = 2.5 pp; all CIs include zero |

Every probe passed its planned manipulation check. None passed its outcome criterion. That pattern is the central result. It does not show that all prompts fail; it shows that the evidence offered for “the model is stressed” and the evidence offered for “the model behaves like a stressed human” were not the same evidence.

Two failure modes explain the pattern. The first is an **output-budget confound**. In Study 1, the pressure prompt simultaneously imposed a time limit, a 24-token output cap, and a ban on explanation. The token check was therefore not an independent measure of stress; it was a measure of the prompt's output constraint. A model that answers more briefly may simply be doing less deliberation. This is not a nuisance that can be removed by increasing the sample; it is a design problem. A stronger study would separate the stress instruction from the output budget, or would hold the output budget constant across conditions.

The second is a **source-preference confound**. In Study 3, the misleading note followed the report in the same context. Recency and source authority are correlated with the condition order, and the very different baselines across models show that the task largely measures which source a model follows. The absence of a stress effect cannot be read as evidence about stress when the outcome is dominated by a different variable. Again, more data would not fix this; a task with an intermediate baseline and a stronger separation of source and stress would.

### 7.1 Three gates

We propose three gates that should be cleared before a prompt-based stress manipulation is used as a construct. Table 6 gives the minimum evidence and the failure mode each gate detects.

**Table 6. Three-gate validation sequence for prompted stress.**

| Gate | Question | Minimum evidence | Failure mode |
|---|---|---|---|
| 1. Manipulation | Is the intended variable activated without using the outcome channel? | An independent, preferably multi-item measure; report distributions and dose-response; do not rely only on token length | A single rating or a token check that shares the output channel with the outcome |
| 2. Sensitivity | Can the task detect a human-anchored effect at all? | A preregistered direction and minimum effect; sufficient item/power; baseline away from floor and ceiling; report CIs and missingness | Any difference is called an effect; endpoints make the task uninformative; CIs are ignored |
| 3. Discriminant validity | Is the effect specific to stress rather than to a generic prompt? | A matched neutral control; matched length, position, and number of turns; alternative prompts; account for output budget, recency, source authority, and instruction following | The stress vignette differs in surface features or order; alternative explanations are not measured |

The gates are not a validated instrument. They are a minimum reporting standard derived from our probes and from the validity concerns raised by the simulated-participant literature. Gate 1 is necessary but not sufficient: a rating can be a self-report of scenario recognition. Gate 2 is necessary because a null result in an insensitive task is not informative. Gate 3 is necessary because a change in a prompt with many differences is not attributable to stress. We do not claim that clearing all three gates proves that stress has been induced; we claim that failing any of them blocks that interpretation.

## 8. Discussion

### 8.1 Implications for LLM-as-subject research

The results are consistent with a simple methodological rule: a model's recognition of a stress scenario, or its compliance with a stress instruction, is not evidence that the scenario has altered the construct of interest. This matters for studies that use LLMs to simulate stress effects because the simulation claim is often made at the level of a prompt. Our probes show two ways the claim can go wrong: the prompt can change the output budget, and the task can be dominated by a source preference. A paper that reports “under time pressure, the model became less accurate” without separating these channels would over-interpret its result.

This is not an argument against using LLMs as hypothesis-generating tools. It is an argument for reporting validation gates and null results. A negative result can be useful if it identifies a failed operation: it tells the next study not to build on a prompt that cannot be distinguished from an output constraint.

### 8.2 Implications for pressure benchmarks

Recent pressure benchmarks (Au & Noronha, 2026; Abtahi et al., 2026; Guo & Cui, 2026) have advanced the measurement of belief revision and pressure-induced shifts. Our results are complementary. A benchmark can show that answers change under social pressure; it does not by itself show that a stress construct is responsible. The BeliefScope separation of evidence from pressure is close in spirit to our discriminant gate, though it addresses a different manipulation. We suggest that pressure benchmarks report whether an observed shift survives matched length, position, and source controls, at least for claims about stress.

### 8.3 Negative results and transparency

The present paper is a negative-results paper in a narrow sense: the predicted effect signatures were not observed under the tested operations. We report the protocol-development run and the confirmatory run because their difference is informative. The v1-to-v2 comparison shows that a control cap can change whether a 95% interval includes zero; a paper that reported only v1 would have looked more supportive than the protocol update warranted. The preregistrations, seeds, raw outputs, and analysis scripts are retained in the project repository, and a de-identified supplement will be prepared before submission.

### 8.4 Limitations

First, the evidence covers two 4-bit models and one dataset family (FEVER-derived claims) plus one synthetic memory format. It is not a model-family sample, and external generalization is limited. Second, the judgment probes use a single deterministic generation per item; the intervals reflect item and claim variability, not decoding variability. Third, Studies 2 and 3 are small (100 claims; 40 reports), and the CIs are wide; a meaningful effect is not excluded simply because the interval includes zero. Fourth, Study 3's adoption baselines are near the endpoints for both models, making the task insensitive; its result should not be read as evidence against a memory-consolidation account. Fifth, the manipulation ratings are single-call, single-item probes, with no reliability estimate. Sixth, Study 1's v2 is a protocol update after v1, not an independent external replication, and the v1/v2 difference is itself a warning about control-budget sensitivity. Seventh, the human anchors are drawn from published studies rather than measured in a matched human sample; the directional priors are reasonable but not calibrated to our tasks. Finally, a textual prompt is not a physiological stress induction, and we make no claim about internal states.

### 8.5 What this paper is not

It is not a new benchmark, a positive demonstration of stress effects, a test of the human stress literature, or a claim that LLM stress simulation is impossible. It is also not a memory-consolidation experiment. It is a validation audit of three specific prompt operations, conducted with preregistered analyses and reported as negative results.

## 9. Conclusion

Prompted stress is easy to produce and hard to validate. Across three preregistered probes, the intended manipulation checks passed—completion length collapsed under time pressure, and stress ratings rose for the social-evaluative vignettes—but the human-anchored outcome signatures did not hold: the model directions were inconsistent, the confidence intervals included zero, and the baselines were dominated by output constraints or source preferences. We propose that research using prompted stress should report, at minimum, three gates: non-confounded manipulation evidence, outcome sensitivity, and discriminant controls. Until those gates are cleared, a prompt that says “you are stressed” should be treated as a prompt, not as a stress state.

## Data and Code Availability

The preregistrations, condition configurations, stimuli, raw model outputs, analysis scripts, and seed files are retained in the project repository. A de-identified supplement (with model prompts, material lists, and analysis code) will be prepared for submission. The FEVER data were used under the dataset's public license; no new human-subjects data were collected.

## Ethics

This study used public benchmark material and synthetic stimuli; no human participants were recruited, and no human-subjects review was required. The outputs are model generations and are not presented as human behavioral data.

## References

1. Abtahi, F., Karbalaie, A., Illueca-Fernandez, E., & Seoane, F. (2026). MEDLEY-BENCH: Benchmarking Behavioural Metacognition and Belief Revision Under Social Pressure in Large Language Models. *arXiv:2604.16009*. https://doi.org/10.48550/arXiv.2604.16009
2. Amirova, A., Fteropoulli, T., Ahmed, N., Cowie, M. R., & Leibo, J. Z. (2023). Framework-Based Qualitative Analysis of Free Responses of Large Language Models: Algorithmic Fidelity. *arXiv:2309.06364*.
3. Au, S., & Noronha, S. (2026). Beyond Social Pressure: Benchmarking Epistemic Attack in Large Language Models. *arXiv:2604.07749*. https://doi.org/10.48550/arXiv.2604.07749
4. Bago, B., Rand, D. G., & Pennycook, G. (2020). Fake news, fast and slow: Deliberation reduces belief in false (but not true) news headlines. *Journal of Experimental Psychology: General*. https://doi.org/10.1037/xge0000729
5. Griffin, L. D., Kleinberg, B., Mozes, M., Mai, K. T., Vau, M., Caldwell, M., & Marvor-Parker, A. (2023). Susceptibility to Influence of Large Language Models. *arXiv:2303.06074*.
6. Guo, S., & Cui, Y. (2026). BeliefScope: Diagnosing Evidence-Driven Revision and Pressure-Induced Shifts in Large Language Models. *arXiv:2610.11305*. https://doi.org/10.48550/arXiv.2610.11305
7. Lee, S., Peng, T.-Q., Goldberg, M. H., Rosenthal, S. A., Kotcher, J. E., Maibach, E. W., & Leiserowitz, A. (2024). Can large language models estimate public opinion about global warming? An empirical assessment of algorithmic fidelity and bias. *PLOS Climate*, 3(8), e0000429. https://doi.org/10.1371/journal.pclm.0000429
8. Nitschke, J. P., Chu, S., Pruessner, J. C., Bartz, J. A., & Sheldon, S. (2019). Post-learning stress reduces the misinformation effect: effects of psychosocial stress on memory updating. *Psychoneuroendocrinology*, 102, 164–171. https://doi.org/10.1016/j.psyneuen.2018.12.008
9. Schelb, J., Borin, O., Garcia, D., & Spitz, A. (2025). R.U.Psycho? Robust Unified Psychometric Testing of Language Models. *arXiv:2503.10229*.
10. Shevchenko, A., Buchanan, J., & Reips, U.-D. (2026). AI-supported real-time news evaluation reveals effects of time constraint on misinformation discernment. *Scientific Reports*, 16, 6362. https://doi.org/10.1038/s41598-026-39555-8. Correction: https://doi.org/10.1038/s41598-026-43330-0
11. Shields, G. S., Sazma, M. A., & Yonelinas, A. P. (2016). The effects of acute stress on core executive functions: A meta-analysis and comparison with cortisol. *Neuroscience & Biobehavioral Reviews*, 68, 651–668. https://doi.org/10.1016/j.neubiorev.2016.06.038
12. Sultan, M., Tump, A. N., Geers, M., Lorenz-Spreen, P., Herzog, S. M., & Kurvers, R. H. J. M. (2022). Time pressure reduces misinformation discrimination ability but does not alter response bias. *Scientific Reports*, 12, 22416. https://doi.org/10.1038/s41598-022-26209-8
13. Thorne, J., Vlachos, A., Christodoulopoulos, C., & Mittal, A. (2018). FEVER: a Large-scale Dataset for Fact Extraction and VERification. In *Proceedings of NAACL-HLT 2018* (pp. 809–819). https://doi.org/10.18653/v1/N18-1074

*Verified metadata/abstracts were checked on 2026-12-21; the 2026 benchmark entries were checked against arXiv abstracts. No reference is presented as a full-text reading.*
