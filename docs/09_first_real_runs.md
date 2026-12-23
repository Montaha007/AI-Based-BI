# First runs with a real model (22 December 2026, invented data)

PC: 8 GB of RAM, processor only. Models: `qwen2.5-coder:3b` (all agents), `llama3.2:3b` (evaluator).
These are results on INVENTED data. Replace them with your own runs on the pseudonymised real data.

## Evaluation: 14 questions, same ready-made Gold, same answer key

| Question | Prompt v1 | Prompt v2 (kept) | Prompt v3 (not kept) |
|---|---|---|---|
| N1 candidates | correct | correct | correct |
| N2 average by region | correct | correct | correct |
| N3 schools below 85% | wrong | wrong | wrong |
| D1 school vs national | correct | correct | correct |
| D2 weakest competency | wrong | correct | correct |
| D3 school vs same type | wrong | partial | wrong |
| E1 three hardest tasks | wrong | wrong | wrong |
| E2 average by competency | correct | correct | correct |
| E3 average by sub-competency | partial | wrong | partial |
| T1 good / bad in 2017 | partial | partial | wrong |
| T2 score by connectivity | wrong | correct | wrong |
| T3 worst governorate | wrong | wrong | wrong |
| R1, R2 refusals | correct, correct | correct, correct | correct, correct |
| **Correct / partial / wrong** | **6 / 2 / 6** | **8 / 2 / 4** | **7 / 1 / 6** |

To say honestly in the report:
- The answer key for D1 and D2 was corrected after the first runs: it asked for a column the question did not ask
  for. All three rounds are graded with the corrected key.
- The prompts were improved by looking at the errors on these same questions, so the scores are a little optimistic.
- R1 and R2 are refused by code before the model is called. They do not measure the model.
- v3 also ran with other retry settings, so v2 and v3 do not differ by the prompt only. One run each: a
  difference of one question is not proof.

## Who wrote what in the agent chain (up to the imputation pause)

| Step | Prompt v1 | Prompt v2 | Prompt v3 (quality only) |
|---|---|---|---|
| Ingestion, 3 mappings | 3 by the model (1 after a retry) | 3 by the model | 3 by the model (v2 prompt) |
| Quality, 3 Silver tables | 0 by the model, 3 from the reference | 0 by the model, 3 from the reference | 1 by the model (competence), 2 from the reference |
| Imputation plan | model | model | model |

## Mistakes the model made (reflection questions, Activity 2)
1. **Inverted filter.** Asked to remove the ids damaged by Excel, it wrote `upper(id_candidat) LIKE '%E+%'` and so
   kept only the damaged ones: 0 rows. The row-count check rejected it.
2. **Dropped the missing values** it was told to keep: `WHERE connexion IS NOT NULL` left 17 rows out of 60.
3. **Columns of another table**, for example `score_task` in the competence table.
4. **Repeated the same wrong answer** after an error message, because temperature 0 always gives the same text.
   Retries now use a higher temperature.
5. **Wrong grain (N3).** It compared each team with the threshold instead of the average of each school.
6. **A claim without data (D3).** Its sentence said the school was above the schools of its type, but its query never
   computed that average. The number check cannot catch this: read the sentences too.

## Lesson
A small model is good at mapping columns and simple averages, weak on several conditions at once. The chain stays
correct because code checks each proposal and a hand-written reference exists. A bigger model (7B) needs a PC with
more memory or a working graphics card.
