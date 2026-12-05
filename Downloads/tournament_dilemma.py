#!/usr/bin/env python3
"""Round-robin iterated Prisoner's Dilemma tournament with ELO rankings."""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Type

import matplotlib.pyplot as plt


class Player:
    def __init__(self) -> None:
        self.last_action: str | None = None
        self.score = 0
        self.elo_rating = 1200.0

    def update_score(self, reward: int) -> None:
        self.score += reward

    def choose_action(self, opponents: list[Player]) -> str:
        raise NotImplementedError

    def reset_for_match(self) -> None:
        self.score = 0
        self.last_action = None
        if hasattr(self, "triggered"):
            self.triggered = False
        if hasattr(self, "defect_count"):
            self.defect_count = 0


class HumanPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        print(f"\nYour current score: {self.score}")
        print("Opponents' last actions:")
        for i, opponent in enumerate(opponents, 1):
            action = opponent.last_action or "None (first round)"
            print(f"  Opponent {i} ({type(opponent).__name__}): {action}")
        while True:
            choice = input("Choose your action (c/cooperate or d/defect): ").lower().strip()
            if choice in ("c", "cooperate"):
                return "cooperate"
            if choice in ("d", "defect"):
                return "defect"
            print("Invalid choice. Enter 'c' or 'd'.")


class TitForTatPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect" if any(p.last_action == "defect" for p in opponents) else "cooperate"


class TitForTatMixedPlayer(Player):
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
    def __init__(self) -> None:
        super().__init__()
        self.triggered = False
        self.defect_count = 0

    def choose_action(self, opponents: list[Player]) -> str:
        self.defect_count += sum(p.last_action == "defect" for p in opponents)
        if self.defect_count >= 3:
            self.triggered = True
        return "defect" if self.triggered else "cooperate"


class ForgivingTitForTatPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        if not opponents:
            return "cooperate"
        cooperative_rate = sum(p.last_action == "cooperate" for p in opponents) / len(opponents)
        return "cooperate" if cooperative_rate >= 0.8 else "defect"


class RuthlessTitForTatPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect" if any(p.last_action == "defect" for p in opponents) else "cooperate"


class SuperForgivingPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "cooperate"


class SuperUnforgivingPlayer(Player):
    def choose_action(self, opponents: list[Player]) -> str:
        return "defect"


# Retain the prior class spelling as an alias for existing callers.
SuperUnForgivingPlayer = SuperUnforgivingPlayer


class ELOSystem:
    def __init__(self, k_factor: float = 32) -> None:
        self.k_factor = k_factor

    @staticmethod
    def expected_score(rating_a: float, rating_b: float) -> float:
        return 1 / (1 + 10 ** ((rating_b - rating_a) / 400))

    def update_ratings(self, player_a: Player, player_b: Player, score_a: float) -> None:
        expected_a = self.expected_score(player_a.elo_rating, player_b.elo_rating)
        expected_b = self.expected_score(player_b.elo_rating, player_a.elo_rating)
        player_a.elo_rating += self.k_factor * (score_a - expected_a)
        player_b.elo_rating += self.k_factor * ((1 - score_a) - expected_b)


def play_match(player1: Player, player2: Player, rounds: int = 100) -> float:
    """Play a match and return 1 for a win, 0.5 for a tie, or 0 for a loss."""
    if rounds < 1:
        raise ValueError("rounds must be positive")
    player1.reset_for_match()
    player2.reset_for_match()

    payoffs = {
        ("cooperate", "cooperate"): (3, 3),
        ("cooperate", "defect"): (0, 5),
        ("defect", "cooperate"): (5, 0),
        ("defect", "defect"): (1, 1),
    }
    for round_number in range(1, rounds + 1):
        # Both strategies choose from the previous round's actions.
        action1 = player1.choose_action([player2])
        action2 = player2.choose_action([player1])
        reward1, reward2 = payoffs[(action1, action2)]
        player1.update_score(reward1)
        player2.update_score(reward2)
        player1.last_action, player2.last_action = action1, action2

        if isinstance(player1, HumanPlayer) or isinstance(player2, HumanPlayer):
            print(
                f"Round {round_number}: {type(player1).__name__} ({action1}) vs "
                f"{type(player2).__name__} ({action2}) | "
                f"Scores: {player1.score} vs {player2.score}"
            )

    if player1.score > player2.score:
        return 1.0
    if player1.score < player2.score:
        return 0.0
    return 0.5


