---
name: trip-planning
description: Plan a trip in a time window, from the first idea to a phone-friendly leaflet. The trip is a scenic drive between two points, or a city trip of one or more days on foot and public transport. Run the trip skills in order. trip-intent settles the trip and the traveller. trip-route finds and fits the stops. trip-meals picks the meal stops. trip-check checks the plan against the real world. trip-leaflet makes the leaflet. Use when someone gives an origin, a destination or a city, a start and end time and a travel mode, and wants a timed plan. Needs Python 3, a GOOGLE_MAPS_API_KEY and a web search tool.
compatibility: Python 3 (standard library only), network access, a GOOGLE_MAPS_API_KEY environment variable, and a web search tool. Install trip-intent, trip-route, trip-meals, trip-check, trip-leaflet and thought-experiment in the same skills folder as this skill.
---

# Trip planning

Run the trip skills in order, and pass the return block of each skill to the next skill. This skill does almost no work itself. Each stage follows its own skill. Each stage has a "Done when" sentence.

Terms in this file:
- `<skill-dir>` is the folder that holds this SKILL.md. The other trip skills are in the same parent folder, for example `../trip-route/SKILL.md`.
- `$WORKDIR` is the working folder for this trip. Make a new folder for each trip. Never use a skill folder.
- The **traveller** is the person the trip is for. A **live traveller** is a traveller who can answer questions in this session.
- A **return block** is the block with fixed keys that each skill returns, for example TRIP-INTENT. "STATUS" in a step means the STATUS of the return block that the step got last.
- A **change line** is one line in the change format of `trip-route`, for example `drop | Cabot Tower | closed for a roof leak`.
- The **route round** is the Round that you give to `trip-route`. It is 1 for the first run of `trip-route` and goes up by 1 for each later run.
- The **check round** is the Round that you give to `trip-check`. It is 1 for the first run of `trip-check`. Add 1 for each later run. The check round is 1 again when the traveller asks for changes in step 6.
- The **earlier fails** are the FAIL lines in the `Checklist` of each TRIP-CHECK block since the check round was last 1.

Before step 1, write the seven stages of this run as `not reached`: trip-intent, trip-route, trip-meals, trip-check, trip-leaflet, Present, Report. Mark each stage `done` only when its "Done when" sentence holds. Mark a stage `stopped` when a line in this file says to mark it `stopped`. Mark a stage `skipped` when a line in this file skips it.

## Sequence

### 1. trip-intent
Follow the `trip-intent` skill. Give it the trip text. Keep the TRIP-INTENT block that it returns.

Done when TRIP-INTENT has STATUS SETTLED.

When STATUS is BLOCKED, tell the traveller each input in `Missing`. Mark this stage `stopped` and go to step 7. When the traveller gives the missing inputs later in this session, follow `trip-intent` again with the inputs as `Answers`, and continue from this step.

### 2. trip-route
Follow the `trip-route` skill. Give it TRIP-INTENT, `$WORKDIR` and route round 1. Keep the TRIP-ROUTE block that it returns.

Done when TRIP-ROUTE has STATUS FEASIBLE.

These rules apply each time `trip-route` returns, in this step and in steps 3, 4 and 5:
- When STATUS is INFEASIBLE, tell the traveller the `Reason` in plain words.
- When STATUS is BLOCKED, give the traveller the `Reason` exactly as the script wrote it.
- In both cases, mark the current stage `stopped` and go to step 7. Never make a plan to replace the missing plan.

### 3. trip-meals
Follow the `trip-meals` skill. Give it TRIP-INTENT and TRIP-ROUTE. Keep the TRIP-MEALS block that it returns.

When `Changes` of TRIP-MEALS is not `- none`, follow `trip-route` again. Give it TRIP-INTENT, `$WORKDIR`, the `Changes` of TRIP-MEALS and the next route round. Keep the new TRIP-ROUTE block.

When STATUS of TRIP-MEALS is UNCHECKED, add each meal window to `Open items` in step 7.

Done when TRIP-MEALS has a STATUS, and the last TRIP-ROUTE has STATUS FEASIBLE.

### 4. trip-check
Follow the `trip-check` skill. Give it TRIP-INTENT, TRIP-ROUTE, TRIP-MEALS, the check round and the earlier fails. Keep the TRIP-CHECK block that it returns.

Do the first case in this list that applies:
1. **STATUS is CHANGES, and the check round is 1 or 2.** Follow `trip-route` again. Give it TRIP-INTENT, `$WORKDIR`, the `Changes` of TRIP-CHECK and the next route round. Then follow `trip-check` again with the next check round.
2. **STATUS is CHANGES, and the check round is 3.** Add each FAIL item to `Open items` in step 7. Go to step 5.
3. **STATUS is BLOCKED.** Tell the traveller the `Reason`. Mark this stage `stopped` and go to step 7.
4. **STATUS is PASS.** Go to step 5.

Done when TRIP-CHECK has STATUS PASS, or when check round 3 returns STATUS CHANGES.

### 5. trip-leaflet
Follow the `trip-leaflet` skill (`../trip-leaflet/SKILL.md`). Give it these items:
- **Each stop:** the times, what to do there, the hours on the date, the cost and the booking, from the plan files and TRIP-CHECK `Stops`.
- **Each leg:** the mode, the duration, the departure time, the backup departure, and how to pay. For each transit leg, give the station or bus stop where the traveller boards, exits or transfers, from TRIP-ROUTE `Transit legs`. Each of these points becomes a map pin (item P4).
- **The prep list:** follow item P3.
- **The side quests:** TRIP-CHECK `Side quests`. They become a "Side quests" note for each day.
- **The notes:** an "If you run late" note, the plan's `overflow` as "left out", and the sources.
- **The meals:** TRIP-MEALS `Places`. Each `main` place is a meal stop. Each `backup` place is a note under its meal stop.

