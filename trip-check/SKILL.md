---
name: trip-check
description: Check a trip plan against the real world and against the shape of each day before anyone sees it. Check opening dates, seasonal hours, closing times, hazards, tickets, walking load, rest, spare time and side quests. Return one TRIP-CHECK block with fixed keys, with change lines for trip-route for each item that fails. Use when trip-planning has a plan from trip-route, or the user says "trip-check" or "check this trip plan".
compatibility: Needs a web search tool. Without one, each check that needs a search stays UNCHECKED.
---

# Trip check

Check the plan and report. This skill does not edit state files or plan files. It returns change lines, and `trip-route` makes the changes.

Terms in this file:
- A **stop** is a place in the plan. A **leg** is the travel between two points.
- `dwell_min` is the time at a stop, in minutes.
- A **hard closing time** is a closing time that ends the visit. Examples: a museum, a historic site, or a gondola with a last ride.
- A **late arrival** is the planned arrival plus 30 min. When the traveller says that they often run later than 30 min, use their number.
- An **unplanned block** is a part of the day with no stop and no leg.

## Input
- **TRIP-INTENT:** the block from `trip-intent`.
- **TRIP-ROUTE:** the block from `trip-route`. This skill reads each plan file in `Days`.
- **TRIP-MEALS:** the block from `trip-meals`.
- **Round:** 1 for the first check. Add 1 for each later check.
- **Earlier fails:** the FAIL lines from the `Checklist` of each earlier TRIP-CHECK block that the caller gives. For round 1, `- none`.

## Steps

### 1. Check each stop in the real world
The data from `discover` can be out of date. For each stop in each plan file, do the checks C1–C6 and C8 in `references/checklist.md`. These checks need the most care:
- **Open on the date (C1, C2).** Search the operator's own status page. Look for these three things:
  - seasonal opening dates. Boardwalks, mountain roads and gondolas often open in late June and close in early autumn.
  - temporary closures, for example for maintenance, fire, flood, a roof leak, or "closed for 2026".
  - the real seasonal hours. Google Places often shows the summer hours for the whole year.

  Never assume that a stop is "usually open by now".
- **Closing time (C3, C4).** Check that the arrival time plus `dwell_min` is before the closing time. `build` checks the hours at arrival only. Check each stop with a hard closing time against a late arrival.
- **Hazards (C6).** Match each hazard to the leg and the arrival time. A general warning such as "Hwy 1 construction" is not enough. Search the road authority for closures at a set time, or full closures, on that section. For trains, search the operator's engineering works for the date. Add each delay to the leg time. The `hazards` of a plan file has road events only for British Columbia and Alberta. For other regions, search the local road authority and the weather forecast.
- **Overhead (C3).** Check that `dwell_min` includes parking, the walk in, toilets and time to look around. Check that `dwell_min` includes no time in addition to that overhead. Spare time goes into unplanned blocks, not into each stop.

If you have no web search tool, mark each check that needs a search UNCHECKED. Add each one to `Unchecked`. Never mark it PASS.

### 2. Check the shape of each day
For each day, do the checks B1–B9 in `references/checklist.md`. Use the `Energy` and the `Dwell style` of TRIP-INTENT. For B8, write the side quests in `Side quests`.

### 3. Write the change lines
For each item that fails, write one or more change lines in the format of `trip-route`:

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

When no change line can make a failed item pass, return STATUS BLOCKED. Example: no train reaches the deadline. Write the item and the reason in `Reason`.

### 4. Mark the checklist
Mark each item of `references/checklist.md` for each day or each stop that it applies to:
- **PASS:** you checked the item and it holds.
- **CORRECTED:** an earlier fail names this item and the same day or stop, and the item holds now.
- **FAIL:** the item fails now. `Changes` holds the change lines that make it pass.
- **N/A:** the item does not apply.
- **UNCHECKED:** you could not check the item.

### 5. Write the lists for the traveller
- **Stops:** for each stop, the result of C1, the hours on the date, the cost and the booking.
- **Check on the day:** the viewpoint closures, the weather, the engineering works on the travel routes, and the backup train or route.
- **Side quests:** the result of B8.

## Return
Return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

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

Done when STATUS has one of these three values and the block agrees with that value.

## Add a lesson
When a trip teaches a new lesson that applies to every traveller, add it to `references/checklist.md`. Write the real mistake that it prevents.
