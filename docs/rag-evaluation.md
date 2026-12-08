# RAG Evaluation — Ranking and Answer Quality

## Why do we need this?

A RAG system has two separate jobs:

1. **Retrieve the right information** from the knowledge base.
2. **Generate a good answer** using that information.

These jobs can fail independently.

For example, CampusIQ might retrieve the correct paragraph about attendance but still generate an answer containing an unsupported percentage.

That means retrieval worked, but generation did not.

We must evaluate both stages separately instead of judging the entire system only by whether its final answer looks correct.

---

## 1. Evaluating retrieval ranking: nDCG

Before understanding nDCG, remember what the other retrieval metrics measure:

| Metric       | What it tells us                                                     | Easy way to remember                           |
| ------------ | -------------------------------------------------------------------- | ---------------------------------------------- |
| Precision\@K | How many retrieved chunks are relevant?                              | Of what I found, how much was useful?          |
| Recall\@K    | How many of all relevant chunks did I retrieve?                      | Of what I needed, how much did I find?         |
| MRR          | How early does the first relevant result appear?                     | How quickly did I find the first useful chunk? |
| nDCG         | How good is the overall ranking, considering relevance and position? | Are the most useful chunks near the top?       |

### What problem does nDCG solve?

Imagine asking CampusIQ:

"What is the minimum attendance required to appear for examinations?"

Two retrieval systems return five chunks each.

- **System A:** The two highly relevant chunks appear at ranks 1 and 2.
- **System B:** The two highly relevant chunks appear at ranks 4 and 5.

Both systems found the relevant information. However, System A ranked it much better.

This matters because the LLM usually receives a limited amount of retrieved context. Important evidence near the top is more likely to be retained when context is limited.

**nDCG (Normalized Discounted Cumulative Gain)** measures the quality of the ranked results by considering:

- Relevance: How useful is each retrieved chunk?
- Position: Where does that chunk appear in the ranked list?

### How does it work?

It has two parts:

**1. DCG — Discounted Cumulative Gain**

DCG assigns a gain to each result based on its relevance. Results appearing lower in the ranking receive a smaller contribution.

One common formula for graded relevance is:

```text
DCG@K = sum((2^relevance_i - 1) / log2(i + 1))
         for i = 1 to K
```

**2. IDCG — Ideal Discounted Cumulative Gain**

IDCG is the DCG score we would get if the same results were arranged in the ideal order, from most relevant to least relevant.

We then normalize:

```text
nDCG@K = DCG@K / IDCG@K
```

### How should we interpret the score?

- A score close to **1** means the ranking is close to ideal.
- A lower score means relevant results are being ranked less effectively.
- The score allows us to compare different retrieval configurations.

Use the same relevance scale and K when comparing systems.

For example, we could label chunks using:

| Relevance label | Meaning            |
| --------------- | ------------------ |
| 0               | Irrelevant         |
| 1               | Partially relevant |
| 2               | Highly relevant    |

These labels are illustrative. We must define the scale consistently for our evaluation dataset.

**Important:** nDCG cannot be calculated meaningfully without relevance labels for the query-result pairs. CampusIQ has not yet been evaluated using nDCG. We first need to create a labeled evaluation set.

---

## 2. Evaluating generated-answer quality

Retrieving the correct chunks does not guarantee a good answer.

The LLM might:

- Add information that is absent from the retrieved context.
- Misinterpret the retrieved information.
- Answer a different question.
- Leave out an important part of the answer.
- Attach an incorrect source citation.

We evaluate the generated answer using five dimensions.

| Dimension                   | What does it check?                                                             | Example failure                                                                            |
| --------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Faithfulness (groundedness) | Are the answer's claims supported by the retrieved context?                     | The LLM adds a claim that the retrieved chunks do not support.                             |
| Correctness                 | Is the answer factually correct against a trusted reference or verified source? | The answer gives an incorrect attendance requirement.                                      |
| Relevance                   | Does the answer address the actual question?                                    | The user asks for attendance requirements, but the answer discusses examination schedules. |
| Completeness                | Does the answer include all information needed to answer the question?          | The question asks for three requirements, but the answer covers only two.                  |
| Citation accuracy           | Does each citation point to the source that supports its associated claim?      | The answer is correct, but the cited page does not support it.                             |

### Faithfulness vs. correctness — don't confuse these

These two terms are related, but they measure different things.

