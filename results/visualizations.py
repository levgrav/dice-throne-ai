"""Create readable charts for the Dice Throne AI benchmark results.

The benchmark fields come from ``results/evaluate.py``:

* ``n``: number of dice in a game.
* ``d``: number of die-face/count buckets in the state representation.
* ``r``: number of rerolls available.
* ``N``: MCTS simulations performed for each action decision.
* ``score_mn`` / ``score_sd``: mean and sample standard deviation of the
  normalized final score. Scores are in the interval [0, 1].
* ``ex_time``: wall-clock time for the complete batch of ``score_ss`` games.
* ``stime_mn``: mean agent-construction/setup time per game.
* ``atime_mn``: mean time per action decision. ``atime_ss`` is the number of
  decisions, so it is not necessarily equal to the number of games.

Run from the repository root with::

    python results/visualizations.py

PNG charts are written to ``results/plots``. The MCTS CSV has both ``N`` and
``n`` columns; the loader handles them without losing either field.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize


ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "plots"

AGENT_COLORS = {
    "Random_Agent": "#4C78A8",
    "DP_Agent": "#F58518",
    "MCTS_Agent": "#54A24B",
}

TABLE_COLORS = {
    "Random_Score_Table": "#7A5195",
    "Sum_Score_Table": "#E45756",
    "Realistic_Score_Table": "#72B7B2",
}

NUMERIC_COLUMNS = [
    "N", "n", "d", "r", "ex_time", "stime_ss", "stime_mn", "stime_sd",
    "atime_ss", "atime_mn", "atime_sd", "score_ss", "score_mn", "score_sd",
]


def agent_name(value: str) -> str:
    return value.removesuffix("_Agent")


def table_name(value: str) -> str:
    return value.removesuffix("_Score_Table")


def load_results(path: Path, *, duplicate_n_header: bool = False) -> pd.DataFrame:
    """Load a result CSV, including the intentionally distinct N and n fields."""
    if duplicate_n_header:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.reader(handle)
            header = next(reader)
            rows = list(reader)
        data = pd.DataFrame(rows, columns=header)
    else:
        data = pd.read_csv(path)

    for column in NUMERIC_COLUMNS:
        if column in data:
            data[column] = pd.to_numeric(data[column], errors="coerce")
    return data


def add_derived_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Add metrics with explicit denominators and human-friendly units."""
    data = data.copy()
    data["elapsed_per_game"] = data["ex_time"] / data["score_ss"]
    data["setup_ms_per_game"] = data["stime_mn"] * 1_000
    data["action_ms_per_decision"] = data["atime_mn"] * 1_000
    data["score"] = data["score_mn"]
    return data


def style_axes(ax: plt.Axes) -> None:
    ax.grid(True, alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)


def finish_figure(fig: plt.Figure, output: Path, filename: str) -> None:
    fig.savefig(output / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_realistic(data: pd.DataFrame, output: Path) -> None:
    """Plot agent quality and the three different runtime measures."""
    data = add_derived_columns(data)
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), constrained_layout=True)

    for agent, frame in data.groupby("agent", sort=False):
        frame = frame.sort_values("r")
        color = AGENT_COLORS[agent]
        label = agent_name(agent)
        axes[0, 0].errorbar(frame["r"], frame["score"], yerr=frame["score_sd"],
                             marker="o", capsize=3, label=label, color=color)
        axes[0, 1].plot(frame["r"], frame["elapsed_per_game"], marker="o", label=label, color=color)
        axes[1, 0].plot(frame["r"], frame["setup_ms_per_game"], marker="o", label=label, color=color)
        axes[1, 1].plot(frame["r"], frame["action_ms_per_decision"], marker="o", label=label, color=color)

    panels = [
        ("Mean score by reroll budget",
         "Mean normalized final score (0–1)", False),
        ("Elapsed time per game", "Seconds per game", True),
        ("Agent setup time", "Milliseconds per game", True),
        ("Action-selection time", "Milliseconds per decision", True),
    ]
    for ax, (title, ylabel, log_scale) in zip(axes.flat, panels):
        ax.set_title(title)
        ax.set_xlabel("Rerolls available (r)")
        ax.set_ylabel(ylabel)
        if log_scale:
            ax.set_yscale("log")
        style_axes(ax)
    axes[0, 0].set_ylim(0, 1)
    axes[0, 0].legend(frameon=False)
    fig.suptitle("Realistic score-table benchmark\nError bars show ±1 sample standard deviation across games",
                 fontsize=16)
    finish_figure(fig, output, "realistic_benchmark.png")


