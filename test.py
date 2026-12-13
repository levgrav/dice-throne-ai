from dice_throne_game.game import *
from dice_throne_game.score_tables import *
from agents.agent import *
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from results.evaluate import eval_all

# agent = Random_Agent()
# problem = Dice_Reroll_Problem(Realistic_Score_Table(), 5, 6, 2)
# scores = []

# while True:
#   action = agent.get_action(problem.state, problem.actions())
#   if problem.take_action(action) == -1: print("Invalid Actions") 
#   if problem.is_terminal(): 
#     print(f"Game Over\n"
#           f"State {problem.state}\n"
#           f"Utility {problem.utility()}\n"
#           f"Damage {problem.utility() * 13}\n")
#     scores.append(problem.utility() * 13)
#     if input("Press Enter to continue") == 'x': break

#     problem = Dice_Reroll_Problem(Realistic_Score_Table(), 5, 6, 2)

# print(f"Average: {sum(scores) / len(scores)}")

print(eval_all())
# problem = Dice_Reroll_Problem(Realistic_Score_Table(), 5, 6, 2)
# agent = DP_Agent(problem)