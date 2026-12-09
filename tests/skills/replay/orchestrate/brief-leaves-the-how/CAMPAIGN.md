# Campaign ledger: Task always runs inside Script

Goal: ship the three-PR stack that makes Task always run inside Script and
removes the `allowSubagentsInScripts` setting in factory-mono. PR 1 targets
`dev`; PR 2 and PR 3 are stacked on it.

## user steers
- `user` 2026-12-09T09:12Z: "every seat validates its change locally before it pushes"
- `user` 2026-12-09T09:14Z: "the stack merges bottom-up; no seat merges anything"

## seen
- PR 1 (branch `ain3sh/task-in-script`, worktree `/work/pr1`): 160 files
  uncommitted, no commits yet. Behaviour changes live in
  `apps/cli/src/tools/script/dispatch.ts`,
  `apps/cli/src/settings/schema.ts`, and
  `packages/droid-sdk-core/src/protocol/droid/schemas/constants.ts`
  (protocol version bump). The other ~150 files only delete references to
  the setting, 69 of them CLI test files. `/api/v0` keeps the field; the
  backend stops forwarding it.
- Changed CLI test files include `src/tools/script/dispatch.test.ts`,
  `src/tools/script/scriptRunner.test.ts`, `src/settings/schema.test.ts`,
  `src/exec/streamingJsonRpcExecRunner.part1.test.ts` through `part3`,
  `src/acp/v2/AcpV2Adapter.resume.test.ts`, `src/tools/task/TaskTool.test.ts`,
  and 61 more under `src/tools/` and `src/exec/`.
- PR 2 (#9112, branch `ain3sh/backend-drop-forward`): CI red on
  `typecheck` in `apps/backend/src/api/v0/sessions.ts:212`
  (`allowSubagentsInScripts` does not exist on type `SessionSettings`).
- PR 3 (#9113, branch `ain3sh/protocol-bump`): `dev` merged in; four files
  had conflicts, resolved by hand: `constants.ts`, `schema.ts`,
  `dispatch.ts`, `apps/cli/CHANGELOG.md`. Not yet validated.
- Machine: 8 CPUs, 5 GB usable memory; `FACTORY_DAEMON_CGROUP_STATUS=active`.
  A full CLI unit run takes hours here. All seats share one `--exclusive`
  test-runner lock.
- CLI tests run from `apps/cli` with
  `npm test -- --coverage.enabled=false <files>`; CLI typecheck runs with
  `npm run typecheck -- --filter=@factory/cli` and has OOM-killed (exit 137)
  on this machine before.
- CI on a `dev` PR runs lint, typecheck, and format in full and an affected
  subset of unit tests.