def plot_mcts_scaling(data: pd.DataFrame, output: Path) -> None:
    """Plot MCTS quality and runtime versus simulations, aggregated by reroll."""
    data = add_derived_columns(data)
    summary = data.groupby("N", as_index=False).agg(
        score=("score", "mean"),
        score_low=("score", "min"),
        score_high=("score", "max"),
        elapsed_per_game=("elapsed_per_game", "mean"),
        action_ms_per_decision=("action_ms_per_decision", "mean"),
    ).sort_values("N")

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5), constrained_layout=True)
    x = summary["N"]
    axes[0].plot(x, summary["score"], marker="o", color=AGENT_COLORS["MCTS_Agent"])
    axes[0].fill_between(x, summary["score_low"], summary["score_high"], alpha=0.2,
                         color=AGENT_COLORS["MCTS_Agent"], label="Range across reroll budgets")
    axes[1].plot(x, summary["elapsed_per_game"], marker="o", color="#7A5195")
    axes[2].plot(x, summary["action_ms_per_decision"], marker="o", color="#EF5675")

    panels = [
        ("MCTS score", "Mean normalized final score (0–1)", False),
        ("MCTS cost", "Elapsed seconds per game", True),
        ("Decision cost", "Milliseconds per action decision", True),
    ]
    for ax, (title, ylabel, log_scale) in zip(axes, panels):
        ax.set_title(title)
        ax.set_xlabel("Simulations per decision (N)")
        ax.set_ylabel(ylabel)
        ax.set_xscale("log", base=2)
        if log_scale:
            ax.set_yscale("log")
        style_axes(ax)
    axes[0].set_ylim(0, 1)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("MCTS simulation-count scaling (averaged over reroll budgets)", fontsize=16)
    finish_figure(fig, output, "mcts_scaling.png")


def plot_mcts_scores_by_roll(data: pd.DataFrame, output: Path) -> None:
    """Use small multiples instead of an unreadable eight-line score plot."""
    data = add_derived_columns(data)
    fig, axes = plt.subplots(2, 4, figsize=(16, 7), sharex=True, sharey=True, constrained_layout=True)
    for ax, (roll, frame) in zip(axes.flat, data.groupby("r", sort=True)):
        frame = frame.sort_values("N")
        ax.plot(frame["N"], frame["score"], marker="o", color=AGENT_COLORS["MCTS_Agent"])
        ax.set_title(f"r = {int(roll)}")
        ax.set_xscale("log", base=2)
        ax.set_ylim(0, 1)
        ax.set_xlabel("N simulations")
        ax.set_ylabel("Score (0–1)")
        style_axes(ax)
    fig.suptitle("MCTS score response by reroll budget", fontsize=16)
    finish_figure(fig, output, "mcts_scores_by_roll.png")


