# E. Two reading levels: generation options and faithfulness evidence (2026-12-22)

Goal: code computes every number and table from stored official data, an LLM writes the Korean interpretation, the report comes in a layperson level and an expert level, and an LLM editor must pass it before publication. This note weighs four ways to produce the two levels, with published evidence on faithfulness when LLMs simplify text.

Labels used: **[source]** is what a page fetched today says (quoted, with URL). **[inference]** is my own reasoning. **unverified (memory)** marks claims I did not fetch today.

---

## 1. Option table

| Option | Consistency risk (contradiction / omission / added claims) | LLM calls per report (writing only) | How the editor can check equivalence | Evidence for | Evidence against |
|---|---|---|---|---|---|
| (a) Two texts generated separately from the same computed facts | **Contradiction: highest.** Two independent samples can interpret the same facts differently (direction, cause, emphasis). Omission: each text can drop different items. Added claims: the plain text tends to add outside "explanations" | 2 (parallel) | Code: number-set check of each text against the fact table. Claim level: extract claims from each text, map each to fact IDs, compare the two claim sets. Disagreement between the two texts is itself a hallucination signal (SelfCheckGPT premise) | Each text is judged against the facts, not against another LLM text, so no error carries over. Disagreement between independent samples flags hallucination (SelfCheckGPT, EMNLP 2023) | Same model self-contradicts often: 17.7% of ChatGPT sentences (Mündler et al., arXiv preprint). Abstractive plain writing correlates with unfaithfulness (FAREBIO) |
| (b) Expert text first, then a plain rewrite of it | Contradiction: low (the rewrite sees the expert text). **Omission: high**, the classic simplification failure (deletion). Added claims: medium (jargon explanations bring outside knowledge). Errors in the expert text carry into the plain one | 2 (sequential) | Pairwise: NLI/LLM entailment of each plain sentence against the expert text plus facts. QA-based (QAGS/InfoLossQA style): questions answerable from the expert text must be answerable from the plain one. Number-set: plain numbers ⊆ expert numbers ⊆ fact table | The standard simplification setting that the factuality literature studies, so its error types are mapped (Devaraj et al., ACL 2022; InfoLossQA, ACL 2024) | Deletion is the dominant error in simplification references (Devaraj Table 4). LLM simplification of Korean consent forms reduced risk content (JMIR 2025). Errors chain (telephone-game drift, ICLR 2025) |
| (c) One plain text with expandable expert layers / glossary tooltips | **Lowest.** One body text, so the levels cannot contradict each other. Risk moves into each expanded layer and each glossary entry | 1 (+0 if the glossary is a fixed, curated dictionary; +1 if the expert layers are generated) | Body: claim and number checks against facts. Glossary: curated once by a person, no per-report check. Expert layers: each one checked against its fact IDs only | Layered reading aid (definitions, section gists) made papers easier to read "without a loss in paper comprehension" (Paper Plain, 24-person study) | Expert readers get the plain text plus add-ons, not a text written for them. The owner asked for two writing styles, so (c) alone may not meet the requirement [inference] |
| (d) Plain text first, expert text derived from it | Contradiction: low. **Added claims: high by design**, because the expert version must add detail that the plain text does not hold; that detail can only come from the facts or from model knowledge. Plain-level omissions cap what the expert text says | 2 (sequential) | Expert additions cannot be checked against the plain text (they are new by definition), so the editor must check against the facts anyway. Then the plain text adds nothing to the check | No direct study found | Elaboration is the "insertion" error class (Devaraj). The plain text's omissions propagate upward [inference] |
| Hybrid [inference, no study tests it] (a′): one call writes a numbered claim list (interpretation + fact IDs), then two calls render plain and expert prose from that list, each sentence tagged with claim IDs | Contradiction: low (interpretation is decided once). Omission: checkable by code (required claim IDs must appear in both). Added claims: checkable (a sentence with no claim ID is flagged) | 3 (1 + 2 parallel) | Code: claim-ID coverage and number-set equality per level. LLM/NLI: each sentence entails its tagged claims. No text-to-text comparison needed | Follows vendor guidance to cite sources per claim and to restrict to provided information (Anthropic docs). Matches claim-level checking (FActScore, Google check-grounding) | Untested here. Tagging can be gamed (a sentence tagged with a claim it does not state), so the entailment check stays necessary |