def run_tournament(
    player_classes: list[Type[Player]], include_human: bool = False, matches_per_pair: int = 5
) -> tuple[list[Player], dict[str, dict[str, int]]]:
    """Run a round robin and return player instances and aggregate results."""
    if matches_per_pair < 1:
        raise ValueError("matches_per_pair must be positive")

    players: list[Player] = [HumanPlayer()] if include_human else []
    players.extend(player_class() for player_class in player_classes)
    results: dict[str, dict[str, int]] = defaultdict(
        lambda: {"wins": 0, "losses": 0, "ties": 0, "total_score": 0}
    )
    elo_system = ELOSystem()
    total_matches = len(players) * (len(players) - 1) // 2 * matches_per_pair
    match_count = 0

    print("\n=== Starting Tournament ===")
    print(f"Players: {[type(player).__name__ for player in players]}")
    print(f"Matches per pair: {matches_per_pair}")

    for i, player1 in enumerate(players):
        for player2 in players[i + 1 :]:
            for match_number in range(1, matches_per_pair + 1):
                match_count += 1
                print(
                    f"\nMatch {match_count}/{total_matches}: "
                    f"{type(player1).__name__} vs {type(player2).__name__} "
                    f"(Game {match_number})"
                )
                outcome = play_match(player1, player2)
                elo_system.update_ratings(player1, player2, outcome)
                name1, name2 = type(player1).__name__, type(player2).__name__
                results[name1]["total_score"] += player1.score
                results[name2]["total_score"] += player2.score
                if outcome == 1.0:
                    results[name1]["wins"] += 1
                    results[name2]["losses"] += 1
                elif outcome == 0.0:
                    results[name2]["wins"] += 1
                    results[name1]["losses"] += 1
                else:
                    results[name1]["ties"] += 1
                    results[name2]["ties"] += 1
                print(f"Result: {name1} {player1.score} - {player2.score} {name2}")
                print(f"ELO: {name1} {player1.elo_rating:.1f}, {name2} {player2.elo_rating:.1f}")

    return players, results


def display_rankings(players: list[Player], results: dict[str, dict[str, int]]) -> None:
    print(f"\n{'=' * 68}\nFINAL TOURNAMENT RESULTS\n{'=' * 68}")
    print(f"{'Rank':<6}{'Player':<28}{'ELO':>9}{'W-L-T':>14}{'Total score':>15}")
    print("-" * 72)
    for rank, player in enumerate(sorted(players, key=lambda p: p.elo_rating, reverse=True), 1):
        name = type(player).__name__
        stats = results[name]
        record = f"{stats['wins']}-{stats['losses']}-{stats['ties']}"
        print(f"{rank:<6}{name:<28}{player.elo_rating:>9.1f}{record:>14}{stats['total_score']:>15}")


def plot_elo_ratings(players: list[Player]) -> None:
    names = [type(player).__name__ for player in players]
    ratings = [player.elo_rating for player in players]
    colors = ["#e76f51" if name == "HumanPlayer" else "#4169e1" for name in names]
    plt.figure(figsize=(max(9, len(players) * 1.1), 5.5))
    bars = plt.bar(names, ratings, color=colors)
    for bar, rating in zip(bars, ratings):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5, f"{rating:.0f}", ha="center")
    plt.axhline(1200, color="gray", linestyle="--", alpha=0.7, label="Starting ELO (1200)")
    plt.xlabel("Player")
    plt.ylabel("ELO rating")
    plt.title("Final Prisoner's Dilemma Tournament Ratings")
    plt.xticks(rotation=30, ha="right")
    plt.legend()
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.show()


def main() -> None:
    print("Welcome to the Prisoner's Dilemma strategy tournament.")
    player_classes: list[Type[Player]] = [
        TitForTatPlayer,
        TitForTatMixedPlayer,
        RandomPlayer,
        GrimTriggerPlayer,
        GrimTriggerMixPlayer,
        ForgivingTitForTatPlayer,
        RuthlessTitForTatPlayer,
        SuperForgivingPlayer,
        SuperUnforgivingPlayer,
    ]

    while True:
        human_input = input("\nParticipate as a human player? (y/n): ").lower().strip()
        if human_input in ("y", "yes"):
            include_human = True
            break
        if human_input in ("n", "no"):
            include_human = False
            break
        print("Please enter 'y' or 'n'.")

    while True:
        try:
            matches = int(input("Matches per pair (recommended: 3-5): "))
            if matches > 0:
                break
        except ValueError:
            pass
        print("Enter a positive whole number.")

    players, results = run_tournament(player_classes, include_human, matches)
    display_rankings(players, results)
    plot_elo_ratings(players)
    print("\nTournament complete.")


if __name__ == "__main__":
    main()
