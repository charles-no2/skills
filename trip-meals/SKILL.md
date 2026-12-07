---
name: trip-meals
description: Pick named places to eat for a trip or a day out. Find each meal window that the plan covers. For each window, choose 1 or 2 places that fit the time, the route and the atmosphere the traveller wants. Check the hours on the date, the queue and the booking. Works from a plan in any form, for example a pasted itinerary, a list of stops and times, or a route and a time window. Use when someone asks "where should we eat on this trip", "find lunch on this route" or "trip-meals". The trip-planning skill also runs this skill as a stage, and receives a TRIP-MEALS block with change lines for trip-route.
compatibility: Needs a web search tool. Without one, the skill gives the meal windows and no places.
---

# Trip meals

Pick the places to eat on a trip.

This skill works in two ways:
- **On its own.** A person gives a plan or a route, in any form, and asks where to eat. Answer them in plain words (see "Answer a person").
- **As a stage of another skill.** A caller skill, for example `trip-planning`, gives a TRIP-INTENT block and a TRIP-ROUTE block. Return the TRIP-MEALS block (see "Return a block"). This skill does not edit plan files. It returns change lines, and `trip-route` adds the stops.

Terms in this file:
- A **meal window** is a usual meal time that the plan covers: breakfast 07:00–09:00, lunch 12:00–14:00 or dinner 18:00–20:00.
- **Meal examples** are places where the traveller likes to eat. They show the atmosphere the traveller wants.
- The **person** is the human who asked for this skill in this session. The person is often the traveller, but not always.
- A **live person** is a person who can answer questions in this session.

## Input
This skill needs the items in this table. Take each item from the first source that has it:
1. the blocks that a caller skill gave
2. what the person wrote, or a plan file that the person named
3. the traveller's saved preferences, when your environment keeps information between sessions
4. a question to the person. Ask for all missing items in one message. Ask only when a live person exists.
5. the default

| Item | From the blocks | Default |
|---|---|---|
| **Days:** the date, the start and end time, and the stops or the route of each day | TRIP-INTENT `Days`, and each plan file in TRIP-ROUTE `Days` | none. When the date or the times are missing and no live person exists, stop and say what is missing. |
| **Meal style:** packed, quick casual (about 30–35 min) or sit-down | TRIP-INTENT `Meal style` | quick casual |
| **Meal examples** | TRIP-INTENT `Meal examples` | none |
| **Base:** the hotel, for an overnight trip | TRIP-INTENT `Base` | none |

When the person named only one meal, for example "somewhere for lunch in Bath", find only that meal window.

## Steps

### 1. Find the meal windows
For each day, compare the day's time window with the three meal windows. A day covers a meal window when the day's window and the meal window overlap by 30 min or more. For each meal window that a day covers, find the first stop or leg in the day whose time is in the meal window. Record the town or area of that stop or leg. When that area has no places to eat, use the next stop in the meal window, or the nearest town on the route. For a dinner on a trip with a base, prefer the area near the base.

When no day covers a meal window, stop with STATUS NONE.

### 2. Search for places
For each meal window, search the web for 2 or 3 named places in that area. Use the meal style:
- `quick casual`: a place where a meal takes about 30–35 min.
- `sit-down`: a restaurant with table service.
- `packed`: a place to sit and eat food that the traveller brings, for example a park or a bench with a view.

If you have no web search tool, stop with STATUS UNCHECKED. List the meal windows, and give no places. Never write a place that you did not find in a search.

### 3. Check each place
For each place, check these four things on the date of the trip:
1. **The hours.** The place is open for the whole meal: arrival plus the meal time is before the closing time.
2. **The time.** The meal fits the plan. A popular place that takes no bookings can have a 45 min queue. Add the queue to the meal time.
3. **The booking.** Record whether the place needs a booking, and how to make it.
4. **The setting.** When there are meal examples, compare the place with the examples. Use photos and reviews. Compare the atmosphere, the food quality and the setting, not the keywords on the menu. Examples of a bad match:
   - A café that sells sandwiches does not match a lively brunch diner.
   - A casual menu in a room that feels like a pub or a fine-dining restaurant does not match a liking for street food.

Remove each place that fails a check. When no place in a meal window passes, search once more. When still no place passes, give no place for that window, and record the reason.

### 4. Choose the places
For each meal window, choose the best place as `main`. Choose a second place as `backup` when one passed the checks. Write the meal minutes as a multiple of 5, and the target arrival on a 5-minute mark, for example 12:30, not 12:32.

### 5. Run the checklist
Open `references/checklist.md`. Mark items M1 and M2 with PASS, N/A or UNCHECKED. Give a reason of one line for each item.

## Answer a person
When a person asked for this directly, answer in plain words. Do not show the TRIP-MEALS block, change lines or checklist ids, unless the person asks for them.

For each meal window, in time order, give:
- the day, the meal and the time, for example "Saturday lunch, about 12:30"
- the area, and why there: for example "near the SS Great Britain, your stop before lunch"
- the main place: its name, the hours on the date, the time to allow with the queue, and how to book. Add one line on the setting and the food.
- the backup place, in one line

Then say what you could not check, in plain words. Example: "I could not check the Sunday hours of Pasta Loco. Phone them before you go."

When the person has a plan that a tool will rebuild, for example a `trip-route` plan, offer to add the meal stops to it.

## Return a block
When a caller skill ran this skill, return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

Write one `add` line in `Changes` for each `main` place. The line uses the change line format of `trip-route`:

```
add | <place name and town> | <day number> | <meal minutes, with the queue> | <HH:MM target arrival>
```

When a meal window has no place, mark M1 UNCHECKED for that window, with the reason.

```
TRIP-MEALS
STATUS: <one of: PICKED, NONE, UNCHECKED>
Windows:
- <day number> | <one of: breakfast, lunch, dinner> | <HH:MM–HH:MM> | <area>
Places:
- <day number> | <one of: breakfast, lunch, dinner> | <one of: main, backup> | <place name and town> | open <HH:MM–HH:MM> | <meal minutes> min | queue <minutes or unknown> | booking <how, or none> | <one line on the setting and the food>
Changes:
- add | <place name and town> | <day number> | <meal minutes> | <HH:MM>
Checklist:
- <item id> | <one of: PASS, N/A, UNCHECKED> | <reason>
```

STATUS values:
- `PICKED`: each meal window has a `main` place or an UNCHECKED M1 line. `Changes` has one `add` line for each `main` place.
- `NONE`: no day covers a meal window.
- `UNCHECKED`: no web search tool was available. `Windows` lists the meal windows. `Places` and `Changes` are `- none`.

Done when STATUS has one of these three values, and the answer or the block agrees with that value.