---

## 2. Evidence (fetched 2026-12-22)

### 2.1 Factual errors in simplification

**Devaraj, Sheffield, Wallace, Li. "Evaluating Factuality in Text Simplification." ACL 2022, pp. 7331–7345.** https://aclanthology.org/2022.acl-long.506/ (PDF https://aclanthology.org/2022.acl-long.506.pdf read today)
- [source] Abstract: models risk "inserting statements unsupported by the corresponding original text, or by omitting key information." "We find that errors often appear in both that are not captured by existing evaluation metrics."
- [source] Taxonomy: Insertion, Deletion, Substitution, each graded 0/1/2 (2 = "doesn't preserve main idea").
- [source] On reference (human) simplifications: "Deletion errors are far more common than insertion errors in both datasets." Table 4: Newsela deletion level 2 = 42.9%, insertion level 2 = 11.1%; Wikilarge deletion level 2 = 3.5%, insertion level 2 = 0.3%.
- [source] On system outputs: "there is a clear positive correlation between the severity of deletion errors and the degree of length reduction." "In general the models produce substitution errors more frequently than are found in the dataset, meaning that they are introduced by the models themselves." "T5 ... produced more insertion errors." (Pre-LLM models: Dress, EditNTS, T5, Access, ControlTS.)
- [source] Metrics: "the semantic similarity measures explored capture deletion errors quite well, while being a moderate indicator of insertion errors and a very weak one for substitution errors." FactCC and DAE "correlate less with insertion and deletion annotations than even surface-level measures of semantic similarity."

**Trienes et al. "InfoLossQA: Characterizing and Recovering Information Loss in Text Simplification." ACL 2024.** https://arxiv.org/abs/2401.16475 (venue from ACL Anthology search result https://aclanthology.org/2024.acl-long.234)
- [source] Simplification causes "deletion of information and vagueness"; "information loss occurs frequently"; "models struggle to reliably identify information loss."
- [source, search snippet only] Loss types are deletion and oversimplification; 1,000 QA pairs over 104 RCT abstracts.

**Agrawal, Carpuat. "Do Text Simplification Systems Preserve Meaning? A Human Evaluation via Reading Comprehension." TACL 2024, vol. 12.** https://aclanthology.org/2024.tacl-1.24/
- [source] The best supervised system "struggles with at least 14% of the questions, marking them as “unanswerable” based on simplified content."

**Wu, Arase. "An In-depth Evaluation of Large Language Models in Sentence Simplification with Error-based Human Assessment." ACM TIST (accepted).** https://arxiv.org/abs/2403.04963
- [source] "LLMs generally generate fewer erroneous simplification outputs compared to the previous state-of-the-art." Automatic metrics "lack sufficient sensitivity to assess the overall high-quality simplifications."

### 2.2 LLM plain-language summaries (medical, closest domain with data)

**Fang, Dai, Karimi. "Understanding Faithfulness and Reasoning of Large Language Models on Plain Biomedical Summaries" (FAREBIO). Findings of EMNLP 2024, pp. 9890–9911.** https://aclanthology.org/2024.findings-emnlp.578.pdf (read today)
- Setup: 175 plain summaries from 7 LLMs (GPT-4, Claude-3, Gemini-1.5, Llama-3, Flan-T5, two fine-tuned), annotated per sentence by two medical doctors.
- [source] "we observe the non-faithful hallucination rate ... ranging from 3% to 17% and from 16% to 72% at the sentence and summary level, respectively."
- [source] "most LLMs show a high rate of non-faithful but factual hallucination" (content correct in the world but not in the source, that is, outside knowledge added to explain things).
- [source] "the level of abstractiveness shows a negative correlation with the faithfulness of plain summaries." "generating more readable plain summaries in the biomedical domain could introduce more factual hallucinations."
- [source] Table 2 (sentence-level detection of non-faithful sentences vs doctors): GPT-4 (only label) recall 0.40, Claude-3 (only label) recall 0.38, AlignScore recall 0.21; QuestEval/QAFactEval/SummaC recall 0.91–0.99 but they flag 60–97% of all sentences as non-faithful while only 11% are. "current metrics trained on the general domain ... do not achieve strong agreement with human annotations."
- [source] Self-preference: "there is no strong evidence showing they tend to favour their generation over those generated by other models," but "the different construction of prompts would also impact the model tendency."

