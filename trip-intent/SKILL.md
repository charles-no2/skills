---
name: trip-intent
description: Settle what a trip is and how this traveller wants to do it, before any search for stops. Collect the origin, destination, time window, travel mode, deadline, base, pace and meal style. Then find how people usually do this trip and settle the trip style, with the thought-experiment skill when there is a real choice. Return one TRIP-INTENT block with fixed keys. Use when trip-planning starts a trip, or the user says "trip-intent" or "settle the trip style".
compatibility: Needs a web search tool for step 3. Without one, the A5 check stays UNCHECKED.
---

# Trip intent

Settle the trip and the traveller. Do not search for stops, build routes or write plan files in this skill.

Terms in this file:
- `<skill-dir>` is the folder that holds this SKILL.md.
- The **traveller** is the person the trip is for. Ask the traveller, or the person who speaks for the traveller.
- A **live traveller** is a person who can answer questions in this session. A CI job, a scheduled job, or a caller that says "no one can answer" has no live traveller.
- **Energy** is how much walking, how early the starts and how much rest the traveller wants on this trip.
- **Dwell style** is how the traveller spends time at a place. `short-stop` means many short looks and side quests. `deep` means a few long visits.

## Input
- **Trip text:** the request as the traveller wrote it.
- **Answers** (optional): the answers the traveller gave to earlier questions from this skill.

## Steps

### 1. Read the saved preferences
Your environment can keep information between sessions, for example in a memory store, a preferences file or a project notes file. If it does, read the traveller's saved preferences from it. Examples: likes waterfalls, avoids crowds, wants short walks, likes slow mornings, explores in short bursts with side quests.

If the environment keeps no information, write `none` for `Saved preferences`.

### 2. Collect the trip inputs
Find each input in the trip text, the answers or the saved preferences. When an input is still missing and a live traveller exists, ask for it. Ask for all missing inputs in one message.

The trip needs these required inputs. If a required input is missing and no live traveller exists, return STATUS BLOCKED:
- the origin
- the destination, or the city for a city trip
- the start date and time, in the origin's local time
- the end date and time, in the destination's local time
- the travel mode: driving, walking, cycling or transit

Each input in this table has a default. If the input is missing and no live traveller exists, use the default. Then add the input to `Assumptions`.

| Input | What to ask | Default |
|---|---|---|
| Deadline | The one fixed time at the end of the trip, for example a return train, a flight or a check-in cut-off. | the end time |
| Base | The hotel, for an overnight trip. | none |
| Energy | Ask for each trip. Do not use the value from an earlier trip. | medium |
| Dwell style | Read it from the saved preferences. Ask only when the saved preferences hold no dwell style. | short-stop |
| Meal style | Packed lunch, quick casual (about 30–35 min) or sit-down. | quick casual |
| Meal examples | Places where the traveller likes to eat. They show the atmosphere the traveller wants. | none |
| Day windows | For a trip of 2 or more days: the start and end time of each day. | See the rule below. |

Default day windows:
- A trip of one day starts at the trip start time and ends at the trip end time.
- In a trip of 2 or more days, the first day starts at the trip start time. The last day ends at the trip end time.
- All other day starts are 09:30. All other day ends are 21:00, at the base.

Energy and dwell style are two separate settings (checklist item A1). Do not let one setting replace the other. A "relaxed" trip is about energy. A relaxed trip can still have many short stops.

### 3. Find how people usually do this trip
Search the web for how people usually travel from the origin to the destination, and what they go there for. Examine these three things:
- **The destination:** what it is known for, and the usual ways to spend time there. Typical trip styles are sightseeing and landmarks, history and heritage, food and markets, shopping, and nature and outdoors. Other styles are culture and museums, nightlife and events, and seasonal events such as Christmas markets.
- **The origin:** what the traveller already has at home. Give a higher rank to what the destination does better or only the destination has. Give a lower rank to what the origin already does better. Example: for a traveller from London, Bristol's general museums rank low, because London's museums are better. Bristol's harbour, Brunel's ship and Clifton rank high, because London has nothing like them.
- **The travel:** day trip or overnight, train and walk or car, and each part that needs a booking.

Write 2–5 different trip styles. For each style, give 2–3 anchor places. An anchor place is a place that shows the style. Also give what the style needs: walking, money, bookings and evening hours.

If you have no web search tool, write the styles from what you know. Then mark checklist item A5 UNCHECKED.

