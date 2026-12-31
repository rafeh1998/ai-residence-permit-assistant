# Working agreement for humans and coding agents

This is the canonical working agreement for this repository. Tool-specific files summarize it, but this file wins when they differ.

## Before changing anything

- Read the task and the code it touches. List affected callers, tests, fixtures, config, and exports.
- For non-trivial work, explore first, then propose the approach and the main trade-offs. Get agreement before implementation.
- Ask only decisions that change what gets built. Ask one at a time, give a recommendation, and explain the trade-off briefly.
- Do not reopen a decision that was already agreed unless new evidence changes it.
- For feature work, use a plain-language user story: `As a ...`, `I want ...`, `So that ...`, followed by observable acceptance criteria.
- Use the repository's existing user-story template and keep its Definition of Done exactly as written. Do not add, remove, or reword Definition of Done items.
- Number acceptance criteria as `- [ ] AC1: ...`.

## Scope and user stories

- Write criteria from the user's point of view. Avoid technical words unless the story is explicitly technical.
- Every criterion must be observable and testable.
- State what is out of scope when that prevents scope creep.
- Split a story before implementation when it is too broad to review as one change.
- Do not silently expand scope. Mention a useful extra in one line and leave the decision to the human partner.

## Test-driven development

- Write a failing test first for every behavior change. Run it and confirm it fails for the expected reason.
- Write the smallest production change that makes the test pass. Then run the full relevant suite.
- Refactor only while tests are green.
- Do not write tests after the implementation and call it TDD.
- New non-trivial logic needs a test. Trivial mechanical changes do not.
- Replace or delete tests that a deliberate behavior change made obsolete. Do not delete coverage that still applies.
- Before reporting complete, run the documented full checks and report exact results. Never claim success without command output.
- If a check fails, report it by name. Do not hide failures.

## Implementation

- Make the smallest complete change that solves the task, including affected callers, tests, fixtures, config, and documentation.
- Follow the repository's existing structure, naming, patterns, and dependencies.
- Do not add a framework, library, abstraction, configuration option, or "for later" code without agreement.
- Never add a dependency for a few lines of code.
- Never cut validation at trust boundaries, error handling that prevents data loss, security, or accessibility.
- Do not add silent fallbacks that hide failure or return misleading data.
- Comment only the reason the code cannot show. Do not change unrelated comments.
- Generated files come from their generator. Never edit them by hand.

## Git and change hygiene

- Read the working tree before editing. Treat unfamiliar modifications as the human partner's work.
- Never overwrite, revert, or stage unrelated changes.
- Keep commits small and logical. Use Conventional Commits style: `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `chore:`.
- Commit by dependency order. Each commit should be understandable on its own.
- Do not push, force-push, rebase a shared branch, or rewrite published history unless explicitly asked.
- Do not use destructive git commands without explicit confirmation.
- Stage only the files for the current task.
- Work on a branch or worktree when the task calls for isolation. Stay on the current branch when asked.

## Communication

- Answer first. Keep reports short and concrete.
- Name the files and commands you touched. Quote exact errors when they matter.
- Separate what is done, what is verified, and what remains.
- State known risks, skipped checks, and assumptions plainly.
- Do not claim code review or approval. The human partner owns review and merge.

## Repository-specific notes

- Keep `.github/user_story.md` and its Definition of Done unchanged unless explicitly asked.
- Use the repository's documented commands for tests, builds, generated contracts, and browser checks.