**Stenzl et al. "Enhancing the quality and trustworthiness of large language model-generated summaries of clinical oncology literature." JAMIA Open 9(3), 2026, ooag078.** Fetched secondary page: https://eipm.weill.cornell.edu/node/2152 (publisher page not fetched)
- [source] LLM scientific summaries: "high faithfulness (88.9%" with "low hallucinations (9.6%." Expert-written plain language summaries: "61.6% [60.1-63.1] faithfulness," hallucination "40.6%," which "likely reflects extrinsic hallucinations added for context."
- [source] LLM panel vs human panel agreement "substantial (kappa 0.67)," above human-human (0.43) and LLM-LLM (0.40).

**Oh et al. "Large Language Model–Assisted Surgical Consent Forms in Non-English Language: Content Analysis and Readability Evaluation." JMIR 2025 (Korean, ChatGPT-4o).** https://pmc.ncbi.nlm.nih.gov/articles/PMC12200805/
- [source] Mixed-effects model found a significant drop in risk scores (paired t-test P=.06); authors describe "potential omissions in critical safety information"; conclusion: LLM-assisted forms "may compromise certain aspects of content completeness, particularly in risk disclosure." Reviewers found no explicit omissions but judged the text overly simplified.
- This is the only Korean LLM simplification study found. It is medical, not finance.

### 2.3 Omission vs hallucination: which is more common

