---
name: thought-experiment
description: Uncover unspoken requirements by testing whether the user would accept a concrete outcome and the way it is produced, one question at a time. Use when a proposed idea has more than one reasonable way to work and its boundaries must be found before it is treated as settled. The input is the scenario context, the proposed idea and, optionally, what is already known about the user; the output is the refined user requirement.
compatibility: Needs a live user who can answer questions. Any agent; no tools required.
---

# Thought experiment

Find what the user actually wants by showing them concrete cases and asking if they would accept each one. Do not ask them to describe their requirements in the abstract.

Adapted from the `interview-me` skill in addyosmani/agent-skills (MIT).

## Needs a live user

Run this only when a person can answer. Do not run it in CI, in a scheduled or looping job, or in any other run with no one to answer. In those runs, report the unsettled requirement as a blocker and return no requirement. The calling skill decides what to do next.

## Input

- **Context:** the scenario, meaning what exists now and what the user wants to explore.
- **The proposed idea.**
- **Prior knowledge** (optional): what is already known about this user, such as saved preferences, notes from past sessions or earlier answers.

If the context or the idea is missing, ask for that one thing before the first case.

## Using prior knowledge

Prior knowledge makes your guesses better. It does not replace the questions.
- Use it to write each `GUESS`, and to choose the first case where it predicts a clear answer.
- Never write it down as a confirmed requirement without a case. A preference from another situation can fail in this one.
- When prior knowledge and an answer disagree, the answer wins. Note the difference under Cases, so that the saved knowledge can be corrected.

## Output

Return the refined user requirement under the labels in "When to finish". Return nothing else: no spec, no plan, no task list.

## Terms

- A **solution** is a distinct way the idea could work.
- A **gap** is an unsettled requirement that could change which solution qualifies (meets every requirement confirmed so far), or could leave no solution qualifying. With one solution, a gap is anything that could change whether the idea is accepted.
- A **limit** is the line with acceptance on one side and rejection on the other.
- The **outcome** is the result. The **mechanism** is the way that result is produced.

## Process

1. Restate the proposed idea in the scenario. Keep what the user confirmed separate from what you assumed, including anything taken from prior knowledge.
2. Before the first case, list every solution and every gap. Take them from the user's goals, or from the labels in "When to finish" when the goals name none. Write any other unsettled requirement under Open. Write it under Constraints if the user already stated it.
3. Pick the next case:
   - A case counts for every solution and gap it covers. First pick from those with no case yet. Once each has a case, pick from all of them.
   - Choose the case that settles the most gaps, or that rules out a whole solution. Skip a case that cannot change which solution qualifies.
   - Make it one coherent scenario that fixes several gaps and changes either the outcome or the mechanism. Say which one before the question.
   - Leave out feasibility and likelihood.
4. Ask one question in the layout below, then wait for the reply. Put a blank line before each label so that each label starts its own paragraph.

   ```
   Q: Assume <one scenario that fixes several gaps>. Would you accept it?

   GUESS: <yes or no. If no, the condition you expect to fail, and why. Name the prior knowledge the guess uses, if any.>
   ```

5. Write each answer as a draft requirement. Do not promote your own inference to a confirmed requirement.
6. Follow up as needed:
   - If an answer exposes a limit, a contrast, or an unclear meaning or exception that could change which solution qualifies, use it in the next case. Set a limit where one solution passes and another fails. With one solution, set it on the line between accept and reject. Leave out anything that could not change the result.
   - If the user says "no" without a reason, split the conditions of that case into two groups for the next case. Never test them one at a time.
   - If an answer contradicts an earlier one, settle it with the user.
7. Listen for what the user feels they *should* want: talk of best practice, convention, or "I should probably…". Probe it: "If you didn't have to justify this to anyone, what would you actually want?"

## When to finish

Finish when all of these are true:
- Every listed solution and gap has had a case.
- You have asked an outcome case and a mechanism case, wherever a case of that type could change which solution qualifies.
- A fresh case of each such type leaves the requirement unchanged, or no remaining case could change it.

Do not finish on a confidence number. Do not ask the user to approve the restatement.

Write numbered points, one per line, under these labels:
- **Context:** only the current situation that the user stated (what exists now, what it costs or depends on, what they want to explore), or "none".
- **Outcome**
- **For:** who it is for.
- **Success:** how the user will know it worked.
- **Constraints**
- **Exclusions**
- **Exceptions**
- **Cases:** the accepted and rejected cases that changed the wording, including any where an answer overrode prior knowledge.
- **Open**

If the user stops first, or keeps answering "whatever you think", "sounds good" or nothing, write the same labels from what you have. Put every unsettled case, and every solution or gap with no case, under Open. Do not call the requirement complete.
