# Module Heuristics — triage-issues

> Used in Step 2 to derive the Module field from issue title scope and body keywords.
> Evaluate top-down — **first match wins**.
> If no row matches cleanly, **leave Module unset**. A wrong Module routes sprint planning incorrectly; unset is recoverable manually.

---

## Mapping table

| Title scope or body keyword | Module |
|---|---|
| `(referral)`, "invite user", "referral" | Invite Users |
| `(certifications)`, "certification" | Certifications |
| `(challenges)`, "challenge" | Challenges |
| `(practice-zone)`, "practice zone" | Practice Zone |
| `(preparatory)`, "preparatory assessment" | Preparatory Assessment |
| `(interview/practice)`, `(interviews)`, `(interview)`, "mock interview", "voice interview" | Interviews |
| `(exam)`, `(competitive)`, "GATE", "CAT", "NEET", "KCET", "COMEDK", "UPSC", "JEE" | Competitive Exams |
| `(skills)` AND body mentions "skill assessment" | Skill Assessment |
| `(auth)`, `(otp)`, `(session)`, "login", "sign in" | Core |
| `(observability)`, `(sentry)`, "telemetry", "logging" | Internals |
| `(types)` AND no other module signal | Internals |
| `(mentor)`, `(shared)`, "common helper" | Common |
| `(proctoring)`, `(voice-runner)`, `(adaptive-test)` | **leave unset** — peer-modality features, context-dependent |
| Any other scope or no scope | **leave unset** |

---

## Why "leave unset" rows exist

The peer-modality features (`proctoring`, `voice-runner`, `adaptive-test`) are shared infrastructure used across multiple runners. The same scope can legitimately map to different Modules depending on the bug's context. Guessing confidently routes issues to the wrong sprint lane. The user picks Module manually for these.

The "any other scope" catch-all is equally intentional: new scopes appear as the product grows and the heuristic table hasn't been updated yet. Unset is always recoverable; wrong is harder to catch.

---

## Updating this table

When a new module is added to the product:

1. Identify the conventional-commit scope(s) used in that module's PRs (`git log --oneline | grep '(<scope>)'`).
2. Add the mapping row to the table above, in specificity order (more specific patterns first).
3. Add the corresponding option ID to [`field-ids.md`](field-ids.md) under the Module field section.
4. Consider whether any existing "leave unset" rows should be promoted.

---

## Tokenization algorithm (Step 4 duplicate detection reference)

```
tokens(title) =
  1. lowercase the title
  2. strip conventional-commit type prefix: s/^(fix|feat|chore|refactor|test|docs|style|perf|ci|build|revert)(\(.+?\))?:\s*//
  3. strip remaining scope if any: s/\(.+?\)\s*//
  4. split on whitespace
  5. filter to words >= 3 characters

similarity(a, b) = |tokens(a) ∩ tokens(b)| / |tokens(a) ∪ tokens(b)|

flag pair if:
  similarity >= 0.75
  AND min(|tokens(a)|, |tokens(b)|) >= 5
  AND at least one shared label
```

The `min >= 5` guard prevents over-flagging short titles where the post-strip set shrinks to 4 words and any 3-word overlap trips the ratio. Expect noisy pairs — the user adjudicates.
