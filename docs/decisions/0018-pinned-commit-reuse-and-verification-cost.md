# ADR 0018: Pinned-commit check reuse and a visible verification cost

- Status: accepted
- Date: 2026-12-14
- Decision owners: EZPowers maintainers
- Related: `docs/reference/architecture.md`,
  `docs/decisions/0010-content-bound-check-reuse.md`,
  `docs/decisions/0015-session-scoped-completion-hook.md`

## Context

Every spec criterion is mapped to a task, every task to a check, and an
all-scope verification runs every check occurrence unless content-bound reuse
(ADR 0010) carries its recorded PASS. ADR 0010 lists "Git history and HEAD"
among the things the reuse key does not bind and says a check that depends on
them must stay undeclared. The contracts and the `prepare-execute` and `setup`
skills repeat that as "leave undeclared any check that depends on Git
history".

In one installed project, a criterion that proves a property of an older
commit was bound to a check that replays that commit. Read as written, the
rule made that check run on every `verify --all`, although what it reads
cannot change: a full commit SHA names a commit object whose bytes, tree, and
parents are fixed by the name. The reason for the rule is that the key does
not bind HEAD, refs, or the object database. That reason reaches a check that
follows HEAD or a branch; it does not reach a check that reads only a commit
named by its full SHA, when the SHA itself is held in bytes the key binds.

The same project could not see the cost before approving a plan:
`validate --plan` reports errors, the graph hash, and task waves, and nothing
about timeouts, which checks run every time, or how long they took before.

On the 5.14.1 runtime, in a scratch Git repository, these were observed:

- a check that reads with `git show` a 40-character SHA held in a tracked,
  selected pin file was carried after a new commit that changed only an
  unselected file, executed again when the pin file's SHA changed, and
  executed again when a SHA in its argv changed;
- a verification that carried it passed certification, and the certificate
  named the source run;
- a named check from `.ezpowers/config.json` that declares reuse was carried
  after the active plan changed from one plan to another, by `verify`'s own
  switch and by `validate --activate`; a plan-local check with the same argv
  and a different id executed again.

## Decision

1. **History splits by what names the commit.** The test is whether what a
   check reads of the history is determined by pinned full object names
   alone. A check that reads Git history may declare `reuse` only when every
   commit it starts from is named by a full-length hexadecimal object name
   for the repository's object format (40 characters for SHA-1, 64 for
   SHA-256) that stands in its argv or in a tracked file its `reuse.paths` select.
   It may read a pinned commit's object, tree, and recorded parents, and the
   ancestors reachable from it: `<sha>~1`, `<sha>^`,
   `git log --no-notes --no-decorate <sha>`, and the ancestry or diff between
   two pinned commits. Other object-only reads include `git cat-file`,
   `git show <sha>:<path>`, and `git show --no-notes --no-decorate <sha>`.
   Display options that mix ref contents into output are outside the pin.
   Suppress notes with `--no-notes` and ref decoration with `--no-decorate`
   when showing commits.
   Its selection includes the check's own script and runner configuration,
   every pin file, and every file of the current tree it reads. A check stays
   undeclared when it reads HEAD, a branch, a tag, a remote ref, notes
   (`refs/notes/*`), the reflog, an abbreviated name, a relative reference from
   a moving name such as `HEAD~1` or `main^`, or a relation between a pinned
   commit and a moving name (`merge-base <sha> HEAD`, `<sha>..HEAD`), or when it
   takes a commit from an environment variable, a Git-ignored file, or an
   unselected file.
2. **Nothing else of reuse changes.** The reuse key, the evidence and
   certificate records, the carry and revocation rules, freshness, and
   `verify --no-reuse` stay as ADR 0010 defines them. The runtime does not
   inspect what a check reads; the declaration stays a correctness claim of
   the plan author.
3. **Plan validation shows the cost and blocks nothing.** `validate --plan
   --json` adds a read-only `cost` summary: the number of all-scope
   occurrences, the sum of their timeouts, the occurrences and check ids that
   execute on every verification because they declare no reuse (every
   occurrence of a plan-v1 flow), and, per check, the latest really executed
   duration found in `.ezpowers/evidence/`. It reads evidence and writes
   nothing. It never changes the status, the errors, the exit code, the graph
   hash, or any other field, and it is not part of the assurance graph,
   evidence, certificate, or `trace`. A missing, unreadable, or mismatched
   evidence record only leaves a duration empty.
4. **A criterion that cannot be proven before deployment gets its own plan.**
   The `spec` and `prepare-execute` guidance tells the author to put a
   criterion that needs a deployed system or a later observation into a
   separate rollout spec and plan, so that the build plan can be certified
   before deployment. Certification keeps its four states and its meaning.

This narrows the sentence of ADR 0010 "Git history and HEAD ... A check that
depends on any of these must stay undeclared" for history: HEAD and every
moving name keep that rule, and a commit pinned as decision 1 describes does
not. ADR 0010 stays as written.

## Where a false PASS can still come from