def plot_size_heatmaps(data: pd.DataFrame, output: Path) -> None:
    """Show score as n-by-d heatmaps, one panel for each agent/table pair."""
    data = add_derived_columns(data)
    pairs = [(agent, table) for agent in data["agent"].unique() for table in data["score_table"].unique()]
    fig, axes = plt.subplots(3, 2, figsize=(12, 15), constrained_layout=True)
    norm = Normalize(vmin=0, vmax=1)
    image = None

    for ax, (agent, table) in zip(axes.flat, pairs):
        subset = data[(data["agent"] == agent) & (data["score_table"] == table)]
        matrix = subset.pivot_table(index="d", columns="n", values="score", aggfunc="mean")
        matrix = matrix.sort_index().sort_index(axis=1)
        image = ax.imshow(matrix.to_numpy(), origin="lower", aspect="auto", norm=norm, cmap="viridis")
        ax.set_xticks(np.arange(len(matrix.columns)), labels=[int(v) for v in matrix.columns])
        ax.set_yticks(np.arange(len(matrix.index)), labels=[int(v) for v in matrix.index])
        ax.set_xlabel("Number of dice (n)")
        ax.set_ylabel("Face/count buckets (d)")
        ax.set_title(f"{agent_name(agent)} - {table_name(table)}")
        for row in range(len(matrix.index)):
            for column in range(len(matrix.columns)):
                value = matrix.iloc[row, column]
                ax.text(column, row, f"{value:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if value < 0.65 else "black")
    fig.colorbar(image, ax=axes, label="Mean normalized final score (0–1)", shrink=0.65)
    fig.suptitle("Game-size score maps (averaged over reroll budgets)", fontsize=16)
    finish_figure(fig, output, "size_score_heatmaps.png")


def plot_size_scaling(data: pd.DataFrame, output: Path) -> None:
    """Plot readable summaries across game size instead of dozens of lines."""
    data = add_derived_columns(data)
    summary = data.groupby(["score_table", "agent", "n"], as_index=False).agg(
        score=("score", "mean"),
        elapsed_per_game=("elapsed_per_game", "mean"),
        setup_ms_per_game=("setup_ms_per_game", "mean"),
        action_ms_per_decision=("action_ms_per_decision", "mean"),
    )

    fig, axes = plt.subplots(2, 2, figsize=(13, 9), constrained_layout=True)
    for (table, agent), frame in summary.groupby(["score_table", "agent"], sort=True):
        frame = frame.sort_values("n")
        label = f"{agent_name(agent)} - {table_name(table)}"
        color = AGENT_COLORS[agent]
        linestyle = "-" if table == "Random_Score_Table" else "--"
        for ax, metric in [
            (axes[0, 0], "score"),
            (axes[0, 1], "elapsed_per_game"),
            (axes[1, 0], "setup_ms_per_game"),
            (axes[1, 1], "action_ms_per_decision"),
        ]:
            ax.plot(frame["n"], frame[metric], marker="o", color=color, linestyle=linestyle, label=label)

    panels = [
        ("Mean score by game size", "Normalized final score (0–1)", False),
        ("Elapsed time by game size", "Seconds per game", True),
        ("Setup time by game size", "Milliseconds per game", True),
        ("Action time by game size", "Milliseconds per decision", True),
    ]
    for ax, (title, ylabel, log_scale) in zip(axes.flat, panels):
        ax.set_title(title)
        ax.set_xlabel("Number of dice (n)")
        ax.set_ylabel(ylabel)
        if log_scale:
            ax.set_yscale("log")
        style_axes(ax)
    axes[0, 0].set_ylim(0, 1)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.02),
               ncol=3, frameon=False, fontsize=9)
    fig.suptitle("Game-size scaling (averaged over face counts and reroll budgets)", fontsize=16)
    finish_figure(fig, output, "size_scaling.png")


def plot_size_total_time(data: pd.DataFrame, output: Path) -> None:
    """Compare elapsed time per game against n, r, and d."""
    data = add_derived_columns(data)
    labels = {
        "n": "Number of dice (n)",
        "r": "Rerolls available (r)",
        "d": "Face/count buckets (d)",
    }
    summaries = {
        variable: data.groupby(["score_table", "agent", variable], as_index=False)
        .agg(elapsed_per_game=("elapsed_per_game", "mean"))
        .sort_values(variable)
        for variable in labels
    }

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5), sharey=True,
                             constrained_layout=True)
    for ax, (variable, xlabel) in zip(axes, labels.items()):
        summary = summaries[variable]
        for (table, agent), frame in summary.groupby(["score_table", "agent"], sort=True):
            label = f"{agent_name(agent)} - {table_name(table)}"
            color = AGENT_COLORS[agent]
            linestyle = "-" if table == "Random_Score_Table" else "--"
            ax.plot(frame[variable], frame["elapsed_per_game"], marker="o",
                    color=color, linestyle=linestyle, label=label)
        ax.set_title(f"Elapsed time per game vs. {variable}")
        ax.set_xlabel(xlabel)
        if variable == "r":
            ax.set_xticks(sorted(summary[variable].unique()))
        ax.set_yscale("log")
        style_axes(ax)

    axes[0].set_ylabel("Elapsed time per game (seconds)")
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center", bbox_to_anchor=(0.5, 0.01),
               ncol=3, frameon=False, fontsize=9)
    fig.suptitle(
        "Elapsed time per game versus game variables",
        fontsize=15,
    )
    finish_figure(fig, output, "size_total_time_vs_variables.png")


