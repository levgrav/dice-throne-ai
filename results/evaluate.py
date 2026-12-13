import matplotlib
from agents.agent import Agent, Random_Agent
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from dice_throne_game.score_tables import Score_Table, Random_Score_Table
from dice_throne_game.game import Dice_Reroll_Problem

sample_size = 100

def evaluate(agent: Agent, problem: Dice_Reroll_Problem) -> float: 
  pass

def main():
  problem = Dice_Reroll_Problem(Random_Score_Table(), 5, 6, 2)

  rand = Random_Agent()
  dp = DP_Agent()
  mcts = MCTS_Agent()

  scores = {}

  scores[rand] = evaluate(rand, problem)
  scores[dp] = evaluate(dp, problem)
  scores[mcts] = evaluate(mcts, problem)

  
