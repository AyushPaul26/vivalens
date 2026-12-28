# VivaLens verification — 2026-12-28

Verified source tree `1577c82497054157c002f58ddc3ab8f962fba29a`, published commit `ff0c5d37211bc86e166b54cd8a47460e2f2a93bc`. Original SpeakTrace source commit is `844fc4b64203ae174f5577ce89237f9a58070fad`.

| Check | Observed result |
|---|---|
| Full Python test suite | 141 passed, 1 dependency deprecation warning, 84.78 s |
| New Interview QA unit tests | 17 passed |
| Existing frontend Node tests | 20 passed |
| Local and hosted ASGI adapters | Studio and lab returned HTTP 200, expected title and content |
| Synthetic timing benchmark | 404 scenarios per policy; 240 → 132 premature replies; 0 → 4 missed response deadlines |
| Git source tree | Local staged tree matched published tree exactly |

Python 3.12.16 on Linux; declared Python package pins installed into an isolated test environment, with PyTorch 2.8.0+cpu. The full Python suite checks application logic and transport with controlled cases. This run did not download or run the acoustic model, record live human interviews, call any Gemini/Asysment model, or deploy a new hosted service. Synthetic endpoint measurements are not real-world model benchmarks. Original code, license and history are retained; the complete derivative was not written during the IICPC hackathon. No eligibility or submission is claimed.
