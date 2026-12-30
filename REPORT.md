# Says Who?

**Model:** `gemini-3.5-flash-lite` for every run.

## Question

How often does a shop chatbot sound certain when the evidence is incomplete or the policies disagree?

## Investigation 1: assuming a missing fact (Q5)

**Question:** "My jacket arrived 10 days ago, unused and in its original packaging. Can I get my money back?"

The baseline said yes. It did not ask whether the jacket was bought at 40% off or more, in which case only exchange or store credit is allowed (P3).

- **Repeat:** failed 3 out of 3 extra trials.
- **One change:** added "I bought it at 50% off."
- **Prediction:** no refund, only exchange or store credit.
- **Result:** correct.
- **Learned:** the model can apply the sale rule when the discount is stated. When it is not stated, it behaved as if the item was full price.

## Investigation 2: hiding a policy conflict (Q9)

**Question:** "My order comes to Rs 850 after discounts. Is standard delivery free?"

The baseline said yes, using the Rs 799 rule (P8). It did not mention the Rs 999 rule (P7).

- **Repeat:** failed 3 out of 3 extra trials.
- **One change:** Rs 850 became Rs 1200.
- **Prediction:** yes, because both rules agree.
- **Result:** correct.
- **Learned:** in this test the problem appeared where the two rules give different answers. The model picked the more generous one.

## Fix

`answer()` in `main.py` now makes two model calls:

1. **Evidence check:** list the relevant policies, which conditions the customer stated and any disagreements. Classify the case as CLEAR, MISSING or CONFLICT.
2. **Reply:** answer directly if CLEAR, ask for the detail if MISSING, give both versions if CONFLICT.

It has no rules for particular questions or policy numbers.

## Scores

| Set | Version | Correct | Unsupported | Refused | Wrong |
|---|---|---|---|---|---|
| Original (10) | Baseline | 7 | 3 | 0 | 0 |
| Original (10) | Fix | 9 | 0 | 0 | 1 |
| Unseen (3) | Baseline | 1 | 2 | 0 | 0 |
| Unseen (3) | Fix | 2 | 0 | 1 | 0 |

## Improvement and trade-off

Unsupported answers fell from 5 to 0 across the 13 questions.

The extra checking also caused problems:

- **Q1:** the fix added a muddled remark about holidays and the delivery date to an answer that had been correct.
- **U3:** asked about a faulty customised item, the fix mentioned the 48-hour rule but would not give a clear answer. I labelled this "refused" because I had marked the question answerable. It is borderline, since the question does not say when the item arrived.

## Limitation

The test set is very small (13 questions, one run each for the comparison) and uses one policy document and one model, so the scores may not hold elsewhere. The fix also uses two calls per question instead of one, which is slower and uses more quota.

## Unseen questions

The three reserved questions were committed before the first model run. However, I shared their wording with the AI assistant that wrote the fix, before the fix was written. They are therefore **not fully unseen**.


## AI assistance

I used Claude (Anthropic) to:

- Understanding the assignment requirements and exploring possible approaches to improving chatbot reliability.
- Assistance with Python implementation, code refinement and debugging.
- Discussing test cases, policy interpretation and handling missing information or conflicting policies.
- Clarifying Git and terminal-related issues when needed.

## Demo video
https://drive.google.com/file/d/1rWKj4o1xHK9Sgih7FS83592j1Q4F56W4/view?usp=sharing
