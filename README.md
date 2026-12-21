# Lighthouse Keeper Simulator

A Python terminal-based survival simulation where you play as a lighthouse keeper responsible for guiding ships safely through dangerous waters.

## Objective

Survive 30 nights while managing your oil supply, fatigue, and the safety of passing ships.

Every decision has consequences. Use too much oil and your lamp goes out. Work too hard and fatigue will eventually overcome you. Make the wrong decisions during dangerous weather and ships may be lost.

## Game Mechanics

### Player Actions

Each night, you must choose one action:

| Action | Oil Cost | Fatigue Change | Wreck Risk |
|---|---:|---:|---:|
| Bright Lamp | 8 | +12 | ×0.25 |
| Normal Watch | 5 | +8 | No change |
| Dim Lamp & Rest | 5 | -20 | ×2.5 |
| Signal Ships | 4 | +15 | ×0.1 |

Actions affect your oil supply, fatigue, and the likelihood of ships surviving the night.

### Weather System

Weather is randomly generated each night. Three weather conditions are possible:

- **Clear:** 2% base shipwreck risk.
- **Cloudy:** 8% base shipwreck risk.
- **Stormy:** 25% base shipwreck risk.

Storms become increasingly likely as the 30-night challenge progresses. Ship traffic also depends on the weather.

### Fatigue System

Fatigue increases when performing demanding actions and decreases when resting.

- Fatigue cannot fall below 0.
- Fatigue cannot exceed 100.
- Fatigue above 70 increases shipwreck risk by 1.5×.
- Reaching 100 fatigue results in game over.

### Oil Supply

Oil is consumed when performing actions.

If your oil reaches 0, the lighthouse lamp goes out and the game ends.

A supply boat arrives every 10th night, provided no ships wrecked during that night. Successful deliveries restore 40 oil, up to a maximum of 100.

### Ship Traffic

Between 1 and 4 ships may approach each night, depending on weather:

- **Clear:** 2–4 ships.
- **Cloudy:** 1–3 ships.
- **Stormy:** 1–2 ships.

Each approaching ship has an independent chance of wrecking, determined by the current shipwreck risk.

### Random Events

Beginning on night 4, there is a 30% chance of a random event occurring each night.

Events are generated when a new night begins and their effects are applied before the player chooses an action.

Six events are possible:

| Event | Effect |
|---|---|
| Fog Bank | Increases shipwreck risk by 1.5× for the night. |
| Calm Seas | Reduces shipwreck risk by 0.5× for the night. |
| Supply Cache | Provides 15 additional oil. |
| Lamp Trouble | Costs 10 oil to fix. If insufficient oil is available, shipwreck risk increases by 1.5×. |
| Stranded Sailor | Rescuing a sailor adds 1 ship saved but increases fatigue by 10. |
| Quiet Night | Reduces fatigue by 10. |

### Victory & Defeat

**Victory:** Survive all 30 nights.

**Defeat:** Reach 100 fatigue or run out of oil.

Your final score is calculated using:

`Final Score = Ships Saved - (3 × Ships Wrecked)`

## Installation & Running

### Requirements

- Python 3.10 or newer.
- No external dependencies required.

### Running the Game

1. Clone or download the project.
2. Open a terminal in the project directory.
3. Run the following command:

```bash
python lighthouse.py
```

### Running Tests

The project includes automated unit tests using Python's built-in `unittest` framework.

Run the complete test suite with:

```bash
python -m unittest -v
```

The tests cover:

- Fatigue boundaries.
- Weather-based shipwreck risk.
- High-fatigue risk multipliers.
- Nightly statistics and lifetime totals.
- Random event generation.
- All six event effects.
