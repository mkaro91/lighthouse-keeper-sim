# Lighthouse Keeper Simulator

A Python terminal-based survival simulation where you take on the role of a lighthouse keeper. Your job is to guide ships safely through dangerous waters, manage your oil supply, control your fatigue, and survive a 30-night shift.

## Features

- **Dynamic Weather:** Clear, cloudy, and stormy conditions influence ship traffic and shipwreck risk.
- **Resource Management:** Manage oil and fatigue throughout the 30-night shift.
- **Player Actions:** Choose how to operate the lighthouse each night.
- **Coastline Sectors:** Manage lighthouse coverage between North Rocks and South Channel.
- **Random Events:** Passive and choice-based events create unexpected challenges and opportunities.
- **Ship Tracking:** Track ships saved and wrecked, both nightly and over the entire shift.
- **Sailor Rescues:** Rescue stranded sailors and earn additional points.
- **Delivery Boat:** Receive additional oil every 10 nights if no ships were wrecked that night.
- **Supply Boat Upgrades:** Choose an upgrade after each successful delivery to improve your chances of survival.
- **Keeper's Log:** Generate atmospheric journal entries throughout the shift and save them to a text file.
- **High Scores:** Maintain a leaderboard of the five highest-scoring runs.
- **Scoring System:** Your final score rewards ships saved and sailors rescued while penalizing shipwrecks.

## Gameplay

Your objective is to survive 30 nights as a lighthouse keeper.

Each night, you receive information about the weather, approaching ships, your resources, and any random event. You must then choose how to operate the lighthouse.

### Player Actions

| Action | Oil Cost | Fatigue | Wreck Risk |
|---|---:|---:|---:|
| Bright Lamp | 8 | +12 | ×0.25 |
| Normal Watch | 5 | +8 | No change |
| Dim Lamp & Rest | 5 | -20 | ×2.5 |
| Signal Ships | 4 | +15 | ×0.1 |

Fatigue cannot fall below 0 or exceed 100.

### Weather Conditions

Weather determines the base shipwreck risk and the number of ships approaching each night.

| Weather | Base Wreck Risk | Ships Approaching |
|---|---:|---:|
| Clear | 2% | 2–4 |
| Cloudy | 8% | 1–3 |
| Stormy | 25% | 1–2 |

Storms become more likely as the 30-night shift progresses.

If fatigue exceeds 70, shipwreck risk is multiplied by 1.5.

### Coastline Sectors

Ships approach from two coastline sectors:

- **North Rocks**
- **South Channel**

The lighthouse illuminates one sector at a time. Ships approaching from the illuminated sector face normal wreck risk, while ships approaching from the unilluminated sector face double the risk.

You can change the light direction without consuming your nightly action.

Using **Signal Ships** reduces wreck risk for both sectors for that night.

### Random Events

Starting on night 4, there is a 30% chance of a random event occurring each night.

Events are generated when a new night begins and take effect before the player's next action.

#### Passive Events

| Event | Effect |
|---|---|
| Fog Bank | Shipwreck risk increases by 1.5×. |
| Calm Seas | Shipwreck risk decreases by 0.5×. |
| Supply Cache | Gain 15 oil. |
| Lamp Trouble | Lose 10 oil if you have more than 10 available; otherwise, shipwreck risk increases by 1.5×. |
| Stranded Sailor | Rescue a sailor, gain 1 sailor saved, and receive 10 fatigue. |
| Quiet Night | Recover 10 fatigue. |

#### Choice Events

Choice events require the player to make a decision before selecting their normal nightly action.

| Event | Option 1 | Option 2 |
|---|---|---|
| Stranded Fishing Boat | Spend 15 oil to save 2 sailors. | Keep your oil. |
| Failing Bell | Gain 10 fatigue to reduce wreck risk by 50%. | Increase wreck risk by 50%. |
| Damaged Supply Crate | Gain 15 oil at the cost of 10 fatigue. | Leave it behind. |
| Distress Signal | Spend 10 oil and gain 8 fatigue to save 2 sailors and reduce wreck risk by 50%. | Increase wreck risk by 50%. |

### Oil Deliveries and Upgrades

A delivery boat attempts to reach the lighthouse every 10 nights.

- The delivery boat brings 40 oil.
- The delivery is only successful if no ships were wrecked that night.
- Oil cannot exceed the current tank capacity.
- A successful delivery allows the player to select one upgrade.
- There are two possible upgrade opportunities during a successful 30-night run.

#### Available Upgrades

| Upgrade | Effect |
|---|---|
| Bigger Oil Tank | Increases maximum oil capacity to 130 and refills the tank. |
| Better Lens | Reduces base shipwreck risk by 15%. |
| Warm Quarters | Increases fatigue recovery from resting to 35. |
| Sturdy Lamp | Prevents Lamp Trouble from consuming oil or increasing wreck risk. |

Each upgrade can only be selected once per run.

### Keeper's Log

Throughout the shift, the lighthouse keeper records nightly journal entries.

Entries are generated based on the night's weather, events, and outcome, providing an atmospheric record of the keeper's experience.

At the end of the run, the journal is saved to:

`keeper_log.txt`

### High Scores

Completed and failed runs are recorded in a persistent leaderboard.

Each entry stores:

- Date
- Final score
- Ships saved
- Ships wrecked
- Upgrades earned

The leaderboard retains the five highest-scoring runs and is displayed after victory or defeat.

High scores are saved to:

`high_scores.json`

## Winning and Losing

**Victory:** Survive all 30 nights.

**Game Over:**
- Fatigue reaches 100.
- Oil reaches 0.

Manually quitting ends the current run without recording a high score.

## Final Score

Your final score is calculated using:

`Final Score = Ships Saved - (3 × Ships Wrecked) + (5 × Sailors Saved)`

Your score rewards successful ship guidance and sailor rescues while penalizing shipwrecks.

## Project Structure

The game uses separate managers to organize its core responsibilities.

| File | Responsibility |
|---|---|
| `lighthouse.py` | Main game logic, player actions, and simulation flow. |
| `config.py` | Game balance constants and configuration. |
| `event.py` | Event definitions, generation, choices, and event displays. |
| `resource_manager.py` | Oil and fatigue management. |
| `stat_manager.py` | Night progression, ship statistics, and scoring. |
| `upgrades.py` | Upgrade definitions, selection, and application. |
| `keeper_log.py` | Generates and saves nightly journal entries. |
| `high_scores.py` | Loads, records, sorts, and displays high scores. |
| `test_lighthouse.py` | Unit tests. |
| `test_sectors.py` | Coastline sector tests. |

## Installation

### Requirements

- Python 3.10 or newer
- No external dependencies required

### Run the Game

```bash
python lighthouse.py
```

## Running Tests

Run the unit tests with:

```bash
python -m unittest -v
```