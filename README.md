# Game Theory Library

Small, runnable Python experiments for exploring strategy and outcomes in the **iterated Prisoner’s Dilemma**. The project includes two-player simulations, a multi-player simulation, and a round-robin tournament with ELO ratings.

> This is an educational project: each script is a self-contained experiment, and the tournament script uses a different payoff matrix from the other simulations. See [Payoff models](#payoff-models).

## Contents

| File | What it does |
| --- | --- |
| [`Downloads/Games.py`](Downloads/Games.py) | Runs pairwise strategy matchups over repeated simulations and saves a win/draw chart for each matchup. |
| [`Downloads/Nprisonersdilemma.py`](Downloads/Nprisonersdilemma.py) | Runs a multi-player game where each player responds to the previous actions of all opponents. |
| [`Downloads/tournament_dilemma.py`](Downloads/tournament_dilemma.py) | Runs a round-robin tournament, optionally including a human player, and ranks strategies using ELO. |

## Getting started

Requires Python 3.9 or later and Matplotlib. Install the dependency and clone the repository:

```bash
python -m pip install -r requirements.txt
git clone https://github.com/JPArangoRenteria/GameTheoryLibrary.git
cd GameTheoryLibrary
```

Run a simulation from the repository root:

```bash
python Downloads/Games.py
python Downloads/Nprisonersdilemma.py
python Downloads/tournament_dilemma.py
```

`Games.py` writes matchup charts to the current directory. The other scripts display charts; the tournament also prompts for whether you want to play and how many matches each pair should play. Close the chart window to finish.

## Strategies

The simulations provide examples including Tit for Tat, Random, Grim Trigger, forgiving and ruthless variants, and always-cooperate / always-defect strategies. Each strategy chooses an action from the history available in its simulation; the multi-player version considers the previous action of every opponent.

## Payoff models

The scripts intentionally demonstrate different common payoff scales. Scores are meaningful within a given script, but should not be compared across scripts without accounting for their payoff matrix.

- `Games.py` and `Nprisonersdilemma.py`: mutual cooperation `(2, 2)`, unilateral defection `(3, -1)` for defector/cooperator, mutual defection `(0, 0)`.
- `tournament_dilemma.py`: mutual cooperation `(3, 3)`, unilateral defection `(5, 0)` for defector/cooperator, mutual defection `(1, 1)`.

## Notes

- Random strategies use Python’s standard random number generator, so results vary between runs.
- ELO ratings in the tournament are relative rankings for the matches played; they are not an absolute measure of strategy quality.
- Contributions and bug reports are welcome. When reporting a result, include the script, Python version, and steps to reproduce it.

## License

No license is currently specified. Unless a license is added, standard copyright restrictions apply; please contact the repository owner before reusing or distributing this code.
