# English Learning AI — Implementation Roadmap

Updated: 2026-12-04

## Safety boundary

- This work is isolated to `Longmmo95/English-Learning-AI`.
- Work branch: `feature/pronunciada-integration`.
- Do not edit, delete, deploy, or overwrite `https://sansalecunglong.github.io/hoc-tieng-anh/`.
- Do not push to or merge into `main`; do not merge PR #1.
- Do not publish a new GitHub Pages build without explicit owner approval.
- No paid APIs, paid hosting, paid model endpoints, secrets, or tokens in source control.
- Every milestone must have a test result and a short evidence-based report before proceeding.

## Baseline inspected

Repository state at start:
- Existing A1 frontend: 12 topics, 114 vocabulary items, 60 example phrases, 12 grammar practice items.
- Existing browser features: dashboard, lesson path, vocabulary with IPA and browser TTS, listening comprehension, flashcards, speaking capture, review, local progress and JSON backup/merge.
- Existing backend: FastAPI lesson endpoints, legacy OpenPronounce 0.4.0 adapter and integrated Pronunciada 1.1.7 precise adapter on the active feature branch.
- Latest feature CI #192 on `5084ebcbd301d69e2ada53133608583bdbd7b150` passed all five jobs: backend 46 passed in 0.41s, frontend syntax/integration and Node tests, Hugging Face adapter checks, Docker build/health HTTP 200, and Pronunciada 1.1.7 CPU Q4 inference through FastAPI using an M4A eSpeak fixture (six aligned words, 21 phoneme probabilities).
- The smoke inference verifies the library/model execution path only; it is not accuracy validation on Vietnamese learner recordings.
- Browser recording now selects a supported MIME type (WebM/Opus, MP4/M4A, OGG), maps it to a backend-supported filename extension, and rejects unknown formats. Six Node unit tests cover Safari-like MP4 selection and extension mapping; actual iPhone Safari E2E remains outstanding.
- The manual Pages workflow now copies and verifies `audio-recording.js`; this change does not run or authorize a public deployment.
- The smoke test verifies that the model loads and runs, not that it scores Vietnamese learner speech accurately. The API adapter is connected on this feature branch, but public backend deployment and real learner-accent validation remain outstanding.
- PR #1 remains open/draft and still targets `feature/interactive-flashcards` at `b8e14d607335da8c3e46a8e7b2db88c8a9ec171f`. The active work branch `feature/pronunciada-integration` contains additional commits relative to the PR head; see [GitHub Compare](https://github.com/Longmmo95/English-Learning-AI/compare/feature/interactive-flashcards...feature/pronunciada-integration). Do not rebase, retarget or merge automatically.

## Milestones

### M0 — Safety and baseline audit (complete)
- Record repository state, existing features, CI evidence and non-negotiable safety rules.
- Add CI trigger for this isolated work branch.
- No production deployment and no change to the legacy site.

### M1 — Pronunciation engine integration (implemented; learner validation outstanding)
- Add Pronunciada 1.1.7 as an optional backend engine, without silently replacing the existing OpenPronounce adapter.
- Convert supported uploads to a bounded mono 16 kHz WAV before inference; retain file-size and duration preflight checks.
- Return honest, schema-versioned sentence, word and phoneme probabilities, plus audio-quality warnings.
- Never fabricate a score when model weights or inference are unavailable.
- Add unit tests for result validation, malformed output, file cleanup, timeouts, and API response shape.
- Keep the existing browser speech-recognition comparison as a clearly labelled fallback, not AI pronunciation scoring.

### M2 — Learner-facing pronunciation coaching (implemented on feature branch; device E2E outstanding)
- Display sentence and per-word probabilities, phoneme details and timestamps only when returned by the engine.
- Explain that probabilities are estimates, not exam grades.
- Add repeat-practice flow for low-confidence words and accessible controls.
- Test desktop/mobile layouts and microphone permission/error states.
- Keep browser MediaRecorder MIME selection and upload extension aligned across WebM/Opus, MP4/M4A and OGG; unit tests pass, but confirm real microphone capture and upload on Safari iPhone.

Implemented on 2026-11-29: the UI labels outputs as model probabilities, shows valid word/phoneme timestamps, and replays each word's segment from the original local recording. No per-word threshold is presented as a pass/fail grade; learner-specific thresholds remain deferred until real Vietnamese-accent recordings are evaluated.

### M3 — Learning quality and spaced repetition
- Validate every lesson's word/phrase/grammar counts and answer keys.
- Add deterministic content tests for duplicates, missing translations, IPA fields and distractor correctness.
- Introduce local spaced-repetition scheduling with transparent review intervals and export/import compatibility.
- Preserve existing local progress and backup schema through versioned migrations.

### M4 — Nini guided tutor and speaking practice
- Build a beginner-friendly Vietnamese-guided tutor flow from the actual lesson content.
- Start with deterministic, offline-safe practice and correction; do not call a fixed-script feature a generative AI model.
- Any optional local model or third-party service must be opt-in, documented, and free to run; no paid API dependency.