**Case A: Faithful but incorrect**

The retrieved document contains an outdated attendance requirement of 80%.

The LLM accurately repeats 80%.

- Faithfulness: High — the answer follows the retrieved context.
- Correctness: Low — the information is outdated.

**Case B: Correct but unfaithful**

The retrieved document says 75%, but the LLM independently adds an unsupported claim about a special exemption. That extra claim happens to be factually true.

- Correctness: The answer may be factually correct.
- Faithfulness: The additional claim is not supported by the retrieved context.

The distinction matters: a RAG system should not merely produce true-sounding answers. Its answers should be supported by the evidence it uses.

---

## 3. Diagnosing where a RAG system failed

When an answer is wrong, don't immediately change the prompt or the embedding model.

First identify the stage responsible.

| What happened?                                                     | Likely stage to investigate                  |
| ------------------------------------------------------------------ | -------------------------------------------- |
| Relevant evidence was never retrieved.                             | Ingestion, chunking, embeddings or retrieval |
| Relevant chunks were retrieved but not included in the prompt.     | Context selection and prompt construction    |
| Evidence was included, but the LLM added unsupported claims.       | Generation and faithfulness                  |
| The LLM accurately followed incorrect or outdated source material. | Source quality and factual correctness       |
| The answer is supported, but the citation is wrong.                | Metadata and citation mapping                |

### Example: diagnosing a CampusIQ answer

Suppose the question is:

"What is the minimum attendance requirement for examinations?"

The system retrieves the correct attendance paragraph, but the LLM answers 80% instead of 75%.

We should inspect:

1. Did retrieval return the correct chunk?
2. Was that chunk included in the actual prompt?
3. What exact text was sent to Groq?
4. Did the LLM misunderstand the context or introduce an unsupported claim?

This tells us whether the problem is retrieval, context construction or generation.

**The key idea:** Fix the stage that failed. Do not change unrelated parts of the pipeline.

---

## 4. Applying these evaluations to CampusIQ

For each evaluation question, save the following information:

### Retrieval records

- The question.
- The reference answer.
- The source chunks that are relevant.
- Relevance labels for those chunks.
- The chunks actually retrieved.
- Their retrieval ranks and cosine distances.

### Generation records

- The exact context passed to the LLM.
- The generated answer.
- Its source citations, when provided.
- Whether the answer abstained when evidence was insufficient.

### Answer-quality review

Review each generated answer separately for:

- Faithfulness
- Correctness
- Relevance
- Completeness
- Citation accuracy

Start with manual evaluation on a small set of questions.

Record why an answer failed instead of assigning one vague overall quality score.

Once the evaluation criteria are stable, we can explore automated evaluation.

---

## 5. Current CampusIQ status

**What we understand:**

- Precision, Recall, MRR and nDCG measure different aspects of retrieval.
- nDCG evaluates the overall ranking using relevance and position.
- Generated answers need separate evaluation from retrieval.
- Faithfulness and correctness are not interchangeable.
- Failures should be traced to the stage that caused them.

**What we have not measured yet:**

- CampusIQ's nDCG score.
- Its performance across a labeled evaluation set.
- Numeric faithfulness or correctness scores.
- Citation accuracy across a representative set of answers.

Our existing `rag-failures.md` contains an observation where the LLM expanded beyond the retrieved evidence in the paraphrased deadlock experiment.

This suggests a possible faithfulness issue. However, we have not performed claim-by-claim evaluation, so we should not assign it a score.

### Next practical step

Create a labeled evaluation set, run the same questions through CampusIQ, record retrieval results and generated answers, and review the failures.

That will turn these concepts into actual measurements rather than theoretical knowledge.

---

## Quick revision

| Question                                          | Meaning                                                   |
| ------------------------------------------------- | --------------------------------------------------------- |
| What does Precision measure?                      | How much of the retrieved information is relevant?        |
| What does Recall measure?                         | How much of the relevant information was retrieved?       |
| What does MRR measure?                            | The position of the first relevant result.                |
| What does nDCG measure?                           | The quality of the entire ranked list.                    |
| What does faithfulness measure?                   | Whether answer claims are supported by retrieved context. |
| What does correctness measure?                    | Whether the answer is factually correct.                  |
| Why evaluate retrieval and generation separately? | One can work correctly while the other fails.             |
| What should we do when an answer is wrong?        | Identify the failing stage before changing the system.    |
