import matplotlib
from agents.agent import Agent, Random_Agent
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from dice_throne_game.score_tables import Score_Table, Random_Score_Table, Sum_Score_Table, Realistic_Score_Table
from dice_throne_game.game import Dice_Reroll_Problem

sample_size = 100

def evaluate(agent: Agent, problem: Dice_Reroll_Problem) -> float: 
  scores = []
  for _ in range(sample_size):
    problem.reset()
    while not problem.is_terminal(): 
      action = agent.get_action(problem.state, problem.actions())
      if problem.take_action(action) == -1: break 

    scores.append(problem.utility())

  return sum(scores) / len(scores)

def eval_all():
  problems = [
    Dice_Reroll_Problem(Realistic_Score_Table(), 5, 6, 2),
    Dice_Reroll_Problem(Random_Score_Table(), 5, 6, 2),
    Dice_Reroll_Problem(Sum_Score_Table(5, 6), 5, 6, 2),
    
    Dice_Reroll_Problem(Random_Score_Table(), 3, 3, 2),
    Dice_Reroll_Problem(Sum_Score_Table(3, 3), 3, 3, 2),
    
    Dice_Reroll_Problem(Random_Score_Table(), 5, 6, 6),
    Dice_Reroll_Problem(Sum_Score_Table(5, 6), 5, 6, 6),
    
    Dice_Reroll_Problem(Random_Score_Table(), 10, 10, 2),
    Dice_Reroll_Problem(Sum_Score_Table(10, 10), 10, 10, 2),
  ]

  rand = Random_Agent()
  dp = DP_Agent()
  mcts = MCTS_Agent()

  scores = {rand: [], dp: [], mcts: []}

  for problem in problems:
    scores[rand].append(evaluate(rand, problem))
    # scores[dp].append(evaluate(dp, problem))
    # scores[mcts].append(evaluate(mcts, problem))

  return scores