Make the leaflet before you ask the traveller to accept the plan. The traveller can then judge the plan from the leaflet on the phone, not only from a table in the chat.

Keep the TRIP-LEAFLET block that it returns.

When STATUS is WARNINGS, add each open warning and each FAIL check to `Open items` in step 7. When STATUS is BLOCKED, tell the traveller the `Reason`, mark this stage `stopped` and go to step 6. The plan that step 6 shows stays as the end product.

When `trip-leaflet` is not installed, mark this stage `skipped`. Tell the traveller that the leaflet needs the `trip-leaflet` skill. The plan that step 6 shows stays as the end product.

Done when TRIP-LEAFLET has STATUS DONE or WARNINGS.

### 6. Present
Read each plan file in TRIP-ROUTE `Days`. Show the traveller these items, in this order:
1. **Leaflet.** When step 5 is `done`, give the leaflet path and the advice from step 6 "Deliver" of `trip-leaflet`.
2. **Map links.** Show each link in TRIP-ROUTE `Map links` as a link that the traveller can click and share.
3. **Timeline.** Show one table for each day with these columns:
   - the depart time and the arrive time, in the time zone of each entry (`tz`)
   - the stop
   - the location. For driving, give the name of the car park from the `parking` field.
   - the time at the stop (`dwell_min`)
   - what to do there
   - what is necessary before arrival: passes, bookings, fees, the season dates, and the "open on the date" result from TRIP-CHECK `Stops`

   Put each leg in a separate row: from, to, depart time, arrive time and minutes. Show the minutes with the pad, for example "64 min, including an 8 min pad". Take the last leg from `final_leg`. Mark the leg where the clock changes to a different time zone. Include the meal stops as rows.
4. **Left out.** List each stop in the plan's `overflow`, with the reason.
5. **Hazards.** Show TRIP-CHECK `Hazards`, and the `weather` and `notes` of the plan's `hazards`.
6. **Checklist.** Follow item P1 in `references/planning_checklist.md`.
7. **Check on the day.** Follow item P2.
8. **Spare time.** State the two types of spare time:
   - the pads in the legs: `drive_pad_total_min`, at the `Pad` of TRIP-ROUTE
   - the unplanned `buffer_min`, in addition to the pads
9. **Assumptions.** List TRIP-INTENT `Assumptions`.

Then ask the traveller to accept the plan, or to ask for changes.
- When the traveller asks for changes, write the changes as change lines. Follow `trip-route` with TRIP-INTENT, `$WORKDIR`, the change lines and the next route round. Then do step 4 again from check round 1. Then do step 5 again, so the leaflet shows the changed plan. Then do this step again.
- When no live traveller exists, take the plan as accepted. Add "accepted with no live traveller" to `Open items` in step 7.

Done when the traveller accepts the plan, or when no live traveller exists.

### 7. Report
When step 5 is `done`, give the traveller the leaflet path again, and the advice from step 6 "Deliver" of `trip-leaflet`. When TRIP-INTENT `Preferences to note` is not `none`, give the traveller those preferences. Then write this block at the end of the message.

Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

```
TRIP-PLANNING
STATUS: <one of: DONE, STOPPED>
Stopped at: <stage name>, or none
Reason: <why STOPPED>, or none
Stages:
- <stage number> | <stage name> | <one of: done, skipped, stopped, not reached> | <the STATUS of its last return block, or none>
Plan files:
- <day number> | <path>
Map links:
- <day number> | <part number> | <full Google Maps URL>
Leaflet: <path>, or none
Route rounds: <number>
Check rounds: <number>
Open items:
- <item id, meal window, or leaflet warning> | <one of: FAIL, UNCHECKED, WARNING, NOT ACCEPTED> | <reason>
Assumptions:
- <input> | <value used>
```

STATUS values:
- `DONE`: no stage is `stopped`.
- `STOPPED`: one stage is `stopped`. `Stopped at` names it.

Use `NOT ACCEPTED` for "accepted with no live traveller".

`Open items` also holds each UNCHECKED line in the `Checklist` of the last TRIP-INTENT, TRIP-MEALS and TRIP-CHECK blocks.

Done when the block is written.

## Guardrails
- Never make a plan without the GOOGLE_MAPS_API_KEY, or when `build` returns `"feasible": false`. Tell the traveller the reason.
- Never mark a check PASS that you did not do. Without a web search tool, the check stays UNCHECKED and goes in `Open items`.
- Never answer a question from `trip-intent` or `thought-experiment` yourself. Only the traveller answers.
- Never shorten a Google Maps link. Always give the full URL.
- Never publish or upload the leaflet unless the traveller asks. It holds booking details and the hotel name.
- Write state files, plan files and the leaflet in `$WORKDIR`. Never write them in a skill folder.

## When not to use
- The traveller already has a plan and wants only a leaflet: use `trip-leaflet`.
- The traveller wants only a place to eat on a known route: use `trip-meals`.
- The traveller wants only a check of an existing plan: use `trip-check`.

## Add a lesson
When a trip teaches a new lesson that applies to every traveller, add the lesson to one checklist. Give it the next free id of that checklist. Use the checklist of the stage that the lesson belongs to:
- the trip, the traveller and the deadline: `trip-intent`
- meals: `trip-meals`
- the stops and the shape of each day: `trip-check`
- what this skill shows, and the leaflet: `references/planning_checklist.md`
