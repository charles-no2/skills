---
name: trip-meals
description: Find each meal window that a trip plan covers, and pick 1 or 2 named places to eat for each window. Each place must fit the time, the route and the atmosphere the traveller wants. Return one TRIP-MEALS block with fixed keys, with change lines that trip-route uses to add the meal stops. Use when trip-planning has a first plan from trip-route, or the user says "trip-meals" or "find a place to eat on this route".
compatibility: Needs a web search tool. Without one, the skill returns the meal windows and no places.
---

# Trip meals

Pick the meal stops for a trip. This skill does not edit plan files. It returns change lines, and `trip-route` adds the stops.

Terms in this file:
- A **meal window** is a usual meal time that the plan covers: breakfast 07:00–09:00, lunch 12:00–14:00 or dinner 18:00–20:00.
- **Meal examples** are places where the traveller likes to eat. They show the atmosphere the traveller wants.

## Input
- **TRIP-INTENT:** the block from `trip-intent`. This skill uses `Meal style`, `Meal examples`, `Base` and `Days`.
- **TRIP-ROUTE:** the block from `trip-route`. This skill reads each plan file in `Days`.

## Steps

### 1. Find the meal windows
For each day, compare the day's time window with the three meal windows. A day covers a meal window when the day's window and the meal window overlap by 30 min or more. For each meal window that a day covers, read the plan file of that day. Find the first stop or leg whose time is in the meal window. Record the town or area of that stop or leg. When that area has no places to eat, use the next stop in the meal window, or the nearest town on the route.

When no day covers a meal window, return STATUS NONE.

### 2. Search for places
For each meal window, search the web for 2 or 3 named places in that area. Use the `Meal style`:
- `quick casual`: a place where a meal takes about 30–35 min.
- `sit-down`: a restaurant with table service.
- `packed`: a place to sit and eat food that the traveller brings, for example a park or a bench with a view.

If you have no web search tool, return STATUS UNCHECKED. List the meal windows, and give no places. Never write a place that you did not find in a search.

### 3. Check each place
For each place, check these four things on the date of the trip:
1. **The hours.** The place is open for the whole meal: arrival plus the meal time is before the closing time.
2. **The time.** The meal fits the plan. A popular place that takes no bookings can have a 45 min queue. Add the queue to the meal time.
3. **The booking.** Record whether the place needs a booking, and how to make it.
4. **The setting.** When `Meal examples` is not `none`, compare the place with the examples. Use photos and reviews. Compare the atmosphere, the food quality and the setting, not the keywords on the menu. Examples of a bad match:
   - A café that sells sandwiches does not match a lively brunch diner.
   - A casual menu in a room that feels like a pub or a fine-dining restaurant does not match a liking for street food.

Remove each place that fails a check. When no place in a meal window passes, search once more. When still no place passes, write no place for that window. Mark A4 UNCHECKED for that window, with the reason.

### 4. Choose the places
For each meal window, choose the best place as `main`. Choose a second place as `backup` when one passed the checks. Write one `add` change line for each `main` place. Write the meal minutes as a multiple of 5, and the target arrival on a 5-minute mark, for example 12:30, not 12:32. Use the change line format of `trip-route`:

```
add | <place name and town> | <day number> | <meal minutes, with the queue> | <HH:MM target arrival>
```

### 5. Run the checklist
Open `references/checklist.md`. Mark items A4 and C7 with PASS, N/A or UNCHECKED. Give a reason of one line for each item.

## Return
Return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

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
- `PICKED`: each meal window has a `main` place or an UNCHECKED A4 line. `Changes` has one `add` line for each `main` place.
- `NONE`: no day covers a meal window.
- `UNCHECKED`: no web search tool was available. `Windows` lists the meal windows. `Places` and `Changes` are `- none`.

Done when STATUS has one of these three values and the block agrees with that value.