### M5 — Accessibility, PWA and release readiness
- Add real browser-level tests for core flows and mobile viewports.
- Verify keyboard navigation, labels, focus states, contrast, offline update behavior and backup/restore.
- Produce a release checklist and preview evidence.
- Publish only after explicit approval; never alter the legacy site.

## Acceptance criteria

A milestone is complete only when:
1. The feature branch contains the reviewed changes.
2. Relevant automated tests pass.
3. The app's user-facing wording matches the real capability (especially speech recognition vs acoustic pronunciation scoring).
4. No secrets or paid dependencies are introduced.
5. The legacy site and `main` remain untouched.
6. The report lists commit, test run, known limitations and next step.

## Known constraints

- GitHub Pages serves static frontend assets; it cannot host the Python inference API.
- Real microphone upload to the API requires an independently hosted HTTPS backend. A free local CPU deployment is possible for personal use, but public always-on hosting is not assumed to be free or available.
- Pronunciada's own upstream benchmarks do not guarantee equivalent accuracy for every Vietnamese learner. Test with real learner recordings before describing it as reliable for this audience.
- Pronunciada includes third-party model/data licensing obligations; retain upstream attribution and review its NOTICE/licensing files before redistribution.


## Delivery update — 2026-11-29

Implemented on `feature/pronunciada-integration`:
- Added an isolated Pronunciada 1.1.1 adapter and separate `/precise-status` + `/analyze-precise` endpoints; the OpenPronounce endpoint remains available.
- Added CPU INT8 scoring, 16 kHz mono WAV normalization, upload/duration checks, temporary-file cleanup, serialized inference and strict probability validation.
- Connected the speaking UI to the precise endpoint and added sentence, word and phoneme probabilities.
- Updated learner-facing labels to say model probability rather than word accuracy; added full-recording playback and per-word audio segment replay when timestamps are returned.
- Added API contract tests, CI assertions, setup documentation and third-party notices.
- Latest feature CI #183 passed all five jobs, including the CPU model smoke test and Docker health check. No Pages deployment, main-branch change, PR merge or legacy-site modification was made.

Still required before M1 is complete:
- The learner-facing playback/documentation code update is covered by CI #183; all five jobs passed.
- Test actual recorded speech (not only eSpeak synthetic audio), including quiet, noisy, clipped and Vietnamese-accented learner samples.
- Verify backend CORS/HTTPS and model cache on the target host; no public backend is deployed.
- Confirm the UI end-to-end against a running backend and real microphone permissions, including Safari on iPhone.


## Delivery update — 2026-12-01

- Audited the active branch head 4e0405c5ae534ef5a9285fd61ac2e2c87d543ae5, PR #1 and the latest 100 Actions runs; also inspected the older page containing the remaining historical failures. Latest run before this change was #187 (5/5 jobs successful).
- Read detailed logs for every failed job returned by the two Actions pages. Failures #122–#125 were the same obsolete service-worker assertion; #23 expected a word granularity from the unavailable legacy engine; #65 was a Python syntax error (},,); #144 returned no jobs, so no root cause can be established from logs.
- Hardened backend URL validation: public endpoints require HTTPS; HTTP is limited to explicit loopback hosts; unsupported protocols, embedded credentials, query strings and fragments are rejected.
- Added focused Node tests for secure URL normalization and rejection cases, and a CI integration assertion that the app uses the validator.
- Corrected pronunciation documentation so it distinguishes the integrated Pronunciada precise endpoint from the retained legacy OpenPronounce endpoint. Actual iPhone Safari E2E, Vietnamese-accent learner validation and public HTTPS backend deployment remain outstanding.
- No Pages deployment, main-branch update, PR merge or legacy-site change.


## Delivery update — 2026-12-02

- Re-audited repository metadata, all three branches, PR #1, the active branch tree, recent commits and Actions run #192. Active branch head is `feature/pronunciada-integration` at `5084ebcbd301d69e2ada53133608583bdbd7b150`; `main` remains `9f8314eb5a53686c79d15569b570f2acc35d4585`; PR #1 remains open/draft on the older `feature/interactive-flashcards` head. No rebase, PR retarget, merge or deployment was performed.
- The three latest pronunciation commits moved the adapter to supported Q4 precision, enabled Pronunciada's `careful` sound-feedback mode and added confidence gates. Replacement-sound labels are only surfaced at confidence >= 0.80; articulatory hints require >= 0.90; poor-audio retry recommendations suppress displayed sentence/word probabilities.
- Expanded the Vietnamese coaching dictionary to cover standard IPA place and manner categories (for example dental/alveolar/velar and fricative/approximant) and added Node tests for these hints plus vowel backness correction direction. This improves the wording of high-confidence advice; it does not change the model's acoustic probabilities.
- CI #192 passed all five jobs. Backend: 46 passed in 0.41s. The CPU smoke job uploaded a synthetic eSpeak M4A through FastAPI and verified HTTP 200, six aligned words, 21 phoneme probabilities and careful feedback. Docker health returned HTTP 200.
- Corrected README, engine guide and third-party notices to match the pinned `pronunciada==1.1.7`, Q4 precision, current model size and current SPDX expression. Added a Vietnamese-learner evaluation protocol.
- The smoke fixture is synthetic speech. No consented Vietnamese learner recordings with independent human labels have been evaluated; therefore no claim of Vietnamese-accent accuracy or pass/fail threshold is justified. Real iPhone microphone E2E, desktop/mobile visual viewport checks, and public HTTPS backend deployment remain outstanding.
- No Pages deployment, no `main` update, no PR merge, no new paid service and no modification to the legacy website.


