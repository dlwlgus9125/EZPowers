# 0020. Retire the harness chain

- Status: accepted
- Date: 2026-12-23
- Supersedes: ADR 0003, 0011, 0013, 0014, 0016, 0017

## Context

The harness chain let a user approve a feature once and leave: it froze the
acceptance files, bound an independent reviewer through host hooks, counted
retries against hard limits, and kept the session going through a Claude Stop
hook or a native Codex goal.

- Nobody used it for project work. None of the maintainer's installed projects
  holds a chain configuration, an approval, or a run, and its Codex path never
  ran on a live host.
- It was a third of the runtime (4,300 of 12,465 lines) and took 64% of the
  test suite's processor time, so every other change paid for it.
- It depends on the shape of host hook payloads and had to be realigned
  whenever a host changed.
- Both hosts now keep work going by themselves with a goal or a loop.

## Decision

1. **The chain is removed**, with its skill, contract, hooks, and commands.
   Work without anyone there to answer starts from the one message of
   `deep-interview` without waiting: it states what was taken for the user, a
   stopping point, and what stays undone because it needs permission. The
   host's own goal or loop feature keeps the work going, and it ends with one
   page.
2. **The strict path is the certified path.** `spec`, `prepare-execute`,
   `execute`, `verify --all`, and `certify` are unchanged. A certificate says
   that the declared checks passed on this workspace. It never says that an
   independent reviewer approved it.
3. **Nothing the chain left behind can complete a feature.** Evidence that
   carries a chain binding is rejected with a reason, and a new `verify --all`
   clears it. `install --refresh` closes a run that had not finished and says
   so; the plan is then verified and certified like any other.
4. **Refresh cleans up what EZPowers owns.** It removes the chain hook
   handlers from the host settings, only where they are still exactly what the
   runtime wrote, and names each file it cleaned. It keeps every other handler
   and removes the retired kit files and the folders they leave empty.
   `.ezpowers/chain.json`, approvals, chain evidence, and the `chain_*` keys of
   the state file stay as the user's records and are no longer read.
5. **Old sessions end quietly.** A session that started before the refresh
   keeps calling `chain hook`; the command answers with an empty object. Every
   other `chain` command fails with one sentence that names the replacement.
6. **The assurance graph keeps its bytes.** Its two review nodes stay and are
   reported as `NOT_REQUIRED`, because recorded evidence and certificates are
   bound to the graph's hash.
7. **One lock again.** Only chain hooks took the state lock alone. A command
   now holds both lock files for its whole run, `verify` included. The second
   file keeps out a hook that an older runtime started just before a refresh.

## Considered options

- **Keep the code and shorten the skill.** The cost is in the runtime, its
  tests, and the host adapters, not in the skill text.
- **Move it to its own plugin.** The same code to maintain, for no user.
- **Keep only the frozen files or only the bound reviewer.** Each needs the
  hooks, the state, and the approval around it to mean anything.

## Consequences

- An unattended run no longer has its acceptance files frozen, a reviewer that
  the runtime binds, or counters that the runtime enforces. A user who wants a
  review asks the host for one.
- A project that had applied a chain has no ordinary completion hook, because
  the chain had replaced it. Refresh says so, and `--enable-hooks` adds it.
- A runtime before 5.16 reads the state files of this one, so going back is
  possible until a chain is needed again; the removed code is in Git history
  up to v5.15.0.
