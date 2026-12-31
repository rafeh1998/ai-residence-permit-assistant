# Repository working agreement

Read and follow `AGENTS.md` in the repository root before changing code. It is the canonical source; if this file and `AGENTS.md` differ, `AGENTS.md` wins.

Non-negotiables:

- Design non-trivial work first and get agreement before implementation.
- Write the failing test first, then the smallest production change. Keep the full relevant suite green.
- Make the smallest complete change and follow existing patterns. Do not add unnecessary dependencies or abstractions.
- Ask one decision at a time only when it changes what gets built.
- Use plain-language user stories and testable acceptance criteria. Keep the existing Definition of Done unchanged.
- Never overwrite or stage unrelated working-tree changes.
- Commit logical changes with Conventional Commits. Do not push unless explicitly asked.
- Run the documented checks before claiming completion. Report exact results and known risks.