| Case | What the rule does | What remains |
|---|---|---|
| The script reads history not determined by its pins (HEAD, a branch, a tag, the reflog, `git log` without a pinned start, `merge-base` with HEAD) | Such a check is outside decision 1 and stays undeclared | The runtime cannot see what a script reads. A wrong declaration carries a PASS that a real run would fail, the same risk as an incomplete path selection under ADR 0010 |
| Commit output includes notes or ref decoration | These displays read moving refs. Use `--no-notes` and `--no-decorate` to suppress them | Rewriting a note can leave the carried PASS in place while `verify --no-reuse` fails |
| An abbreviated SHA or a ref name | Excluded: an abbreviated SHA can become ambiguous or name another object as the object database grows, and a ref can move | None for a check that follows the rule. A ref whose name is the same full hexadecimal name does not shadow a full SHA, because Git reads a full hexadecimal name as an object name and warns about the ref |
| The pin moves to another place | A pin in argv is in the check contract hash; a pin in a selected tracked file is in the selected bytes; both were observed to make the check execute again when changed. A pin in an environment variable, an ignored file, or an unselected file makes the check ineligible to declare | The rule cannot see a script that silently prefers an environment variable over its pin file; such a script is outside decision 1 |
| A forced push or garbage collection removes the pinned commit | The carried PASS still states a true fact about the content the SHA names, which cannot change | The fact can no longer be re-proven in that clone: a carried PASS stays until the selected content changes, while `verify --no-reuse` or a fresh clone, whose evidence directory is not tracked, executes and fails. This is a lost reproduction, not a wrong verdict about the commit |
| An old-commit replay uses Git-ignored dependency directories or tools outside the repository | Unchanged from ADR 0010: the key binds neither, so a check whose outcome depends on them is in the same position as any declared check that does. Selecting the current lockfiles narrows the gap | An installed dependency directory or tool version that differs from what the lockfile and the pinned commit imply can change the outcome without changing the key |
| Git's own view of an object: replace refs, grafts, a shallow boundary, `core.autocrlf`, attribute filters such as Git LFS, the Git version | Not bound; a check can pass `--no-replace-objects` in its argv and read objects with plumbing that applies no filter | A configuration or tool change outside the repository can change what a pinned SHA shows. In a shallow clone an ancestor of a pinned commit can be missing, or a pinned commit can look parentless, so even with notes and decoration disabled a log can omit ancestors or a show can produce a different diff |
| A check that materializes an old commit (a checkout or a new worktree) | The existing rule that a check must not change the workspace it is verified against applies; a run that changes it fails and offers no source | None beyond the existing rule |
| A flaky check | Unchanged from ADR 0010: a flaky PASS is carried until its selected content changes | A pinned-history check's content rarely changes, so a flaky PASS can be carried longer than a current-tree check's. A known-flaky check is fixed before it becomes a required check, and `--no-reuse` forces a run |

## Considered options

- **Keep "Git history" undeclared without exception.** Rejected. It makes a
  check whose input cannot change run on every verification, and it pushes
  projects toward environment-variable inputs that no evidence records.
- **Add HEAD or the object database to the reuse key.** Rejected. HEAD would
  stale every declared check at every commit, which ADR 0010 chose to avoid,
  and the object database changes on every fetch.
- **Have the runtime verify that a pinned SHA exists before a carry.**
  Deferred. It would add a Git call to every carry and still could not see
  what the script reads; the remaining case it covers is a lost reproduction,
  not a wrong verdict.
- **Let a criterion carry a "prove once" lifetime, add a pending state to
  certification, or keep a certificate fresh across a later commit.**
  Deferred. Each changes what a certificate means: today it means that every
  declared check produced untampered evidence for the current workspace.
  ADR 0010 rejected verdicts that depend on a judged change size, and ADR 0015
  deferred keeping evidence fresh after a commit. Decisions 1 and 4 answer the
  observed cases without that change; this is revisited through
  `design-architecture` only if they prove insufficient.
- **Warn or block when the summed timeout or the number of always-executed
  checks crosses a threshold.** Rejected. A threshold would be a new
  prohibition on consuming projects, and only the project knows what cost it
  accepts.
- **Record durations in the state file for the summary.** Rejected. The
  state file only locates resume targets and reuse candidates, and its
  pointers are cleared when the active plan changes; the evidence records
  already hold every executed duration.

## Consequences

- A project can declare reuse for a check that replays a pinned commit, and
  that check then runs when its script, pins, or selected current-tree files
  change instead of on every verification.
- Moving a pin from an environment variable to argv or a tracked file also
  puts the proven commit into the evidence or the selected bytes.
- `validate --plan --json` gains one field and reads the evidence directory;
  its time grows with the number of evidence records. Its text output, its
  verdict, and every other command's output are unchanged.
- The summed timeout is an upper bound on check run time for one serial
  all-scope run, not a forecast: it ignores reuse, parallel waves, and the
  runtime's own work, and the latest duration is a past observation.
- A rollout criterion now lives in a second plan; switching the active plan
  clears the resume pointers but keeps reuse candidates and certificates.
