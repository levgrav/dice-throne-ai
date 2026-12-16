from dice_throne_game.game import *
from dice_throne_game.score_tables import *
from agents.agent import *
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from results.evaluate import eval_all

eval_all("results/results.csv")