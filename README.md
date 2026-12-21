# Lighthouse Keeper Simulator

A Python terminal-based survival simulation where you take on the role of a lighthouse keeper. Your job is to guide ships safely through dangerous waters, manage your oil supply, control your fatigue, and survive 30 nights.

## Features

- **Dynamic Weather:** Clear, cloudy, and stormy conditions influence ship traffic and wreck risk.
- **Resource Management:** Manage your oil supply and fatigue throughout the 30-night shift.
- **Player Actions:** Choose how to operate the lighthouse each night.
- **Random Events:** Unexpected events can help or hinder your progress.
- **Ship Tracking:** Track ships saved and wrecked, both nightly and over the entire shift.
- **Sailor Rescues:** Rescue stranded sailors and earn additional points.
- **Delivery Boat:** Receive additional oil every 10 nights if no ships were wrecked that night.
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

### Random Events

Starting on night 4, there is a 30% chance of a random event occurring each night. Events are generated when a new night begins and take effect before you choose your action.

| Event | Effect |
|---|---|
| Fog Bank | Shipwreck risk increases by 1.5×. |
| Calm Seas | Shipwreck risk decreases by 0.5×. |
| Supply Cache | Gain 15 oil. |
| Lamp Trouble | Lose 10 oil if you have enough available; otherwise, shipwreck risk increases by 1.5×. |
| Stranded Sailor | Rescue a sailor, gain 1 sailor saved, and receive 10 fatigue. |
| Quiet Night | Recover 10 fatigue. |

### Oil Deliveries

A delivery boat attempts to reach the lighthouse every 10 nights.

- The delivery boat brings 40 oil.
- The delivery is only successful if no ships were wrecked that night.
- Oil cannot exceed 100.

## Winning and Losing

**Victory:** Survive all 30 nights.

**Game Over:**
- Fatigue reaches 100.
- Oil reaches 0.

## Final Score

At the end of the shift, your performance is calculated using:

`Final Score = Ships Saved - (3 × Ships Wrecked) + (5 × Sailors Saved)`

Your score rewards successful ship guidance and sailor rescues while penalizing shipwrecks.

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

The test suite covers fatigue boundaries, weather-based wreck risk, high-fatigue risk adjustments, nightly statistics, event generation, and event effects.

## Project Files

- `lighthouse.py` - Game logic, player actions, events, and gameplay.
- `config.py` - Game balance constants and configuration.
- `test_lighthouse.py` - Unit tests.
- `README.md` - Project documentation.