## Audit update — 03/12/2026

- Re-read repository metadata, branch refs, feature tree, PR #1, recent commits and the latest 100-run Actions listing. The active branch HEAD is `df53e26a7748d826c02765bbebef3dee5d3fe4b8`; `main` remains `9f8314eb5a53686c79d15569b570f2acc35d4585`. PR #1 remains open and targets the separate `feature/interactive-flashcards` branch; no PR retarget, rebase, merge or deployment was performed.
- Latest feature workflow run #202 on `df53e26a` completed successfully with all five jobs: Backend API tests, Docker build/API health smoke test, Frontend syntax/integration, Pronunciada CPU word-level inference and Hugging Face Gradio adapter syntax.
- Investigated the intervening failed run #190 from its job log. The Pronunciada smoke step generated a 2.736-second M4A fixture successfully, but the FastAPI endpoint returned HTTP 503 with the explicit detail that the Pronunciada model could not be loaded and to check first-run connectivity, disk space and RAM. This identifies model-loading failure as the immediate cause; it does not establish which resource or network condition caused it. Subsequent runs #191 and #192 succeeded, and latest #202 is also green, so the failure did not persist in the latest verified run.
- The latest 100-run Actions page contains 231 total runs; the 15 most recent feature runs were reviewed. Several rapid intermediate commits (#193–#201) were cancelled by concurrency while newer commits superseded them; they are not treated as failed tests. No failed jobs were present in run #202.
- The pronunciation evaluation document remains explicit that Vietnamese learner recordings have not been independently labelled/evaluated. Real iPhone microphone E2E, viewport/device testing and public HTTPS backend deployment remain outstanding.
- No code or Pages workflow was deployed. No change was made to `main`, PR #1, or the legacy website.


## Audit update — 04/12/2026

- Re-checked repository permissions and default branch, both feature branches, active branch ref and commit, recursive source tree, PR #1 and the latest Actions runs for the active work branch. The active work branch remains `feature/pronunciada-integration` at `bdade90b57075dae02a337427e996bc5d3531024`; the latest commit updates this roadmap only. The earlier 03/12 audit entry recorded its pre-update head `df53e26a7748d826c02765bbebef3dee5d3fe4b8`; that value is historical, not the current head.
- Latest active-branch workflow is CI #204 (run ID `47022581859`) on `bdade90`, completed 03/12/2026 02:50:44 UTC with all five jobs successful: Backend API tests, Docker build/API health, Frontend syntax/integration, Pronunciada CPU word-level inference smoke test, and Hugging Face Gradio adapter syntax. The Pronunciada CPU job generated eSpeak audio, downloaded the pinned model and completed real CPU inference; earlier run #192 also exercised M4A upload through FastAPI with six aligned words and 21 phoneme probabilities.
- Reviewed the latest 20 runs filtered to the active branch. Rapid intermediate runs #193–#201 were cancelled as newer commits superseded them; they are not test failures. The only failure in that recent page was #190 (run ID `46807057030`): backend, Gradio, Docker and frontend jobs passed; the Pronunciada job failed in its FastAPI smoke step with HTTP 503 because the model could not be loaded. Its log explicitly suggests first-run connectivity, disk space or RAM, but does not distinguish which condition caused it. Subsequent #191, #192 and #202 passed, and #204 is green; no retry or speculative source change is warranted.
- PR #1 remains open/draft and targets `feature/interactive-flashcards` at `b8e14d607335da8c3e46a8e7b2db88c8a9ec171f`, not the active pronunciation branch. It remains unmerged; GitHub reports mergeability false/dirty. `main` remains `9f8314eb5a53686c79d15569b570f2acc35d4585`. No rebase, retarget, merge, Pages deployment, permission/configuration change or legacy-site operation was performed.
- The recursive active-branch tree confirms the Pronunciada adapter, API tests, audio-recording module, responsive frontend, service worker, pronunciation evaluation protocol and third-party notices are present. Remaining release blockers are unchanged: actual iPhone Safari microphone E2E, real Vietnamese-accent learner validation with consent and independent labels, and a separately hosted HTTPS API. The synthetic CI smoke test verifies model execution, not learner accuracy.
