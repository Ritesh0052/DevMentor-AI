# Stage 4.3.2 pilot recovery

Base 7cd45df. Audit complete. Focused baseline 59 passed. No live requests yet. Next author and check 50 questions, integrate private snapshots, scoring, UI and coverage, then benchmark and document. No Stage 5 or push.

At c189f54 drafted 50 entries in backend/questions.json, validated in bank.py. Reviewed assumptions, answer elements, misconception contrasts, alternatives, optional scope and levels against the prompts. AI-assisted author review, no independent human grading. test_bank 8 passed including trusted heap, bounds, SQL, list and DP examples. 50 eligible under pilot policy. Next implement evidence grading, privacy and adaptive session integration. Zero live calls.

At c7b9f3e implemented bank selection, Studio integration, state-to-score mapping and exploratory separation. 81 focused tests passed before final trace tightening. Annotated input replay 40/40 B and 10/10 H with supplied evidence states, not inference accuracy. New U1-U4 from last stage are now known cases. Held-out H01-H10 in structured-hold.json are separate from earlier H identifiers.

Frozen pre-inference plan in scripts/pilot.py. Fast B27 heap, B28 red-black, B29 insertion, B30 graph, B31 join, B32 slice, B02 lower, B03 pack, B04 hash, B05 queue, B01 FIFO, B19 partial index, B10 mixed drift, exploratory SECURITY-05, then H01 H02 H03 H04. Advanced B27 B03 B10 and exploratory project. Ollama B01 B33. Exactly 22 structured and two exploratory planned. Maximum 28 + 8 + 4 = 40 slots. No supplementary calls. One regeneration per case at most. Stop before exceeding a model ceiling, record untouched cases as blocked. Space hosted starts 23 seconds apart per model, halt batch on rate guidance. No replacing failures, tuning to H cases or successful reruns. No live slots used yet.

At 64c8a02 integrated setup, feedback, performance and report labels in frontend. Edge four workflows passed with isolated or mocked data. Original matrix completed 24/24 with 21 Fast, 5 Advanced and 2 local slots. B19 is partial list slicing (the pre-run label "index" was inaccurate, ID and input unchanged). Fast graph and slice failed with invalid quality labels. Advanced bounds fault, profile omission and local reverse FIFO false credit observed. H04 partial incorrectly credited. Full suite initially failed seven older Studio paths due to absent disposition. Restored optional handling, then 364 passed at 91%. Added quality conflict guard and tightened enum, bounds, reverse order and profile checks. No tuning against H answers.

Reserve only four more Fast slots for B30/B32 confirmation after the schema correction, separate exclusive log, unchanged inputs, no new cases. Maximum 32/40 overall including 25/28 Fast. Keep all original results. Next verify final regressions, then document unmet grounding and reliability gates.

a60115f saved UI and browser work. e1166a8 saved the post-matrix checks. Confirmations used three Fast slots, bringing total to 31/40. Graph corrected, slice had a false second fault. Added shared-excerpt conflict handling and a regression, verified offline only. No more inference planned. Final 33 structured, 366 backend at 91%, 20 UI, lint, type and build checks complete. Grounding and calibration still fail. See STAGE_4_3_2_VERIFICATION.md for evidence. Documentation checkpoint follows. Do not repeat the matrix or start Stage 5.

## Stage 4.3.2

d1f5188 contains the last offline scoring guard. Final documentation includes question maintenance, scoring, all original and confirmation results, limitations and acceptance hold. Use git log -1 -- docs/STAGE_4_3_2_VERIFICATION.md for the documentation revision. Local checkpoints only.