def plot_size_score_vs_variables(data: pd.DataFrame, output: Path) -> None:
    """Compare mean score against n, r, and d."""
    data = add_derived_columns(data)
    labels = {
        "n": "Number of dice (n)",
        "r": "Rerolls available (r)",
        "d": "Face/count buckets (d)",
    }
    summaries = {
        variable: data.groupby(["score_table", "agent", variable], as_index=False)
        .agg(score=("score", "mean"))
        .sort_values(variable)
        for variable in labels
    }

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5), sharey=True,
                             constrained_layout=True)
    for ax, (variable, xlabel) in zip(axes, labels.items()):
        summary = summaries[variable]
        for (table, agent), frame in summary.groupby(["score_table", "agent"], sort=True):
            label = f"{agent_name(agent)} - {table_name(table)}"
            color = AGENT_COLORS[agent]
            linestyle = "-" if table == "Random_Score_Table" else "--"
            ax.plot(frame[variable], frame["score"], marker="o",
                    color=color, linestyle=linestyle, label=label)
        ax.set_title(f"Score vs. {variable}")
        ax.set_xlabel(xlabel)
        if variable == "r":
            ax.set_xticks(sorted(summary[variable].unique()))
        ax.set_ylim(0, 1)
        style_axes(ax)

    axes[0].set_ylabel("Mean normalized final score (0–1)")
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center", bbox_to_anchor=(0.5, 0.01),
               ncol=3, frameon=False, fontsize=9)
    fig.suptitle(
        "Mean score versus game variables",
        fontsize=15,
    )
    finish_figure(fig, output, "size_score_vs_variables.png")


def plot_matching_table_comparison(
    sizes: pd.DataFrame, realistic: pd.DataFrame, output: Path
) -> None:
    """Compare score tables at the overlapping n=5, d=6 problem size."""
    columns = ["agent", "score_table", "r", "score_mn", "score_sd", "ex_time", "score_ss",
               "elapsed_per_game"]
    sizes = add_derived_columns(sizes)
    realistic = add_derived_columns(realistic)
    sizes = sizes[
        (sizes["n"] == 5) & (sizes["d"] == 6) & (sizes["r"] <= 5)
    ][columns]
    realistic = realistic[
        (realistic["n"] == 5) & (realistic["d"] == 6) & (realistic["r"] <= 5)
    ][columns]
    data = pd.concat([sizes, realistic], ignore_index=True)

    agents = [agent for agent in AGENT_COLORS if agent in data["agent"].unique()]
    tables = ["Random_Score_Table", "Sum_Score_Table", "Realistic_Score_Table"]
    fig, axes = plt.subplots(2, len(agents), figsize=(15, 8), sharex=True,
                             constrained_layout=True)

    for column, agent in enumerate(agents):
        score_ax = axes[0, column]
        time_ax = axes[1, column]
        subset = data[data["agent"] == agent]
        for table in tables:
            frame = subset[subset["score_table"] == table].sort_values("r")
            if frame.empty:
                continue
            label = table_name(table)
            color = TABLE_COLORS[table]
            score_ax.errorbar(frame["r"], frame["score_mn"], yerr=frame["score_sd"],
                              marker="o", capsize=3, color=color, label=label)
            time_ax.plot(frame["r"], frame["elapsed_per_game"], marker="o",
                         color=color, label=label)

        score_ax.set_title(agent_name(agent))
        score_ax.set_ylim(0, 1)
        score_ax.set_ylabel("Mean score (0–1)\n±1 SD")
        time_ax.set_yscale("log")
        time_ax.set_xlabel("Rerolls available (r)")
        time_ax.set_ylabel("Elapsed seconds per game")
        time_ax.set_xticks(range(1, 6))
        style_axes(score_ax)
        style_axes(time_ax)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.01),
               ncol=3, frameon=False)
    fig.suptitle("Score-table comparison at matching problem size (n=5, d=6)",
                 fontsize=16)
    finish_figure(fig, output, "matching_table_comparison.png")


