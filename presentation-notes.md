# Presentation Notes — Skills Production Readiness Review
**Date:** 28 May 2026 | **Duration:** ~20 minutes | **Audience:** Internal team / stakeholders

---

## Slide 1 — Title

> "Good morning / afternoon everyone. Today we're walking through the production-readiness review we completed on four of our AI skills. The headline: we found 73 issues across these skills — and we fixed all 73 before any of them reached a real user."

**Key message:** This was a proactive quality gate, not a post-incident fix.

---

## Slide 2 — Agenda

> "We'll cover why we did this review, then walk through each skill one by one — what was broken, and what we changed. We'll close with a cross-skill impact summary."

**Tip:** Keep this slide brief — 30 seconds max.

---

## Slide 3 — Why We Did This Review

> "Our v1.0.0 skills were shipped, but they were never production-hardened. When we ran the audit, we found five recurring patterns of failure."

Walk through each point:

1. **First-use failures** — Skills had placeholders like `<your-org>` and `<dev-url>` scattered across multiple files with zero documentation on how to fill them in. Every gh command failed.
2. **Silent wrong output** — Things like `SPEC_PROVIDED=True` as a default meant a blank Spec Coverage sheet went into every report, implying a spec review was done when it wasn't.
3. **Inputs collected, never used** — We were asking users for their resume, their seniority level, their target companies — and then ignoring all of it. The output was generic regardless.
4. **No consistency** — Same skill, different structure every run. No fixed templates, no guardrails.
5. **Security and privacy gaps** — PII like GitHub usernames could end up committed to the repository. Tool permissions were unrestricted where Read-only was sufficient.

> "These weren't minor polish issues. Several of these meant the skill literally could not be used by anyone other than the original author."

---

## Slide 4 — Summary Dashboard

> "Across four skills, we identified and resolved 73 issues. 13 were Critical — meaning the skill would fail for all users. 20 were High — wrong output or unpredictable failures. 22 Medium and 18 Minor."

Pause on the total row:
> "Every single one of these is now resolved. All four skills are production-ready."

**Note:** The severity labels at the bottom of the slide define exactly what each level means — point to them if asked.

---

## Slide 5 — QA Handoff: Before / After

> "The QA Handoff skill automates GitHub QA issue creation after a PR merge. On the left, you can see the state it was in. On the right, what it looks like now."

Highlight the most impactful:
- **The placeholder problem** — 8 config values across 5 files, never documented. Every gh command would fail on first run for a new user.
- **The .gitignore problem** — We were saving a QA assignee's GitHub username to a local file and saying it was 'gitignored' — but we never told anyone to actually add the entry. PII in Git history.
- **30-PR silent truncation** — If you had more than 30 unhandled PRs in your backlog, the oldest ones were simply skipped with no warning. Now it explicitly tells you.

---

## Slide 6 — QA Handoff: Key Fixes

> "The three critical fixes all came down to the same root cause: we built the skill assuming the person setting it up already knew everything. The new setup.md is the answer — 6 steps, GraphQL queries to look up your project IDs, and a dry-run verification so you know it works before going live."

Point to M4 (variant selection):
> "The medium fix on multi-category PRs is worth mentioning — if a PR touches both a new feature and auth changes, which test plan variant should you use? Before, the answer was vague. Now we have a 5-row combination table with concrete examples."

---

## Slide 7 — Resume Hiring Manager: Before / After

> "This one got a major version bump — 1.0.0 to 2.0.0 — because the problems were fundamental, not surface-level. The skill was collecting a resume and then completely ignoring it."

Emphasise:
- **C1 (Resume ignored):** "You paste in your full CV, the AI says 'Great, let's begin' — and then asks you the exact same questions it would ask anyone. No reference to your actual experience. That's not a mock interview, that's a generic quiz."
- **C2 (Score formula):** "8 questions scored out of 10, but the final score is out of 100. There was no formula. The AI was inventing a different calculation every single session. You couldn't compare scores across runs."
- **C4 (Progress indicator):** "Users had no idea if they were halfway through or near the end. That creates anxiety and a feeling of disorientation."

---

## Slide 8 — Resume Hiring Manager: Key Fixes

> "The weighted scoring formula is the most important fix here. Warm-up questions worth ×0.5, technical ×1.0, behavioural ×1.5. Sums to exactly 100. Now if someone asks 'why did I get 67?', the AI can walk through the math."

On H3/H4 (seniority and company type):
> "A junior developer and a principal engineer now get genuinely different interviews. A startup interviewer and a government sector interviewer now feel genuinely different. Before, everyone got the same 'generic professional' experience."

---

## Slide 9 — Test Case Reviewer: Before / After

