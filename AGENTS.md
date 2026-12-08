# Repository instructions for AI assistants

## Source of truth

Follow `docs/DECISIONS.md` and the accepted ADRs. `docs/PROJECT_PLAN.md` is the consolidated roadmap. Do not silently change accepted decisions; surface conflicts and ask the project owner. Keep ACCEPTED, PROPOSED, OPEN, POSTPONED, and NON-GOAL decisions distinct.

## Scope and safety

- Work only on the explicitly requested task and its stated files.
- Inspect relevant files before editing and report changed files and actual verification results.
- Do not introduce dependencies without a stated reason and approval.
- Do not add future-milestone code or files prematurely.
- Never delete or overwrite datasets, bundles, runs, migrations, or user work without explicit approval.
- Never commit or push; the developer handles Git publication.
- Do not claim a command, test, or feature succeeded unless it was actually run or verified.

## Task format and lifecycle

Every implementation or research task must use the six-part format in [`.github/ISSUE_TEMPLATE/task.md`](.github/ISSUE_TEMPLATE/task.md): **Objective**, **Context**, **Exact scope**, **Expected output**, **Acceptance criteria**, and **Verification steps**.

Follow the project lifecycle:

1. The coordinator prepares the task issue.
2. The project owner approves its scope before implementation. Decision-affecting work may receive an independent review first.
3. An assistant implements one scoped task on a dedicated branch and reports changed files, commands and results, a diff summary, and open questions.
4. The developer runs the verification steps and reviews the diff.
5. The coordinator reviews the result against the acceptance criteria and architecture.
6. The developer owns commits, pushes, PRs, merges after CI passes, and closing issues. AI assistants must not perform those Git publication actions.
7. Any decision change must update `docs/DECISIONS.md` and, when architectural, its ADR in the same PR.

Before closing a milestone, an independent Claude review checks the acceptance criteria against repository evidence. Keep work to one logical task at a time; do not run parallel feature branches during M1a/M1b.

## Engineering practices

- Keep `insp_core` independent of `insp_experiments` and `insp_service`.
- Keep code, identifiers, technical documentation, and commit messages in English. Developer-facing explanations in chat should be in Turkish unless the task asks for another language.
- Make the smallest complete change, include tests for behavior changes, and do not weaken tests to pass.
- Use the task's acceptance criteria and exact verification commands as the completion gate.

## Phase boundaries

Phase 0 is a repository foundation only: no ML, API, database, frontend, dataset, or application functionality. Consult the project plan before beginning later milestones. Proposed decisions such as `[D13]` and `[D14]` remain proposed until explicitly accepted and recorded.