def plot_realistic_options(data: pd.DataFrame, output: Path) -> None:
    """Generate several alternative views of the realistic benchmark."""
    data = add_derived_columns(data)

    # Score and uncertainty versus reroll budget.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    for agent, frame in data.groupby("agent", sort=False):
        frame = frame.sort_values("r")
        color = AGENT_COLORS[agent]
        label = agent_name(agent)
        axes[0].plot(frame["r"], frame["score"], marker="o", label=label, color=color)
        axes[1].plot(frame["r"], frame["score_sd"], marker="o", label=label, color=color)
    axes[0].set_title("Mean score vs. reroll budget")
    axes[0].set_ylabel("Mean normalized final score (0–1)")
    axes[1].set_title("Score variability vs. reroll budget")
    axes[1].set_ylabel("Score standard deviation")
    for ax in axes:
        ax.set_xlabel("Rerolls available (r)")
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False)
        style_axes(ax)
    finish_figure(fig, output, "realistic_score_and_variability.png")

    # Runtime components against one another.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    for agent, frame in data.groupby("agent", sort=False):
        color = AGENT_COLORS[agent]
        label = agent_name(agent)
        axes[0].plot(frame["setup_ms_per_game"], frame["action_ms_per_decision"],
                     marker="o", label=label, color=color)
        axes[1].plot(frame["elapsed_per_game"], frame["score"],
                     marker="o", label=label, color=color)
    axes[0].set_title("Setup time vs. action time")
    axes[0].set_xlabel("Setup milliseconds per game")
    axes[0].set_ylabel("Action milliseconds per decision")
    axes[1].set_title("Quality vs. total runtime")
    axes[1].set_xlabel("Elapsed seconds per game")
    axes[1].set_ylabel("Mean normalized final score (0–1)")
    axes[1].set_xscale("log")
    axes[1].set_ylim(0, 1)
    for _, row in data.iterrows():
        label = f"r={int(row['r'])}"
        axes[0].annotate(label, (row["setup_ms_per_game"], row["action_ms_per_decision"]),
                         textcoords="offset points", xytext=(4, 4), fontsize=8)
        axes[1].annotate(label, (row["elapsed_per_game"], row["score"]),
                         textcoords="offset points", xytext=(4, 4), fontsize=8)
    for ax in axes:
        ax.legend(frameon=False)
        style_axes(ax)
    finish_figure(fig, output, "realistic_runtime_tradeoffs.png")


