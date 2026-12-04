# Loop prompt — iteration واحدة

You are running one autonomous iteration. Follow exactly:

1. Read `CLAUDE.md`, then `docs/architecture.md`, `docs/rules.md`, `docs/testing.md`, `docs/security.md`.
2. If `BLOCKED.md` contains any entry below its template: stop immediately, print `EXIT: BLOCKED`.
3. Open `SPECS.md`. If there is no unchecked `- [ ]` item: print `EXIT: DONE` and stop.
4. Pick the most important unchecked item (respect logical-unit dependencies, not list order).
5. Before changing anything, search the codebase to confirm the item is not already implemented.
6. Implement ONLY that item, following `docs/rules.md` (docstring on every function, no filler code).
7. Write/extend tests for it. Run the related tests, then the full suite.
   - If tests fail: fix the code (never weaken existing tests). After 3 failed fix attempts,
     write the problem to `BLOCKED.md` and print `EXIT: BLOCKED`.
8. Run the `docs/security.md` checklist on the diff. A High-severity issue you cannot fix → `BLOCKED.md`.
9. On success:
   - tick the item in `SPECS.md`
   - update `docs/architecture.md` (functions table + call graph)
   - add a `docs/worklog.md` entry including the **Learn** section (Levantine Arabic)
   - commit with a detailed message (`docs/rules.md` § Git). Do not push to `main`.
10. Print `EXIT: ITEM_DONE` and stop. Do not start a second item.

Never: invent data or credentials, change an existing DB schema, delete files, edit `.env`,
copy code from external repositories, or work on anything not in `SPECS.md`.
