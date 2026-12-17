from dice_throne_game.game import *
from dice_throne_game.score_tables import *
from agents.agent import *
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from results.evaluate import *

from sys import argv

if "sizes" in argv:
  eval_sizes("results/results_sizes.csv")

if "realistic" in argv:
  eval_realistic("results/results_realistic.csv")

if "mcts_n" in argv:
  eval_mcts_N("results/results_mcts_n.csv")