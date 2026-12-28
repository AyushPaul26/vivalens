# Interview QA Lab — technical note (Dec 28, 2026)
This extension is independent new work in a derivative of SpeakTrace, not a claim that the entire project is new. See README provenance.

## Question
How does changing turn-end policy trade interruptions against response wait? Can feedback claims be traced to quoted words?

## Method
The fixed policy replies after 450 ms silence. The adaptive policy uses observed transcript-tail cues: sentence punctuation is 350 ms, unfinished connective phrases 1000 ms, otherwise 750 ms. It has no access to future transcript text or completed-turn labels. Neither policy is an LLM or real VAD. The 404 deterministic synthetic scenarios vary utterance durations, pause lengths, partial cues and terminal phrases; 384 midturn pauses and 20 completed turns. The final end timestamp is withheld from policies and used only by evaluation. Report premature reply count, missing the 800 ms deadline, median and nearest-rank p95 on non-premature observed replies. Compare latency only alongside interruption count (selection effects).

Literal quotation matching normalizes Unicode case and punctuation and checks contiguous whole tokens; it does not establish semantic entailment, truth or candidate competence. The JSON audit accepts independent final-end timestamps and actual logged reply times; it does not access interviews or providers.

## Repro
Run the commands in README. Generated results: reports/interview-lab-simulation.json. Tests cover timing boundaries, invalid input, empty evidence and known cases. For actual evaluation, record consenting speakers, split by speaker before tuning, obtain independent turn-end/evidence labels, capture actual audio start times, compare against live baseline and report p50/p95, missed endings, premature interruptions, review agreement and actual model usage/cost. No current human or live model performance claim.

## Privacy and ethics
The new lab is offline and does not upload or save candidate audio. The inherited SpeakTrace studio has separate local and hosted privacy policies, described in README. Never infer candidate competence from fluency, accent, pauses, energy or this dashboard; use human review. Synthetic examples are not participants. No hiring decision or rankings.

## Credits
Original SpeakTrace code/history and third-party notices are preserved. Codex/ChatGPT helped design, implement and test this extension; Ayush must independently review and understand the work. No claim of organizer approval or submission.