### 4. Settle the trip style
Use the first case in this list that applies:
1. **The traveller already said what they want, or one style is clearly the best fit.** Write the style. Write the reason in `Style reason`.
2. **Two or more styles are reasonable, and a live traveller exists.** Run the thought-experiment skill (`../thought-experiment/SKILL.md`). Give it these three inputs:
   - **Context:** the origin, the destination, the dates, the deadline, and the styles from step 3 with their anchor places.
   - **The proposed idea:** your best guess at the mix of styles for this traveller.
   - **Prior knowledge:** the saved preferences from step 1.

   The saved preferences help you write better guesses and choose the first case. Ask the cases all the same. A preference from an earlier trip can fail on this trip. Example: on the Bristol trip, the planner read "a relaxing trip" as long stays at fewer stops. The traveller wanted low walking with many short stops.

   These gaps are good to test: the share of each style, the energy for this trip, the evening plans and the budget. One case can settle several gaps. Example: "Assume Saturday is the harbour and Brunel's ship, and Sunday morning is two hours of shopping in Cabot Circus. Would you accept it?"
3. **Two or more styles are reasonable, and the thought-experiment skill is not installed.** Ask the traveller 1–3 short questions. Put a concrete case and your guess in each question.
4. **No live traveller exists.** Use the most common style, changed to agree with the saved preferences. Add the style to `Assumptions`.

Never answer a question from the thought-experiment skill yourself. Only the traveller answers.

### 5. Write the inputs for trip-route
- **Queries:** write one search query for each part of the settled style. For a city trip, put the city name in each query, for example `historic harbour Bristol`.
- **Weights:** write a JSON map from a keyword to a multiplier, for example `{"waterfall": 1.5, "hiking": 1.3, "museum": 0.6}`. A weight multiplies the value of each place whose type or name contains the keyword.
- **Skip:** list each place the traveller must not visit, with a reason. Example: Bristol Museum & Art Gallery, because London's museums are better.

Keep personal preferences out of the checklists. The checklists apply to every traveller.

### 6. Run the checklist
Open `references/checklist.md`. Mark items A1, A2, A3 and A5 with PASS, N/A or UNCHECKED. Give a reason of one line for each item.

### 7. Save the lasting preferences
Lasting preferences are the dwell style, the meal examples, and the types of place the traveller likes or avoids. Energy is not a lasting preference, because energy changes for each trip.

If your environment keeps information between sessions, save the new lasting preferences there. Also save each saved preference that an answer replaced.

If the environment keeps no information, write the lasting preferences in `Preferences to note`. The caller tells the traveller to note them for the next trip.

## Return
Return this block and nothing else. Write every key in this order. Write `none` for an empty value, and `- none` for an empty list. Do not add keys. Each list item uses ` | ` between its fields. `<one of: X, Y>` means: write exactly one of the listed values.

```
TRIP-INTENT
STATUS: <one of: SETTLED, BLOCKED>
Missing: <each required input that no source gave>, or none
Origin: <place>
Destination: <place or city>
Mode: <one of: driving, walking, cycling, transit>
Start: <YYYY-MM-DD HH:MM> <origin time zone>
End: <YYYY-MM-DD HH:MM> <destination time zone>
Days:
- <day number> | <YYYY-MM-DD> | <HH:MM start> | <HH:MM end> | <start place> | <end place>
Deadline: <the fixed item> at <YYYY-MM-DD HH:MM>
Deadline backup: <the next departure after the deadline> at <HH:MM>, or none
Base: <name and address>, or none
Bags first: <one of: yes, no, n/a>
Energy: <one of: low, medium, high>
Dwell style: <one of: short-stop, deep>
Meal style: <one of: packed, quick casual, sit-down>
Meal examples: <places>, or none
Trip style: <the settled mix of styles, in one line>
Style source: <one of: traveller, dominant, thought-experiment, questions, assumption>
Style reason: <one line>
Anchors:
- <place>
Skip:
- <place> | <reason>
Queries:
- <search text>
Weights: <JSON map>
Saved preferences: <the preferences from step 1>, or none
Preferences saved: <one of: yes, no>
Preferences to note: <the lasting preferences that the environment could not save>, or none
Checklist:
- <item id> | <one of: PASS, N/A, UNCHECKED> | <reason>
Assumptions:
- <input> | <value used>
```

`Bags first` values (checklist item A3):
- `yes`: the base adds 10 min or less to the route. The traveller leaves the bags at the base first.
- `no`: the base adds more than 10 min to the route.
- `n/a`: the trip has no base.

`Style source` values:
- `traveller`: the traveller said the style.
- `dominant`: one style was clearly the best fit.
- `thought-experiment`: the thought-experiment skill settled the style.
- `questions`: your direct questions settled the style.
- `assumption`: no live traveller existed.

Done when STATUS is SETTLED and each required input has a value. Also done when STATUS is BLOCKED and `Missing` names each missing required input.
