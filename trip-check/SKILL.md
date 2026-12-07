---
name: trip-check
description: Check a trip plan against the real world and against the shape of each day. Check opening dates, seasonal hours, closing times, hazards, tickets, walking load, rest, spare time and side quests, and say what to change. Works on a plan in any form, for example a pasted itinerary, a spreadsheet or a plan file. Use when someone asks "is this plan realistic", "check my itinerary", "check this trip plan" or "trip-check". The trip-planning skill also runs this skill as a stage, and receives a TRIP-CHECK block with change lines for trip-route.
compatibility: Needs a web search tool. Without one, each check that needs a search stays UNCHECKED.
---

# Trip check

Check a trip plan and report what fails and how to fix it. This skill does not edit the plan.

This skill works in two ways:
- **On its own.** A person gives a plan, in any form, and asks for a check. Answer them in plain words (see "Answer a person").
- **As a stage of another skill.** A caller skill, for example `trip-planning`, gives the blocks in "Input". Return the TRIP-CHECK block (see "Return a block"). The block holds change lines, and `trip-route` makes the changes.

Terms in this file:
- The **person** is the human who asked for this skill in this session. The person is often the traveller, but not always.
- A **stop** is a place in the plan. A **leg** is the travel between two points.
- `dwell_min` is the time at a stop, in minutes.
- A **hard closing time** is a closing time that ends the visit. Examples: a museum, a historic site, or a gondola with a last ride.
- A **late arrival** is the planned arrival plus 30 min. When the traveller says that they often run later than 30 min, use their number.
- An **unplanned block** is a part of the day with no stop and no leg.

## Input
This skill needs the items in this table. Take each item from the first source that has it:
1. the blocks that a caller skill gave
2. what the person wrote, or a plan file that the person named
3. the traveller's saved preferences, when your environment keeps information between sessions
4. a question to the person. Ask for all missing items in one message. Ask only when a live person exists. A live person is a person who can answer in this session.
5. the default

| Item | From the blocks | Default |
|---|---|---|
| **The plan:** for each day, the date, the stops with their times, and the travel between them | each plan file in TRIP-ROUTE `Days` | none. When the plan has no date, ask. With no live person, stop and say that the date is missing. |
| **Travel mode** | TRIP-INTENT `Mode` | read it from the plan |
| **Energy:** how much walking, how early the starts and how much rest the traveller wants | TRIP-INTENT `Energy` | medium |
| **Dwell style:** `short-stop` (many short looks) or `deep` (a few long visits) | TRIP-INTENT `Dwell style` | short-stop |
| **Base:** the hotel, for an overnight trip | TRIP-INTENT `Base` | none |
| **Meal stops** | TRIP-MEALS `Places` | the meal stops in the plan, if any |
| **Round:** 1 for the first check, plus 1 for each later check | given by the caller | 1 |
| **Earlier fails:** the FAIL lines from the `Checklist` of each earlier TRIP-CHECK block | given by the caller | none |

A plan that a person gives has no `dwell_min` field and no `hazards` field. Use the time between the arrival and the departure at each stop as `dwell_min`. Search for hazards in every region.

## Steps

### 1. Check each stop in the real world
The data in the plan can be out of date, for example the place data that `trip-route` got from Google. For each stop in the plan, do the checks C1–C7 in `references/checklist.md`. These checks need the most care:
- **Open on the date (C1, C2).** Search the operator's own status page. Look for these three things:
  - seasonal opening dates. Boardwalks, mountain roads and gondolas often open in late June and close in early autumn.
  - temporary closures, for example for maintenance, fire, flood, a roof leak, or "closed for 2026".
  - the real seasonal hours. Google Places often shows the summer hours for the whole year.

  Never assume that a stop is "usually open by now".
- **Closing time (C3, C4).** Check that the arrival time plus `dwell_min` is before the closing time. `trip-route` checks a plan against the hours at arrival only. Possibly, no one checked the hours in a plan from a person. Check each stop with a hard closing time against a late arrival.
- **Hazards (C6).** Match each hazard to the leg and the arrival time. A general warning such as "Hwy 1 construction" is not enough. Search the road authority for closures at a set time, or full closures, on that section. For trains, search the operator's engineering works for the date. Add each delay to the leg time. The `hazards` field of a `trip-route` plan file has road events only for British Columbia and Alberta. For other regions, search the local road authority and the weather forecast.
- **Overhead (C3).** Check that `dwell_min` includes parking, the walk in, toilets and time to look around. Check that `dwell_min` includes no time in addition to that overhead. Spare time goes into unplanned blocks, not into each stop.

