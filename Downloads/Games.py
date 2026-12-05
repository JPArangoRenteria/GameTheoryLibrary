#!/usr/bin/env python3
"""Pairwise iterated Prisoner's Dilemma strategy simulations."""

from __future__ import annotations

import random
from typing import Type

import matplotlib.pyplot as plt


class Player:
    """Base player with a cumulative score and previous action."""

    def __init__(self) -> None:
        self.score = 0
        self.last_action: str | None = None

    def choose_action(self, opponent: Player) -> str:
        raise NotImplementedError

    def update_score(self, reward: int) -> None:
        self.score += reward


class TitForTatPlayer(Player):
    def choose_action(self, opponent: Player) -> str:
        return "defect" if opponent.last_action == "defect" else "cooperate"


class RandomPlayer(Player):
    def choose_action(self, opponent: Player) -> str:
        return random.choice(("cooperate", "defect"))


class GrimTriggerPlayer(Player):
    def __init__(self) -> None:
        super().__init__()
        self.triggered = False

    def choose_action(self, opponent: Player) -> str:
        if opponent.last_action == "defect":
            self.triggered = True
        return "defect" if self.triggered else "cooperate"


class ForgivingTitForTatPlayer(Player):
    """Tit for Tat that has a 50% chance of forgiving a defection."""

    def choose_action(self, opponent: Player) -> str:
        if opponent.last_action == "defect" and random.random() < 0.5:
            return "cooperate"
        return "defect" if opponent.last_action == "defect" else "cooperate"


class RuthlessTitForTatPlayer(Player):
    def choose_action(self, opponent: Player) -> str:
        return "defect" if opponent.last_action == "defect" else "cooperate"


class SuperForgivingPlayer(Player):
    def choose_action(self, opponent: Player) -> str:
        return "cooperate"


class SuperUnForgivingPlayer(Player):
    def choose_action(self, opponent: Player) -> str:
        return "defect"


def play_round(player1: Player, player2: Player) -> None:
    """Play one simultaneous round and update both players."""
    action1 = player1.choose_action(player2)
    action2 = player2.choose_action(player1)

    payoffs = {
        ("cooperate", "cooperate"): (2, 2),
        ("cooperate", "defect"): (-1, 3),
        ("defect", "cooperate"): (3, -1),
        ("defect", "defect"): (0, 0),
    }
    reward1, reward2 = payoffs[(action1, action2)]
    player1.update_score(reward1)
    player2.update_score(reward2)
    player1.last_action = action1
    player2.last_action = action2


def run_simulation(
    player1_class: Type[Player],
    player2_class: Type[Player],
    rounds: int = 1000,
    simulations: int = 100,
) -> dict[str, int | float]:
    """Run independent matches and return wins, draws, and mean scores."""
    if rounds < 1 or simulations < 1:
        raise ValueError("rounds and simulations must both be positive")

    player1_wins = player2_wins = draws = 0
    total_score1 = total_score2 = 0

    for _ in range(simulations):
        player1, player2 = player1_class(), player2_class()
        for _ in range(rounds):
            play_round(player1, player2)

        total_score1 += player1.score
        total_score2 += player2.score
        if player1.score > player2.score:
            player1_wins += 1
        elif player2.score > player1.score:
            player2_wins += 1
        else:
            draws += 1

    return {
        "player1_wins": player1_wins,
        "player2_wins": player2_wins,
        "draws": draws,
        "player1_average_score": total_score1 / simulations,
        "player2_average_score": total_score2 / simulations,
    }


def plot_results(
    results: dict[str, int | float],
    player1_class: Type[Player],
    player2_class: Type[Player],
) -> None:
    """Save a chart showing match outcomes for a strategy pair."""
    labels = ["Player 1 Wins", "Player 2 Wins", "Draws"]
    values = [results["player1_wins"], results["player2_wins"], results["draws"]]

    plt.figure(figsize=(8, 4.5))
    plt.bar(labels, values, color=["#2e8b57", "#4169e1", "#f0a202"])
    plt.title(f"{player1_class.__name__} vs {player2_class.__name__}")
    plt.ylabel("Matches")
    plt.tight_layout()
    plt.savefig(f"{player1_class.__name__}_vs_{player2_class.__name__}.png", dpi=150)
    plt.close()


def main() -> None:
    player_classes: list[Type[Player]] = [
        TitForTatPlayer,
        RandomPlayer,
        GrimTriggerPlayer,
        ForgivingTitForTatPlayer,
        RuthlessTitForTatPlayer,
        SuperForgivingPlayer,
        SuperUnForgivingPlayer,
    ]

    for player1_class in player_classes:
        for player2_class in player_classes:
            results = run_simulation(player1_class, player2_class)
            print(
                f"{player1_class.__name__} vs {player2_class.__name__}: "
                f"{results['player1_wins']} wins / {results['player2_wins']} wins / "
                f"{results['draws']} draws; mean scores "
                f"{results['player1_average_score']:.1f} / "
                f"{results['player2_average_score']:.1f}"
            )
            plot_results(results, player1_class, player2_class)


if __name__ == "__main__":
    main()