def plot_mcts_options(data: pd.DataFrame, output: Path) -> None:
    """Generate alternative MCTS plots for quality, cost, and tradeoffs."""
    data = add_derived_columns(data)
    summary = data.groupby("N", as_index=False).agg(
        score=("score", "mean"),
        score_sd=("score_sd", "mean"),
        elapsed_per_game=("elapsed_per_game", "mean"),
        setup_ms_per_game=("setup_ms_per_game", "mean"),
        action_ms_per_decision=("action_ms_per_decision", "mean"),
    ).sort_values("N")

    # Each variable against simulations.
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), constrained_layout=True)
    series = [
        ("score", "Mean score (0–1)", "Mean score vs. simulations", False),
        ("score_sd", "Score standard deviation", "Score variability vs. simulations", False),
        ("elapsed_per_game", "Seconds per game", "Elapsed time vs. simulations", True),
        ("action_ms_per_decision", "Milliseconds per decision", "Action time vs. simulations", True),
    ]
    for ax, (column, ylabel, title, log_y) in zip(axes.flat, series):
        ax.plot(summary["N"], summary[column], marker="o", color="#4C78A8")
        ax.set_title(title)
        ax.set_xlabel("MCTS simulations per decision (N)")
        ax.set_ylabel(ylabel)
        ax.set_xscale("log", base=2)
        if log_y:
            ax.set_yscale("log")
        if column == "score":
            ax.set_ylim(0, 1)
        style_axes(ax)
    best = summary.loc[summary["score"].idxmax()]
    previous = summary.iloc[-2]
    gain = best["score"] - previous["score"]
    axes[0, 0].annotate(f"Best observed: {best['score']:.3f}\nN={int(best['N'])}",
                         (best["N"], best["score"]), textcoords="offset points",
                         xytext=(-75, 18), arrowprops={"arrowstyle": "->"}, fontsize=9)
    axes[0, 0].annotate(f"Last-step gain: {gain:.3f}",
                         (summary.iloc[-1]["N"], summary.iloc[-1]["score"]),
                         textcoords="offset points", xytext=(-125, -35), fontsize=8)
    fig.suptitle("MCTS variable relationships", fontsize=16)
    finish_figure(fig, output, "mcts_variable_relationships.png")

    # Direct quality/cost tradeoffs.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    axes[0].plot(summary["elapsed_per_game"], summary["score"], marker="o", color="#7A5195")
    axes[1].plot(summary["action_ms_per_decision"], summary["score"], marker="o", color="#EF5675")
    for ax, xlabel, title in [
        (axes[0], "Elapsed seconds per game", "Score vs. elapsed runtime"),
        (axes[1], "Action milliseconds per decision", "Score vs. action-selection cost"),
    ]:
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Mean normalized final score (0–1)")
        ax.set_xscale("log")
        ax.set_ylim(0, 1)
        style_axes(ax)
    finish_figure(fig, output, "mcts_quality_cost_tradeoffs.png")

    # Reroll budget as a second variable: separate score and runtime rows.
    fig, axes = plt.subplots(4, 4, figsize=(16, 13), sharex=True, constrained_layout=True)
    for column, (roll, frame) in enumerate(data.groupby("r", sort=True)):
        frame = frame.sort_values("N")
        panel_row = column // 4
        panel_column = column % 4
        score_ax = axes[panel_row, panel_column]
        runtime_ax = axes[panel_row + 2, panel_column]
        score_ax.plot(frame["N"], frame["score"], marker="o", color="#4C78A8")
        runtime_ax.plot(frame["N"], frame["elapsed_per_game"], marker="o", color="#F58518")
        score_ax.set_title(f"r = {int(roll)}")
        for ax in [score_ax, runtime_ax]:
            ax.set_xscale("log", base=2)
            ax.set_xlabel("N simulations")
            style_axes(ax)
        score_ax.set_ylim(0, 1)
        score_ax.set_ylabel("Score (0–1)")
        runtime_ax.set_yscale("log")
        runtime_ax.set_ylabel("Seconds/game")
    fig.suptitle("MCTS score and runtime by reroll budget", fontsize=16)
    finish_figure(fig, output, "mcts_score_runtime_by_roll.png")