If you have no web search tool, mark each check that needs a search UNCHECKED. Add each one to `Unchecked`. Never mark it PASS.

### 2. Check the shape of each day
For each day, do the checks C8–C16 in `references/checklist.md`. Use the energy and the dwell style from "Input". For C15, write the side quests in `Side quests`.

### 3. Write the fixes
For each item that fails, write one or more fixes. When a caller skill ran this skill, write each fix as a change line in the format of `trip-route`. When a person asked, write each fix in plain words. Example: "Swap Cabot Tower for Brandon Hill. The tower is closed for a roof leak."

The change line formats:

```
value | <candidate name> | <number>
dwell | <candidate name> | <minutes>
drop | <candidate name> | <reason>
add | <place name and town> | <day number> | <dwell minutes> | <HH:MM target arrival, or any>
order | <day number> | <stop name> > <stop name> > …
pad | <fraction>
window | <day number> | <HH:MM start> | <HH:MM end>
```

Examples:
- A stop is closed on the date: `drop | Cabot Tower | closed for a roof leak`.
- A museum closes before arrival plus dwell: `order | 1 | SS Great Britain > Harbour walk > Clifton Arcade`.
- A day has no unplanned block: lower the `dwell` of the longest stop, or `drop` the stop with the lowest value.

Write each `dwell` and meal time as a multiple of 5. Write each HH:MM in a change line on a 5-minute mark, for example 13:45, not 13:42. A train or bus departure or a booked slot keeps its real minute.

When no fix can make a failed item pass, the STATUS is BLOCKED. Example: no train reaches the deadline. Write the item and the reason in `Reason`.

### 4. Mark the checklist
Mark each item of `references/checklist.md` for each day or each stop that it applies to:
- **PASS:** you checked the item and it holds.
- **CORRECTED:** an earlier fail names this item and the same day or stop, and the item holds now.
- **FAIL:** the item fails now. The fixes from step 3 make it pass.
- **N/A:** the item does not apply.
- **UNCHECKED:** you could not check the item.

### 5. Write the lists for the traveller
- **Stops:** for each stop, the result of C1, the hours on the date, the cost and the booking.
- **Check on the day:** the viewpoint closures, the weather, the engineering works on the travel routes, and the backup train or route.
- **Side quests:** the result of C15.

## Answer a person
When a person asked for this directly, answer in plain words. Do not show the TRIP-CHECK block, change lines or checklist ids, unless the person asks for them. Give these parts, in this order. Do not give a part that is empty.
1. **The verdict** in one line: the plan works, the plan works with changes, or the plan cannot work as it is, and why.
2. **What to change:** each fix from step 3, most important first. Give the reason with the real fact, for example "The museum closes at 17:00, and the plan arrives at 16:30 for a 90 min visit."
3. **Stops:** for each stop, open on the date or not, the hours, the cost and what to book.
4. **Hazards:** each road, rail or weather event, with the delay.
5. **Check on the day:** each item, with where to check it.
6. **Side quests:** for each unplanned block, the places nearby.
7. **What I could not check**, and how the person can check it.

## Return a block
When a caller skill ran this skill, return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

```
TRIP-CHECK
STATUS: <one of: PASS, CHANGES, BLOCKED>
Reason: <why BLOCKED>, or none
Round: <number>
Checklist:
- <item id> | <day number, stop name, or all> | <one of: PASS, CORRECTED, FAIL, N/A, UNCHECKED> | <reason>
Changes:
- <change line>
Stops:
- <day number> | <stop name> | open on the date: <one of: yes, no, unchecked> | source <URL, or none> | hours <HH:MM–HH:MM> | cost <amount, or free> | booking <what to book, or none>
Hazards:
- <day number> | <leg or stop> | <event> | delay <minutes> min
Check on the day:
- <item> | <where to check it: a URL or an app>
Side quests:
- <day number> | <unplanned block HH:MM–HH:MM> | <place> | <walking minutes> min walk | <why it is worth a look>
Unchecked:
- <check that needs a web search tool>
```

STATUS values:
- `PASS`: no item is FAIL. `Changes` is `- none`.
- `CHANGES`: one or more items are FAIL, and `Changes` has a change line for each of them.
- `BLOCKED`: one or more FAIL items have no change line that can make them pass. `Reason` names them.

Done when STATUS has one of these three values, and the answer or the block agrees with that value.

## Add a lesson
When a trip teaches a new lesson that applies to every traveller, add it to `references/checklist.md`. Write the real mistake that it prevents.