> "This skill generates an Excel report reviewing QA test cases. The most dramatic problem: the script path was hardcoded to one specific developer's computer. Literally: C:/Users/Rachayya/CPN_Path/gen_tc_review.py. If you weren't Rachayya, you got nothing."

Other highlights:
- **SPEC_PROVIDED=True default:** "Every report included a Spec Coverage sheet even when no requirements file was provided. Clients received a blank sheet implying spec review was done. That's misleading."
- **Manual issue counts:** "If you added a new finding to the evaluations list and forgot to update the blocker_count variable at the top, the summary showed the wrong total. Now it's auto-computed."

---

## Slide 10 — Test Case Reviewer: Key Fixes

> "The architectural change here is worth explaining. The old template built the Excel file top-to-bottom, with data embedded in the middle of workbook-building code. Counts had to be set before the data was written."

Show the new structure:
> "Now it's three clear layers: Data Section first, then Auto-Computed Variables derived from that data, then Workbook Building. The counts are always right because they're always computed from the actual data."

On H5 (evals):
> "This skill had never been validated. We created three evaluation scenarios — structural review, spec traceability, and automation readiness misclassification — each with named assertions. Future changes can now be tested before release."

---

## Slide 11 — Resume Recruiter: Before / After

> "The Resume Recruiter skill is meant to analyse a resume against a target role and surface keyword gaps. The first problem we found was subtle but severe."

On C1 (placeholders):
> "The instructions used literal bracket syntax like [TARGET ROLE] inside the analysis steps. In some AI runs, that bracket would appear verbatim in the output. Users would get a report that said 'Top keywords for [TARGET ROLE]' — with the brackets still in it."

On ATS:
> "This skill was tagged as ATS-related in its metadata. But the actual output contained zero ATS guidance. Not a single line. Someone using this skill specifically for ATS optimisation — which is a primary use case — would get no help with it. That's now fixed with a dedicated ATS Quick Check section."

---

## Slide 12 — Resume Recruiter: Key Fixes

> "The three-state keyword matching is the fix I'm most proud of here. Before, a keyword was either in your resume or it wasn't. Binary. But what about someone who has 'managed projects' on their resume when the job description says 'PMP certified'? That's not present, and it's not absent — it's weak."

> "The Weak state now gives a specific fix: what exact phrasing or credential the market actually expects. Much more actionable than a simple red X."

On tool permissions:
> "A quick but important one: the skill had allowed-tools set to '*' — meaning it could execute code, edit files, browse the web, anything. This skill only reads a resume and responds conversationally. It now has Read-only permissions. Minimum required."

---

## Slide 13 — Impact Summary

> "Let's zoom out. Across all four dimensions that matter most for a production tool — usability, safety, consistency, and reliability — every metric moved from red or amber to green."

Walk the table top to bottom, picking 3–4 rows to emphasise:
1. **First-time usability** — "Was: fails immediately. Now: six-step setup guide with verification."
2. **Score reliability** — "Was: different formula every session. Now: weighted formula, always sums to 100."
3. **Input usage** — "Was: inputs collected and ignored. Now: every input you provide drives the actual output."
4. **Tested before release** — "Was: never. Now: three eval scenarios with named assertions."

Close with:
> "73 issues. 73 fixed. All four skills are now production-ready and safe for client delivery."

---

## Q&A Prep — Likely Questions

**Q: How long did the review take?**
A: Full end-to-end audit and fixes across four skills completed in a single focused session. The structured review process — Critical → High → Medium → Minor — kept it efficient.

**Q: Were any of these skills used by clients before the fix?**
A: No — these are internal skills. The review was a proactive gate before client delivery.

**Q: How do we prevent this happening with new skills?**
A: The CHANGES.md review format itself is now the template. New skills go through the same Critical/High/Medium/Minor checklist before being marked as ready.

**Q: What's the difference between v1.1.0 and v2.0.0 on the Hiring Manager skill?**
A: The bump to v2.0.0 signals a breaking-level rewrite — the scoring formula, the interview structure, and the way the resume is used all changed fundamentally. v1.1.0 bumps mean targeted fixes on top of a stable base.

**Q: Are there more skills to review?**
A: Yes — this covers the four skills in the current sprint. The same process will apply to future skills before they are released.

---

## Presentation Tips

- **Total slides:** 13 (title + agenda + why + dashboard + 2 slides per skill × 4 + impact)
- **Suggested time per section:** Title/Agenda/Why = 3 min | Each skill = 3 min | Impact = 2 min | Q&A = 5 min
- **Avoid reading the slides** — the tables are reference material. Tell the story, then point to the evidence.
- **Best moments to pause:** After the dashboard total (73 issues), after C1 for each skill (the most dramatic finding), and at the final summary row.
- **If time is short:** Skip the deep-dive slides (slides 6, 8, 10, 12) and do the overview + impact summary only — that's 8 slides in ~10 minutes.
