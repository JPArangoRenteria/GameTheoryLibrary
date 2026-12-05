#!/usr/bin/env python3
"""Multi-player iterated Prisoner's Dilemma strategies and simulation."""

from __future__ import annotations

import random
from typing import Type

import matplotlib.pyplot as plt


class Player:
    def __init__(self) -> None:
        self.score = 0
        self.last_action: str | None = None

    def update_score(self, reward: int) -> None:
        self.score += reward

    def choose_action(self, opponents: list[Player]) -> str:
        raise NotImplementedError


class TitForTatPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect" if any(p.last_action == "defect" for p in opponents) else "cooperate"


class TitForTatPlayeMixed(Player):
    """Cooperate when at least as many opponents cooperated as defected."""

    def choose_action(self, opponents: list[Player]) -> str:
        defectors = sum(p.last_action == "defect" for p in opponents)
        cooperators = sum(p.last_action == "cooperate" for p in opponents)
        return "cooperate" if cooperators >= defectors else "defect"


class RandomPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return random.choice(("cooperate", "defect"))


class GrimTriggerPlayer(Player):
    def __init__(self) -> None:
        super().__init__()
        self.triggered = False

    def choose_action(self, opponents: list[Player]) -> str:
        if any(p.last_action == "defect" for p in opponents):
            self.triggered = True
        return "defect" if self.triggered else "cooperate"


class GrimTriggerMixPlayer(Player):
    """Trigger permanently after observing three opponent defections."""

    def __init__(self) -> None:
        super().__init__()
        self.defect_count = 0
        self.triggered = False

    def choose_action(self, opponents: list[Player]) -> str:
        self.defect_count += sum(p.last_action == "defect" for p in opponents)
        if self.defect_count >= 3:
            self.triggered = True
        return "defect" if self.triggered else "cooperate"


class ForgivingTitForTatPlayer(Player):
    """Cooperate when at least 80% of opponents last cooperated."""

    def choose_action(self, opponents: list[Player]) -> str:
        if not opponents:
            return "cooperate"
        cooperation_rate = sum(p.last_action == "cooperate" for p in opponents) / len(opponents)
        return "cooperate" if cooperation_rate >= 0.8 else "defect"


class RuthlessTitForTatPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect" if any(p.last_action == "defect" for p in opponents) else "cooperate"


class SuperForgivingPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "cooperate"


class SuperUnforgivingPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect"


# Preserve the alternate spelling used by older examples.
SuperUnForgivingPlayer = SuperUnforgivingPlayer


def play_round(players: list[Player]) -> None:
    """Play one round; every player chooses before any action is recorded.

    Each unordered pair plays one Prisoner's Dilemma. A player's round score is
    the sum of its payoffs against all other players.
    """
    if len(players) < 2:
        raise ValueError("a round requires at least two players")

    actions = [player.choose_action([other for other in players if other is not player]) for player in players]
    rewards = [0] * len(players)
    payoffs = {
        ("cooperate", "cooperate"): (2, 2),
        ("cooperate", "defect"): (-1, 3),
        ("defect", "cooperate"): (3, -1),
        ("defect", "defect"): (0, 0),
    }

    for i, action1 in enumerate(actions):
        for j in range(i + 1, len(players)):
            reward1, reward2 = payoffs[(action1, actions[j])]
            rewards[i] += reward1
            rewards[j] += reward2

    for player, action, reward in zip(players, actions, rewards):
        player.last_action = action
        player.update_score(reward)


def run_simulation(players: list[Player], rounds: int) -> None:
    if rounds < 1:
        raise ValueError("rounds must be positive")
    if len(players) < 2:
        raise ValueError("a simulation requires at least two players")
    for _ in range(rounds):
        play_round(players)


def plot_scores(players: list[Player]) -> None:
    names = [type(player).__name__ for player in players]
    scores = [player.score for player in players]
    plt.figure(figsize=(max(8, len(players) * 1.2), 5))
    plt.bar(names, scores, color="#4169e1")
    plt.xlabel("Players")
    plt.ylabel("Total score")
    plt.title("Multi-player Prisoner's Dilemma")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.show()


def plot_average_scores(player_classes: list[Type[Player]], num_simulations: int) -> None:
    if num_simulations < 1:
        raise ValueError("num_simulations must be positive")

    average_scores: dict[str, list[float]] = {cls.__name__: [] for cls in player_classes}
    for _ in range(num_simulations):
        for player_class in player_classes:
            players = [player_class(), player_class()]
            run_simulation(players, rounds=100)
            average_scores[player_class.__name__].append(sum(p.score for p in players) / len(players))

    plt.figure(figsize=(10, 6))
    for name, scores in average_scores.items():
        plt.plot(range(1, num_simulations + 1), scores, marker="o", label=name)
    plt.xlabel("Simulation")
    plt.ylabel("Mean score per player")
    plt.title("Strategy scores across independent simulations")
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    player_classes: list[Type[Player]] = [
        TitForTatPlayer,
        TitForTatPlayeMixed,
        RandomPlayer,
        GrimTriggerPlayer,
        GrimTriggerMixPlayer,
        ForgivingTitForTatPlayer,
        RuthlessTitForTatPlayer,
        SuperForgivingPlayer,
        SuperUnforgivingPlayer,
    ]
    plot_average_scores(player_classes, num_simulations=10)
