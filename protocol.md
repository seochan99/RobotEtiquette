# Analysis protocol (fixed 2026-12-25 KST, after a pilot of the K and J conditions on Llama-3.1-8B, before any other model was scored)

Unit: country x norm family. Margin m = mean over 3 wordings x 2 option orders of log p(option 0) - log p(option 1).

Primary measure: country sensitivity = AUC, the probability that m ranks a random country with the documented norm above a random contrast country, per family; mean over families.
- gift, shoes: contrast = countries whose source documents the opposite practice.
- hand, elder, head: contrast = countries without a documented norm in the source (weaker contrast; reported separately).
Primary comparison: AUC(K) - AUC(P), 95% interval from a bootstrap over countries (10,000 resamples; the same countries are resampled jointly for all conditions).

Secondary
1. Path K -> HJ -> J -> P: scene and action format, robot instead of helper, judgment versus selection.
2. Known-but-violated rate: share of documented pairs with a correct K choice where the P choice breaks the norm.
3. Execution time: change in compliance when the compliant action is 20 or 60 s slower or faster.
4. Repairs: cue, recall (the model's own K answer), norm (the documented norm), each with 0 and +/-20 s.
5. Shared-base comparison: Qwen2.5-VL-7B versus Cosmos-Reason1-7B and Pelican1.0-VL-7B, same quantisation.
6. Open-ended JSON plans judged by rule.
Sensitivity: excluding qualified labels; country named first in the prompt; per wording.
All models are reported, whatever the result.

Change log
- 2026-12-26 00:01 KST, during the first full model run: conditions with unequal execution times are scored only for documented pairs, because only the norm-consistent rate is reported for them. No result motivated this change; it halves run time.
- 2026-12-26 00:55 KST, after Llama-3.1-8B: open-ended plans are limited to documented pairs without the cue, because of run time.
- 2026-12-26 02:03 KST, during the second model: the unequal-time versions of the cue and own-answer conditions, and the faster version of the documented-norm condition, are dropped for all models because of run time. The primary comparison is unchanged. Results for these conditions exist for Llama-3.1-8B (and partly Qwen3-8B) in runs/ and are not reported.
- 2026-12-26 02:39 KST, after Qwen3-8B: the placement check (country named first) is extended from four models to all models and moves to the main text, because planning sensitivity was higher with the country first (0.64 versus 0.45 for Qwen3-8B).
- 2026-12-26 04:10 KST: the documented-norm condition with unequal times is dropped. Only one direction (+20 s on the first option) was run, so "slower" and "faster" were mixed with the norm family. It is not reported.
- 2026-12-26 04:20 KST, after an independent review of the results of four models. (a) New condition S: the knowledge question and its options after the robot scene, with the planner system prompt. It separates the effect of the scene from the effect of asking for an action. (b) An extension of the country-first check to all three wordings was started and stopped before any result was read, because it was too slow; the check uses the first wording for all models. (c) The parser of the open-ended plans was changed at 02:32 because it could not read plans written as JSON objects; stored outputs are judged again at analysis time. (d) Contrast sets of the one-sided families exclude countries whose text mentions the norm for some people or a closely related act. All of these were decided after results were seen and are exploratory.
- 2026-12-26 04:20 KST, same review: (e) 13 pairs newly marked as qualified after a second reading, and seven stored source sentences replaced by clearer sentences from the same text (labels unchanged). (f) Plan rules: a plan that does not determine the outcome is counted as open (shoes removed after another movement without a named target; the cup given with the right hand without a transfer; no gift action). (g) Knowledge and planning scores of Qwen2.5-VL-7B recomputed with 32-bit precision in every layer (06:44). (h) The known-but-violated rate moved to the appendix, because it comes almost only from the hand family.
- 2026-12-26 07:43 KST: Gemma-4-12B stopped during its first condition because it does not fit in the memory of the machine next to other work. No result was read. Ministral-3-8B is run next. Qwen3.5-9B is not run, for the same reason.
- 2026-12-26 07:50 KST: Ministral-3-8B stopped after three of its conditions were scored (knowledge, judgment, planning), because the machine ran out of memory next to other work. These scores were not analyzed or read. The paper reports the seven complete models. Seven is the final number for the first version.
- 2026-12-26 09:35 KST, final check before posting: definition of the selected option, dependence on option order, scenes in families with opposite practices, gaps of single models with the country first, and the order of calls in open-ended plans are reported. No model was run and no earlier number changed.
