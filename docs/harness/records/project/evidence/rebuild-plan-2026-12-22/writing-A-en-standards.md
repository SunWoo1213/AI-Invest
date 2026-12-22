# A. International plain-language and retail-disclosure standards: checkable writing rules

Fetched 2026-12-22. Goal: concrete, checkable writing rules for a Korean AI investment report (layperson level plus an optional expert level; a decision aid, never a recommendation).

Check labels: **D** = code check, **L** = model judge, **H** = human test.
"Number" says whether the source gives a numeric threshold. None of these sources gives a Korean-language number. Every Korean number below is a proposal, not a sourced fact.

## 0. Fetch log

| Source | URL actually read | Result |
|---|---|---|
| SEC Plain English Handbook (1998) | https://www.sec.gov/pdf/handbook.pdf | Read in full (PDF saved, `pdftotext`). Page numbers below are the handbook's printed page numbers |
| 17 CFR 230.421 | eCFR (https://www.ecfr.gov/...section-230.421) | **Refused**: redirected to `unblock.federalregister.gov` (automated access block). Not retried |
| 17 CFR 230.421 | https://www.law.cornell.edu/cfr/text/17/230.421 | Read. Matches the copy of Rule 421 printed in the SEC handbook appendix (handbook.pdf pp. 65-66 region) |
| digital.gov plain language guide | /guides/plain-language, /principles, /principles/{write-for-reader, organize, short-simple, avoid-jargon}, /writing, /writing/clear-short, /writing/style, /design/headings, /test | Read. plainlanguage.gov/guidelines/ now 301-redirects to digital.gov/guides/plain-language |
| ISO 24495-1:2023 | iso.org/standard/78907.html and iso.org OBP | **Refused (HTTP 403)** both |
| ISO 24495-1:2023 | DIN official table-of-contents previews: https://www.din.de/de/mitwirken/normenausschuesse/nat/veroeffentlichungen/wdc-beuth:din21:370015899/toc-3456451/download (ISO 24495-1:2023-06 (E)) and ...din21:375008622/toc-3527981/download (DIN ISO 24495-1:2024-03) | Read. **Headings only**, no guideline body text. AccessibleEU page (EC) read too; it gives only the one-line scope |
| FCA PRIN 2A.5 | https://www.handbook.fca.org.uk/handbook/PRIN/2A/5.html | JS app, no text. Used the FCA's own sourcebook PDF https://api-handbook.fca.org.uk/files/sourcebook/PRIN.pdf ("This sourcebook was last updated in June 2026") |
| FCA FG22/5 (July 2022) | https://www.fca.org.uk/publication/finalised-guidance/fg22-5.pdf | Read chapter 8 (PDF saved, `pdftotext`) |
| PRIIPs Reg 1286/2014 | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32014R1286 | Read (original text, not the consolidated version) |
| PRIIPs Delegated Reg 2017/653 | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32017R0653 | Read **original 2017 text**. Later amended (e.g. by 2021/2268); consolidated wording not checked |
| IOSCO FR05/2019 | https://api.iosco.org/library/pubdocs/pdf/IOSCOPD626.pdf | Read (iosco.org host returned HTML, api.iosco.org served the PDF) |

Corrections to the existing project doc `report-format-research-2026-12-21.md` section 3:
- The "3~8 sentences, 150 words" paragraph rule is on **digital.gov/guides/plain-language/writing/clear-short**, not on `/writing` (that overview page has no numbers today).
- The FCA "avoid unnecessary disclaimers" point exists at two levels: FG22/5 **8.13** (guidance prose) and **PRIN 2A.5.7(4)** (Handbook guidance "G"). The binding rules ("R") are PRIN 2A.5.3, 2A.5.8, 2A.5.10.
- 421(d)(2) has six items, (i)-(vi), and no (d)(3) list.

## 1. Who gives numbers, who refuses

| Source | Numbers given | Refuses or omits |
|---|---|---|
| SEC Handbook | None as a rule. Only annotations on sample "before" documents in the appendix: "Long sentence–60+ words", "Long sentence–50+ words", "Many long sentences–40+ words" (illustrations, not limits) | Ch. 9 (p. 57) rejects readability formulas as a test of clarity. P. 21: "guidelines, not hard and fast rules" |
| Rule 421 | None | "Short sentences" with no length |
| digital.gov | Paragraph: "no more than 150 words in three to eight sentences"; "never longer than 250 words". Abbreviations: "no more than three, preferably two" per document. Headings: "three or fewer" levels. Testing: "test at least twice" | No sentence word count ("clear-short" page gives none). No reading-grade target ("write-for-reader" page gives none) |
| ISO 24495-1 | Unknown: body text not readable today. **Unverified (memory)**: the standard gives no fixed sentence-length or reading-grade numbers | — |
| FCA FG22/5 | 8.34: "one in seven adults have literacy skills at or below those expected of a nine- to 11-year-old"; 34% low numeracy. 8.35: GDS writes GOV.UK "for a nine-year-old reading age" (cited as consistent, not imposed) | No word or sentence limits |
| PRIIPs | KID max "three sides of A4" (Reg Art 6(4)). Delegated Reg Annex III: SRI explanation "maximum of 300 characters in plain language"; other material risks "maximum of 200 characters" | No sentence limits |
| IOSCO FR05/2019 | None | P. 4: "Shorter does not always mean simpler or better" |

Conclusion: no source fixes a words-per-sentence number. The only hard length numbers are per paragraph (digital.gov), per document (PRIIPs 3 A4 sides), and per explanation slot (PRIIPs 300 and 200 characters). Korean thresholds must be set by the project and tested with readers.

## 2. Rules

Format per rule: source · URL · section · exact quote → rule for Korean report text → check.

### R1. Big picture and bottom line first
- SEC Handbook ch. 5, p. 15: "First, present the big picture before the details."
- digital.gov /principles/organize, "Make it easy to follow": "Start by stating your purpose and the bottom line." / "Put the most important information at the beginning." / "Include background information (when necessary) toward the end."
- FCA FG22/5 8.13 (Layering): consumers "often rely more heavily on the first piece of information they encounter when making decisions."
- **Rule**: 1층 첫 문단은 "오늘 무슨 일이 있었고 왜 중요한가"를 2문장 안에 말한다. 배경·역사·용어 설명은 뒤에 둔다.
- **Check**: L (첫 문단만 읽고 핵심 사건을 말할 수 있는가). D (1층 첫 블록의 문장 수 상한).

### R2. Short sentences, one idea each (no number given)
- Rule 421(b)(1) (Cornell LII): "Whenever possible, use short, explanatory sentences and bullet lists;" 421(d)(2)(i): "Short sentences;"
- digital.gov /writing/clear-short, "Write short sentences": "Express only one idea in each sentence."
- SEC Handbook p. 28: "The longer and more complex a sentence, the harder it is for readers to understand any single portion of it."
- **Rule**: 한 문장에는 하나의 사실 또는 하나의 판단만 담는다. "~하고, ~하며, ~해서" 연결을 2번 넘게 잇지 않는다. 문장 길이 상한(예: 공백 포함 N자)은 **프로젝트 제안 값**이다.
- **Check**: D (글자 수 상한, 연결 어미 개수). L (한 문장에 사실이 둘 이상인가).

### R3. Short paragraphs with a topic sentence (number given)
- digital.gov /writing/clear-short, "Write short paragraphs": "Writing experts recommend paragraphs of no more than 150 words in three to eight sentences." "Paragraphs should never be longer than 250 words."
- Same page, "Cover one topic in each paragraph": "Each paragraph should start with a topic sentence that captures the essence of everything in the paragraph."
- **Rule**: 문단은 한 주제, 첫 문장이 그 문단의 요지다. 문단 문장 수 상한 8. 영어 150단어의 한국어 환산값은 출처가 없으므로 제안 값으로 둔다.
- **Check**: D (문단당 문장 수 ≤ 8). L (첫 문장이 문단 요지인가).

### R4. Everyday words; explain unavoidable terms where they first appear
- Rule 421(d)(2)(ii): "Definite, concrete, everyday words;" (d)(2)(v): "No legal jargon or highly technical business terms;"
- SEC Handbook p. 30: "In those instances where there is no plain English alternative, explain what the term means when you first use it."
- PRIN 2A.5.7(2) (G): "use plain and intelligible language and, where use of jargon or technical terms is unavoidable, explain the meaning of any jargon or technical terms as simply as possible;"
- FG22/5 8.13 (Simple): "Where possible, jargon or technical terms should be avoided."
- PRIIPs Reg recital (14): avoid "financial jargon and terminology which is not immediately clear to retail investors."
- **Rule**: 1층에서는 용어 목록(PER, 밸류에이션, 유동성, 가이던스, bp 등)에 있는 말을 쓰지 않거나, 처음 나온 문장 안에서 바로 풀어 쓴다. 2층(전문가)은 용어를 써도 되지만 처음 나올 때 한 번 푼다.
- **Check**: D (용어 사전 매칭 + 같은 문장 또는 바로 뒤 괄호에 풀이가 있는지). L (풀이가 일반인에게 실제로 쉬운가).

### R5. A glossary is a supplement, not the main explanation
- Rule 421(b)(3): "Avoid frequent reliance on glossaries or defined terms as the primary means of explaining information in the prospectus." "Define terms in a glossary or other section of the document only if the meaning is unclear from the context."
- digital.gov /principles/avoid-jargon: "Avoid long sections of definitions at the beginning or end of your document." "If you must have a definition section, place definitions at the end." "Writers sometimes define terms they think they might use, but don't."
- **Rule**: 용어 풀이 섹션은 본문 풀이를 대신하지 않는다. 용어 풀이에는 본문에 실제로 나온 용어만 넣고, 맨 끝에 가나다순으로 둔다.
- **Check**: D (풀이 목록 ⊆ 본문 사용 용어; 본문 첫 사용 위치에도 풀이가 있음; 정렬).

### R6. No invented abbreviations; cap abbreviations (number given)
- SEC Handbook p. 30: "don't create new jargon that's unique to your document in the form of acronyms or other words." P. 31: acronyms "widely understood to the investing public ... can safely be used".
- digital.gov /writing/style, "If you must abbreviate": "Always define an abbreviation the first time you use it." "Limit the number of abbreviations you use in one document to no more than three, preferably two."
- **Rule**: 리포트가 새 약어를 만들지 않는다. 1층의 영문 약어(ETF, PER 등)는 3개 이하, 처음 나올 때 풀어 쓴다.
- **Check**: D (영문 대문자 토큰 개수와 첫 등장 풀이 여부).

### R7. Same word for the same thing
- digital.gov /principles/short-simple: use the same term for the same concept, "continue to use this term throughout the material." "You don't need to use synonyms to make your writing more interesting."
- FG22/5 8.13 (Layering): layers must be "coherent"; features "should be described in a way that is consistent with other documents."
- **Rule**: 같은 대상은 리포트 전체에서 한 이름으로 부른다(예: "주가"와 "가격"을 섞지 않는다). 1층과 2층은 같은 사실을 다른 말로 모순되게 쓰지 않는다.
- **Check**: D (동의어 묶음 사전으로 혼용 탐지). L (1층 주장이 2층과 모순되는가).

### R8. Active voice, positive form, no stacked negatives
- Rule 421(d)(2)(iii): "Active voice;" (d)(2)(vi): "No multiple negatives."
- SEC Handbook p. 27 "Write in the 'positive'": "Positive sentences are shorter and easier to understand than their negative counterparts."
- digital.gov /writing/style: "An exception that contains an exception is another form of a double negative."
- **Rule**: 주어가 누구인지 드러나게 쓴다("~로 보인다", "~되어진다" 대신 "회사가 발표했다"). 이중 부정("~하지 않는 것은 아니다")을 쓰지 않는다.
- **Check**: D (이중 부정 패턴 정규식). L (행위 주체가 숨은 문장).

### R9. Descriptive headings, question headings first choice, ≤3 levels (number given)
- Rule 421(b)(2): "Use descriptive headings and subheadings;"
- SEC Handbook p. 15: "Make sure your headings tell the reader what the upcoming sections will cover. Headings like 'general' or 'background' aren't especially helpful."
- digital.gov /design/headings: question headings "are useful if you know what questions your audience will ask"; statement headings are "the next best choice"; "Limit levels to three or fewer".
- PRIIPs Reg Art 8(3) mandates question headings: "What is this product?", "What are the risks and what could I get in return?", "What are the costs?".
- FG22/5 8.13 (Engaging): Behavioural Insights Team found a question-and-answer format "improved consumer understanding by 36%".
- **Rule**: 1층 섹션 제목은 독자가 실제로 묻는 질문형("지금 무슨 일이 있나요?"). "개요", "배경", "Bull 시나리오" 같은 제목은 쓰지 않는다. 제목 단계는 3단계 이하.
- **Check**: D (허용 제목 목록 고정, 제목 깊이).

### R10. Layering: key information up front, detail behind, and the layers must agree
- FG22/5 8.13 (Layering): "key information is provided upfront with cross-references or links to further detail". "When layering, firms should ensure the information they provide is coherent." "providing some, but not all, information upfront on costs or spreading this information across several documents is unlikely to support consumer understanding."
- FG22/5 8.16: a layered approach can help by "explaining key information upfront in a simple way, signposting more detailed information".
- SEC Handbook ch. 3, p. 10: some companies made "basic educational information visually distinctive from the rest of the text so that sophisticated investors can easily recognize and scan it."
- digital.gov /principles/write-for-reader, "Separate audiences": "Mixing material intended for different audiences may confuse readers".
- IOSCO FR05/2019 p. 41: online disclosure allows "the layering and personalization of disclosure so that investors can choose the level of detail they wish to receive".
- **Rule**: 1층(쉬운 글)과 2층(전문가)을 별도 필드로 나눈다. 1층만 읽어도 핵심(무슨 일, 양쪽 논거, 위험, 한계)이 다 있다. 한 주제의 위험을 1층에 일부만 두고 나머지를 2층에 숨기지 않는다. 2층은 1층의 결론을 뒤집지 않는다.
- **Check**: L (1층/2층 모순 판정; 1층에 위험 요지가 있는가). D (1층 필수 섹션 존재).

### R11. Right amount of detail; no information overload
- PRIN 2A.5.7(5) (G): "provide relevant information with an appropriate level of detail, to avoid providing too much information such that it may prevent retail customers from making effective decisions."
- FG22/5 8.13 (Relevant): "Shorter, concise communications are more likely to be read and understood. Lengthy and technical communications can confuse or overwhelm readers."
- PRIIPs Reg Art 6(4): "a short document written in a concise manner and of a maximum of three sides of A4-sized paper"; "(b) focus on the key information that retail investors need; (c) ... in language that is clear, succinct and comprehensible."
- PRIIPs recital (15): "unless the information is short and concise there is a risk that they will not use it."
- digital.gov /principles/short-simple: "Omit information that the audience doesn't need to know."
- **Rule**: 1층 전체 분량 상한과 섹션별 항목 수 상한을 둔다(값은 제안). 근거 없는 주제는 섹션을 만들지 않는다.
- **Check**: D (글자 수, 항목 수, 빈 근거 섹션 금지).

### R12. Shorter is not automatically clearer (counter-rule to R11)
- IOSCO FR05/2019 p. 4: "Shorter does not always mean simpler or better: Even short, one-to-two page disclosures can be complex and confusing for investors."
- IOSCO p. 14: in a lab test, users were "most heavily influenced by a pie chart", while "more critical information on expected return, risk, and time frame seem[ed] to have less influence".
- **Rule**: 분량 검사를 통과해도 이해 검사(R15)를 생략하지 않는다. 그림·표는 위험 정보를 가리지 않게 배치한다.
- **Check**: H/L (이해도 질문).

### R13. No boilerplate disclaimers in the body; state the specific limitation
- PRIN 2A.5.7(4) (G): "avoid unnecessary disclaimers;"
- FG22/5 8.13 (Relevant): "Firms should avoid unnecessary disclaimers. Key information can be overlooked if detail is provided that is unnecessary".
- SEC Handbook p. 22 before/after: "This Summary does not purport to be complete and is qualified in its entirety..." rewritten as "Because this is a summary, it does not contain all the information that may be important to you."
- FG22/5 8.13 (Simple): "risk warnings that clearly describe the risks can help consumers better understand the risks associated with high risk investments."
- **Rule**: 본문에 "투자 판단의 책임은 본인에게" 같은 일반 면책 문구를 반복하지 않는다. 법정·고지 문구는 정해진 한 자리(12번 섹션)에만 둔다. 본문의 한계 표시는 "이 리포트는 X 자료를 보지 못했다"처럼 구체적으로 쓴다.
- **Check**: D (금지 문구 목록, 고지 문구 위치 고정). L (한계 문장이 구체적인가).

### R14. Tables and lists for complex material; graphics must not mislead
- Rule 421(d)(2)(iv): "Tabular presentation or bullet lists for complex material, whenever possible;"
- Rule 421(d)(3): design allowed "so long as the design is not misleading"; "You must draw the graphs and charts to scale."
- PRIN 2A.5.7(3) (G): "make key information prominent and easy to identify, including by means of headings and layout ... tables, bullet points, graphs".
- **Rule**: 숫자 3개 이상 비교는 표로 낸다. 차트는 축을 0에서 시작하지 않을 때 표시하고 비율을 왜곡하지 않는다.
- **Check**: D (본문 한 문단에 수치 3개 이상이면 경고). H (차트 검토).

### R15. Test with real readers using objective comprehension questions
- PRIN 2A.5.10(1) (R): "Where appropriate, a firm must: (a) test communications before communicating them to retail customers; and (b) ... regularly monitor the impact".
- PRIN 2A.5.12 (G) factors include "(1) the purpose of the communication and, in particular, if it is designed to prompt or inform a decision" and "(2) ... it is likely to be more appropriate to test communications that could impact many retail customers".
- FG22/5 8.39: communications may seem understandable but "that may only reflect the views of those involved in the design and sign-off". 8.49: use questions that "elicit accurate measures of understanding in an objective way", e.g. "'what was the cost of the product?'". 8.50: test with "a group of customers that is representative of the intended recipients".
- SEC Handbook ch. 9, p. 57: "No formula takes into account the content of the document being evaluated." "The final test of whether any piece of writing meets its goal of communicating information comes when humans read it." Ch. 10, p. 59: if no budget, "Ask individuals in your office who most closely resemble your investors to read your draft".
- digital.gov /test: paraphrase testing is "best for short web pages, short documents"; "Plan to test at least twice."
- PRIN 2A.5.13(1)(a) (G): adapt communications if there are "areas of common misunderstanding".
- **Rule**: 리포트 양식(템플릿)은 일반인 대표 독자에게 객관식·서술형 이해 질문("오늘 이 종목에 무슨 일이 있었나?", "조심할 이유 하나를 말해 보라")으로 최소 2회 시험한다. 모델 평가자는 같은 질문을 리포트마다 자동으로 묻는 대리 검사로 쓰되, 사람 시험을 대체하지 않는다. 가독성 공식 점수만으로 통과시키지 않는다.
- **Check**: H (양식 단위, 출시 전과 변경 시). L (리포트 단위 대리 이해 질문).

### R16. Write for the least sophisticated reader in the target group
- SEC Handbook ch. 3, p. 10: "your least sophisticated investors have the greatest need for a disclosure document they can understand."
- PRIN 2A.5.8 (R): firms "must tailor communications ... taking into account: (1) the characteristics of retail customers, including any characteristics of vulnerability; (2) the complexity of the product".
- FG22/5 8.34: "one in seven adults have literacy skills at or below those expected of a nine- to 11-year-old"; 8.35: GDS writes "for a nine-year-old reading age" (cited as consistent; a UK English benchmark, not a Korean one).
- **Rule**: 1층의 기준 독자는 "주식 용어를 모르는 성인"이다. 숫자에는 단위와 기준(전일 대비, KST 시각)을 붙여 계산 없이 읽히게 한다.
- **Check**: L (기준 독자 페르소나로 막히는 문장 표시). H.

### R17. Information must be fair, clear and not misleading, and support a decision without making it
- PRIN 2A.5.3(1) (R): communications must "(a) meet the information needs of retail customers; (b) are likely to be understood by retail customers; and (c) equip retail customers to make decisions that are effective, timely and properly informed." 2A.5.3(2): "clear, fair and not misleading."
- PRIIPs Reg Art 6(1): "accurate, fair, clear and not misleading." Art 6(2): "clearly separate from marketing materials."
- Delegated Reg 2017/653 Annex V Part 1 point 1: performance scenarios "fair, accurate, clear and not misleading, and that is likely to be understood by the average retail investor."
- PRIN 2A.5.8(4): tailoring considers "the role of the firm, including whether the firm is providing regulated advice or information only."
- **Rule**: 리포트는 정보 제공이고 권유가 아님을 한 자리에 밝힌다. 판촉 문구(“놓치지 마세요”, “지금이 기회”)를 쓰지 않는다. 좋은 점과 조심할 점을 같은 비중으로 쓴다.
- **Check**: D (판촉·권유 금지어). L (균형, 오도 여부).

### R18. Short, slot-bounded plain-language explanations for risk (number given, EU)
- Delegated Reg 2017/653 Annex III point 7, Element B: "insert a brief explanation of the classification of the product with a maximum of 300 characters in plain language"; Element E: "Other risks materially relevant to the PRIIP not included in the summary risk indicator to be explained with a maximum of 200 characters".
- Delegated Reg Art 2(2): objectives "summarised in a brief, clear and easily understandable manner".
- **Rule**: "얼마나 출렁이나요?" 같은 위험 칸은 칸마다 글자 수 상한을 둔다. 한국어 상한 값은 제안(영어 300자 ≠ 한국어 300자).
- **Check**: D.

### R19. Timing: information arrives when the reader can still act on it
- PRIN 2A.5.5 (R): communicate "in good time for retail customers to make effective decisions".
- FG22/5 8.13 (Well timed): "at appropriate touch points ... giving them an appropriate opportunity to take in the information".
- **Rule**: 머리에 데이터 기준 시각(KST)과 작성 시각을 둔다. 오래된 자료는 날짜를 본문에 밝힌다.
- **Check**: D (시각 필드 필수, 인용 뉴스 날짜와 작성일 차이 표시).

### R20. ISO 24495-1 as the umbrella frame (headings only)
- Source: DIN official TOC preview of ISO 24495-1:2023-06 (E). Principle headings verbatim: "Principle 1: Readers get what they need (relevant)", "Principle 2: Readers can easily find what they need (findable)", "Principle 3: Readers can easily understand what they find (understandable)", "Principle 4: Readers can easily use the information (usable)".
- Guideline headings that map to rules above: 5.1.2 "Identify the readers" (R16), 5.1.6 "Select content that readers need" (R11), 5.2.4 "Use headings to help readers predict what comes next" (R9), 5.2.5 "Keep supplementary information separate" (R10), 5.3.2 "Choose familiar words" (R4), 5.3.3 "Write clear sentences" / 5.3.4 "Write concise sentences" (R2), 5.3.5 "Write clear and concise paragraphs" (R3), 5.3.7 "Project a respectful tone", 5.3.8 "Ensure that the document is cohesive" (R7), 5.4.3 "Evaluate the document further with readers" (R15). Annex B is a "Sample checklist".
- Body text not read: 403 at iso.org. Any numeric content is **unverified (memory)**.
- **Use**: organize the editor's rubric under these four headings so each check maps to an ISO principle.

## 3. What this does not settle
- Korean sentence, paragraph and slot limits. No source gives them; the project must propose values and test them (R15).
- Whether two layers read better for this app's readers. IOSCO p. 41 and SEC p. 10 support the idea; neither tested a Korean stock report.
- PRIIPs Delegated Reg consolidated text after 2021 amendments; the ISO body text; the FCA HTML Handbook page (used the FCA's PDF sourcebook instead).
- These are foreign regimes. They are style evidence, not Korean legal obligations.
