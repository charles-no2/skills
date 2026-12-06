# Planning checklist

The planning checklist has four sections. Each section belongs to the skill that runs it:

| Section | Items | Skill | File |
|---|---|---|---|
| A. Frame: before any search for stops | A1, A2, A3, A5 | `trip-intent` | `trip-intent/references/checklist.md` |
| A. Frame: meals | A4 | `trip-meals` | `trip-meals/references/checklist.md` |
| B. Shape of the day | B1–B8 | `trip-check` | `trip-check/references/checklist.md` |
| C. Each stop | C1–C6, C8 | `trip-check` | `trip-check/references/checklist.md` |
| C. Meal setting | C7 | `trip-meals` | `trip-meals/references/checklist.md` |
| D. Output | D1–D4 | `trip-planning` | this file |

The item ids stay the same in every file, so a reference such as "item B8" always means the same item.

Each item names the real planning mistake that it prevents.

---

## D. Output

- [ ] **D1. Show the checklist.** Show a short result from the return blocks of `trip-intent`, `trip-meals` and `trip-check`. List only the items that are CORRECTED, FAIL or UNCHECKED, with one line each. Then write "All other items pass".
- [ ] **D2. "Check on the day" list.** Show TRIP-CHECK `Check on the day`. It holds the viewpoint closures, the weather, the engineering works on the travel routes, and the backup train or route.
- [ ] **D3. Prep list.** Make the "Before you go" list from the plan, in these groups:
  - **Book or buy ahead:** tickets with timed entry, tables, trains and passes.
  - **Download:** a Google Maps offline area that includes every stop, the leaflet, and the transport app.
  - **Check before the day:** the times of services and events, and the engineering works.
  - **Pack:** clothes for the forecast and the ground, and the payment method for local transport.
  - **Check on the day:** the items from D2.

  Give each item a due label, for example "this week", "day before" or "morning".
- [ ] **D4. A pin for each stop and each station.** For each leg that is not a short walk, name the station or bus stop where the traveller boards, exits or transfers. Give each one a Google Maps link.
  Real mistake: the Bristol leaflet named the "Triangle West" and "Clifton Village" bus stops with no map link. The traveller could not find where to wait.