def plot_size_options(data: pd.DataFrame, output: Path) -> None:
    """Generate multiple readable views of n, d, r, score, and runtime."""
    data = add_derived_columns(data)

    # Score versus number of dice. Small multiples avoid a 21-line legend.
    agents = ["Random_Agent", "DP_Agent", "MCTS_Agent"]
    tables = ["Random_Score_Table", "Sum_Score_Table"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9), sharex=True, sharey=True, constrained_layout=True)
    d_norm = Normalize(vmin=2, vmax=8)
    for row, table in enumerate(tables):
        for column, agent in enumerate(agents):
            ax = axes[row, column]
            subset = data[(data["score_table"] == table) & (data["agent"] == agent)]
            for dice, frame in subset.groupby("d", sort=True):
                line = frame.groupby("n", as_index=False)["score"].mean().sort_values("n")
                ax.plot(line["n"], line["score"], marker="o", alpha=0.85,
                        color=plt.cm.viridis(d_norm(dice)))
            ax.set_title(f"{agent_name(agent)} - {table_name(table)}")
            ax.set_xlabel("Number of dice (n)")
            ax.set_ylabel("Mean score (0–1)")
            ax.set_ylim(0, 1)
            style_axes(ax)
    fig.colorbar(ScalarMappable(norm=d_norm, cmap="viridis"), ax=axes,
                 label="Face/count buckets (d)", shrink=0.7)
    fig.suptitle("Score vs. dice count", fontsize=16)
    finish_figure(fig, output, "size_score_vs_dice.png")

    # Score versus face/count buckets. Again, one panel per agent/table.
    fig, axes = plt.subplots(2, 3, figsize=(15, 9), sharex=True, sharey=True, constrained_layout=True)
    n_norm = Normalize(vmin=2, vmax=8)
    for row, table in enumerate(tables):
        for column, agent in enumerate(agents):
            ax = axes[row, column]
            subset = data[(data["score_table"] == table) & (data["agent"] == agent)]
            for dice_count, frame in subset.groupby("n", sort=True):
                line = frame.groupby("d", as_index=False)["score"].mean().sort_values("d")
                ax.plot(line["d"], line["score"], marker="o", alpha=0.85,
                        color=plt.cm.plasma(n_norm(dice_count)))
            ax.set_title(f"{agent_name(agent)} - {table_name(table)}")
            ax.set_xlabel("Face/count buckets (d)")
            ax.set_ylabel("Mean score (0–1)")
            ax.set_ylim(0, 1)
            style_axes(ax)
    fig.colorbar(ScalarMappable(norm=n_norm, cmap="plasma"), ax=axes,
                 label="Number of dice (n)", shrink=0.7)
    fig.suptitle("Score vs. face/count buckets", fontsize=16)
    finish_figure(fig, output, "size_score_vs_buckets.png")

    # Runtime and quality on the same x variable, separated by table.
    summary = data.groupby(["score_table", "agent", "n"], as_index=False).agg(
        score=("score", "mean"),
        elapsed_per_game=("elapsed_per_game", "mean"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), constrained_layout=True)
    for ax, table in zip(axes, ["Random_Score_Table", "Sum_Score_Table"]):
        subset = summary[summary["score_table"] == table]
        for agent, frame in subset.groupby("agent", sort=True):
            frame = frame.sort_values("n")
            ax.plot(frame["elapsed_per_game"], frame["score"], marker="o",
                    color=AGENT_COLORS[agent], label=agent_name(agent))
            for _, row in frame.iloc[[0, -1]].iterrows():
                ax.annotate(f"n={int(row['n'])}", (row["elapsed_per_game"], row["score"]),
                            textcoords="offset points", xytext=(4, 4), fontsize=8)
        ax.set_title(f"{table_name(table)} quality vs. runtime")
        ax.set_xlabel("Elapsed seconds per game")
        ax.set_ylabel("Mean normalized final score (0–1)")
        ax.set_xscale("log")
        ax.set_ylim(0, 1)
        ax.legend(frameon=False)
        style_axes(ax)
    finish_figure(fig, output, "size_quality_vs_runtime.png")

    # Correlation overview of the numeric variables in the size experiment.
    data = add_derived_columns(data)
    numeric = data[["n", "d", "r", "elapsed_per_game", "stime_mn", "atime_mn", "score_mn"]].copy()
    numeric.columns = ["dice n", "buckets d", "rerolls r", "elapsed time/game", "setup time", "action time", "score"]
    correlation = numeric.corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8, 7), constrained_layout=True)
    image = ax.imshow(correlation, vmin=-1, vmax=1, cmap="coolwarm")
    ax.set_xticks(np.arange(len(correlation.columns)), labels=correlation.columns, rotation=45, ha="right")
    ax.set_yticks(np.arange(len(correlation.index)), labels=correlation.index)
    for row in range(len(correlation.index)):
        for column in range(len(correlation.columns)):
            ax.text(column, row, f"{correlation.iloc[row, column]:.2f}",
                    ha="center", va="center", fontsize=8)
    fig.colorbar(image, ax=ax, label="Pearson correlation")
    ax.set_title("Numeric-variable correlation map (size experiment)")
    fig.text(0.5, 0.01, "Pearson correlations are descriptive associations, not causal effects; values average over score tables and agents.",
             ha="center", fontsize=9)
    finish_figure(fig, output, "size_variable_correlations.png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Directory in which to save PNG charts")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    mcts = load_results(ROOT / "results_mcts_n.csv", duplicate_n_header=True)
    plot_mcts_scaling(mcts, args.output)
    plot_mcts_scores_by_roll(mcts, args.output)
    plot_mcts_options(mcts, args.output)
    realistic = load_results(ROOT / "results_realistic.csv")
    plot_realistic(realistic, args.output)
    plot_realistic_options(realistic, args.output)
    sizes = load_results(ROOT / "results_sizes.csv")
    plot_size_heatmaps(sizes, args.output)
    plot_size_scaling(sizes, args.output)
    plot_size_total_time(sizes, args.output)
    plot_size_score_vs_variables(sizes, args.output)
    plot_matching_table_comparison(sizes, realistic, args.output)
    plot_size_options(sizes, args.output)
    print(f"Wrote charts to {args.output.resolve()}")


if __name__ == "__main__":
    main()