- [source] Human reference simplifications: deletion far more common than insertion (Devaraj Table 4).
- [source] Pre-LLM model outputs: deletion severity tracks length reduction; substitution and insertion vary by model (Devaraj §7).
- [source] LLM plain summaries in medicine: the dominant failure measured is unfaithful-but-factual addition of outside knowledge (FAREBIO); human plain summaries carry 40.6% hallucination, mostly extrinsic context (Stenzl). Korean consent forms: loss of risk content (Oh).
- [source, search snippet only, not fetched] An EMNLP 2025 industry paper says omission datasets are scarce because evaluation "predominantly focus[es] on hallucinations" (https://aclanthology.org/2025.emnlp-industry.22.pdf).
- [inference] Both occur. Deletion is the default failure of shortening; addition of outside explanation is the default failure of LLM plain writing. Omission is harder to catch, because a checker reading only the output sees nothing wrong. Omission needs a reference list of what must appear.

### 2.4 Checking methods and their limits

- **QAGS** (Wang, Cho, Lewis, ACL 2020) https://aclanthology.org/2020.acl-main.450/ [source]: "if we ask questions about a summary and its source, we will receive similar answers if the summary is factually consistent with the source."
- **SummaC** (Laban et al., TACL 2022) https://aclanthology.org/2022.tacl-1.10/ [source]: fixes the NLI "mismatch in input granularity" by "segmenting documents into sentence units and aggregating scores"; "balanced accuracy of 74.4%."
- **AlignScore** (Zha et al., ACL 2023) https://aclanthology.org/2023.acl-long.634/ [source]: 355M model that "matches or even outperforms metrics based on ChatGPT and GPT-4."
- **FActScore** (Min et al., EMNLP 2023) https://arxiv.org/abs/2305.14251 [source]: "breaks a generation into a series of atomic facts"; "ChatGPT only achieves 58%" on biographies.
- **MiniCheck / LLM-AggreFact** (Tang, Laban, Durrett, EMNLP 2024) https://arxiv.org/abs/2404.10774 [source]: small checker that "reaches GPT-4 accuracy" at "400x lower cost."
- **SelfCheckGPT** (Manakul et al., EMNLP 2023) https://arxiv.org/abs/2303.08896 [source]: "for hallucinated facts, stochastically sampled responses are likely to diverge and contradict one another."
- **Self-contradiction** (Mündler et al., arXiv preprint, v3 2024) https://arxiv.org/abs/2305.15852 [source]: contradictions in "17.7% of all sentences produced by ChatGPT"; detector "around 80% F1"; mitigation "iteratively refines the generated text."
- **Limits** [source]: FAREBIO Table 2 above (low recall for LLM judges and AlignScore; over-flagging for QA/NLI metrics in a specialist domain). Devaraj: similarity measures catch deletion, not substitution. TofuEval (NAACL 2024) https://arxiv.org/abs/2402.13249: LLMs as binary factual judges "perform poorly and can be outperformed by prevailing state-of-the-art specialized factuality evaluation metrics." FaithBench (arXiv preprint) https://arxiv.org/abs/2410.13210: "even the best hallucination detection models have near 50% accuracies on FaithBench"; note its hard cases were chosen where detectors "including GPT-4o-as-a-judge, disagreed," so the 50% is on a selected hard set.
- **Language** [inference]: SummaC, AlignScore, FactCC, MiniCheck and QAGS were trained and evaluated in English. I found no fetched evidence they work on Korean. For Korean text the usable checkers are code (numbers, claim IDs) and LLM judges. K-HALU (Korean hallucination benchmark, ICLR 2025) appeared in a search result only, unverified.

### 2.5 LLM-as-judge reliability

- [source] Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2306.05685 Names "position, verbosity, and self-enhancement biases"; GPT-4 reaches "over 80% agreement" with humans.
- [source] Panickssery et al. "LLM Evaluators Recognize and Favor Their Own Generations." https://arxiv.org/abs/2404.13076 (the arXiv page lists no venue; NeurIPS 2024 is unverified (memory)). Defines "self-preference, where an LLM evaluator scores its own outputs higher than others'."
- [source] FAREBIO found no strong self-preference in faithfulness judging, but prompt format shifted judgments.
- [source] Stenzl: a multi-LLM panel agreed with a human panel at kappa 0.67, above single-pair agreement.
- [inference] A single same-model editor is the weakest setup: self-preference plus low recall for unfaithful sentences (0.38–0.40 in FAREBIO). A panel of different vendors' models, judging per claim and not per report, is the setup with the most support.

### 2.6 Vendor guidance

- [source] Anthropic, "Reduce hallucinations." https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations
  - "Allow Claude to say “I don’t know”."
  - "Verify with citations: Make Claude’s response auditable by having it cite quotes and sources for each of its claims. You can also have Claude verify each claim by finding a supporting quote after it generates a response. If it can’t find a quote, it must retract the claim."
  - "Best-of-N verification: Run Claude through the same prompt multiple times and compare the outputs. Inconsistencies across outputs could indicate hallucinations."
  - "External knowledge restriction: Explicitly instruct Claude to only use information from provided documents and not its general knowledge."
  - "although these techniques significantly reduce hallucinations, they don’t eliminate them entirely."
- [source] Anthropic, "Citations." https://platform.claude.com/docs/en/build-with-claude/citations
  - "citations are guaranteed to contain valid pointers to the provided documents."
  - "Citations cannot be used together with structured outputs" (400 error).
  - [inference] A valid pointer proves the quoted span exists, not that the sentence is entailed by it. Entailment still needs a check.
- [source] Google Cloud, "Check grounding." https://docs.cloud.google.com/generative-ai-app-builder/docs/check-grounding
  - Support score is "a number from 0 to 1 that indicates how grounded an answer candidate is"; "a sentence is considered a single claim"; a partly supported claim gets no citation; default threshold 0.6; up to 200 facts per request.
  - [inference] This is the claim-per-sentence pattern the hybrid (a′) uses, offered as a product.

### 2.7 Chained derivation vs shared facts

- [source] Perez et al. "When LLMs Play the Telephone Game," ICLR 2025. https://arxiv.org/abs/2407.04503 Small biases "risk being amplified in iterated interactions," pushing content toward "attractor states." Chains there are many steps long.
- [source] Stenzl: human plain summaries written from a source lose faithfulness mainly by added context (40.6% hallucination).
- No study found that directly compares "derive level 2 from level 1" against "render both from a shared fact set." [inference] With two steps, compounding is limited, but (b) and (d) make the second text's correctness depend on the first's. Generating both from one fact/claim list keeps each text one step from the facts, which is also what the code-computed numbers already give this app.

### 2.8 Layered / expandable reading aids

- [source] August et al. "Paper Plain." https://arxiv.org/abs/2203.00130 (arXiv page lists no venue; TOCHI 30(5) 2023 per search result, not fetched). Readers had "an easier time reading and understanding research papers" "without a loss in paper comprehension."

### 2.9 Finance

- [source] Cao et al. "Characterizing Multimodal Long-form Summarization: A Case Study on Financial Reports." https://arxiv.org/abs/2404.06162 (arXiv page lists no venue). Offers "a taxonomy of numeric hallucination"; finds "a position bias in LLMs."
- Search snippet only (unverified): numeric hallucination about 4–6.5% for Claude 2.x and GPT-4 on 10-K summaries; COLM 2024 venue.
- No fetched study of LLM simplification for finance in Korean.

---

## 3. Inference: what this means for the app

1. Numbers are the easy part. The app's numbers come from code, so a code check can require every numeral in either text to match a value in the fact table (after unit and rounding normalization). No LLM judge is needed for that, and the judges are weakest exactly there (substitution errors are the hardest for similarity metrics, Devaraj).
2. The hard parts are omission in the plain text and outside explanation added to the plain text. Both are documented as the main LLM plain-writing failures (FAREBIO, Oh, Stenzl). Omission is only checkable against a list of what must appear.
3. That points to the hybrid (a′): decide interpretation once as a numbered claim list tied to fact IDs, render two texts from it, and have the editor check (i) numbers by code, (ii) required claim IDs present in both texts by code, (iii) each sentence entailed by its tagged claims by an LLM panel, (iv) any untagged sentence is either a glossary-style definition from a fixed dictionary or a fail. Plain-language jargon explanations should come from a curated glossary, the (c) idea, rather than be written fresh, since fresh explanations are where outside knowledge enters.
4. (a) pure is the riskiest for contradiction; (b) is the riskiest for omission; (d) cannot be checked against its parent text. (c) is the safest but may not satisfy the two-style requirement alone. It combines well with (a′).
5. Editor design: per-claim judging, a different vendor's model from the writer (self-preference), and a measured recall on a small labeled set of Korean reports before trusting it. FAREBIO shows judge recall near 0.4 for unfaithful sentences in a specialist domain, so a single LLM pass should not be the only gate.
6. Retry-until-pass loops (the owner's separate question) interact with this: with low judge recall, retrying until the judge passes selects for text that fools the judge as well as for good text. [inference; no study fetched on this point]

---

## 4. Fetch log

- Failed or partial: ACL Anthology PDFs returned binary to WebFetch; read via the saved PDF instead (Devaraj, FAREBIO). JMIR e73222 page returned empty; used PMC copy. docs.anthropic.com and cloud.google.com redirected; fetched new URLs. JAMIA Open publisher page not fetched; used Weill Cornell page. EMNLP 2025 industry omission paper and K-HALU: search snippets only. No fetch hung over a minute.
- Not fetched, cited only as unverified (memory): Panickssery venue (NeurIPS 2024); Paper Plain venue (TOCHI 2023, from search snippet); Cao et al. venue (COLM 2024) and its rates.
