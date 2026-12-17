import matplotlib
import time
import csv
from statistics import mean, stdev

from agents.agent import Agent, Random_Agent
from agents.dp_agent import DP_Agent
from agents.mcts_agent import MCTS_Agent
from dice_throne_game.score_tables import Score_Table, Random_Score_Table, Sum_Score_Table, Realistic_Score_Table
from dice_throne_game.game import Dice_Reroll_Problem

def evaluate(agent_type, problem_t, sample_size):   
  scores = []
  setup_times = []
  action_times = []
  start_time = time.time()
  
  for _ in range(sample_size):
    problem = problem_t[0](problem_t[1](), *problem_t[2:])
   
    t = time.time()
    agent = agent_type(problem)
    setup_times.append(time.time() - t)

    while not problem.is_terminal(): 
      t = time.time()
      action = agent.get_action(problem.state, problem.actions())
      action_times.append(time.time() - t)
      if problem.take_action(action) == -1: break 

    scores.append(problem.utility())

  return {"ex_time":time.time() - start_time, "scores": scores, "setup_times":setup_times, "action_times":action_times}

def eval_sizes(output_file = None):
  problems = []

  for n in range(2, 9):
    for d in range(2, 9):
      for r in range(1, 6):
        problems.append((Dice_Reroll_Problem, Random_Score_Table, n, d, r))
        problems.append((Dice_Reroll_Problem, Sum_Score_Table, n, d, r))

  agents = [Random_Agent, DP_Agent, MCTS_Agent]
  results = []

  print(f"n, {", ".join([a.__name__ for a in agents])}")
  for i, problem in enumerate(problems):
    print(i, end=", ", flush=True)
    for agent_type in agents:
      result = evaluate(agent_type, problem, 100)
      results.append({
        'agent': agent_type.__name__,
        'score_table': problem[1].__name__,
        'n': problem[2],
        'd': problem[3],
        'r': problem[4],
        'ex_time': result['ex_time'],
        'stime_ss': len(result['setup_times']),
        'stime_mn': mean(result['setup_times']),
        'stime_sd': stdev(result['setup_times']),
        'atime_ss': len(result['action_times']),
        'atime_mn': mean(result['action_times']),
        'atime_sd': stdev(result['action_times']),
        'score_ss': len(result['scores']),
        'score_mn': mean(result['scores']),
        'score_sd': stdev(result['scores']),
      })
      print(f"{result["ex_time"]:.5f}s", end=", ", flush=True)
    print()

  if output_file != None:
    headers = list(results[0].keys())
    rows = [list(result.values()) for result in results]
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
      writer = csv.writer(file)
      writer.writerow(headers)
      writer.writerows(rows)
  else:
    return results

def eval_realistic(output_file = None):
  problems = [(Dice_Reroll_Problem, Realistic_Score_Table, 5, 6, r) for r in range(1,9)]
  agents = [Random_Agent, DP_Agent, MCTS_Agent]
  results = []
  
  print(f"n, {", ".join([a.__name__ for a in agents])}")
  for i, problem in enumerate(problems):
    print(i, end=", ", flush=True)
    for agent_type in agents:
      result = evaluate(agent_type, problem, 100)
      results.append({
        'agent': agent_type.__name__,
        'score_table': problem[1].__name__,
        'n': problem[2],
        'd': problem[3],
        'r': problem[4],
        'ex_time': result['ex_time'],
        'stime_ss': len(result['setup_times']),
        'stime_mn': mean(result['setup_times']),
        'stime_sd': stdev(result['setup_times']),
        'atime_ss': len(result['action_times']),
        'atime_mn': mean(result['action_times']),
        'atime_sd': stdev(result['action_times']),
        'score_ss': len(result['scores']),
        'score_mn': mean(result['scores']),
        'score_sd': stdev(result['scores']),
      })
      print(f"{result["ex_time"]:.5f}s", end=", ", flush=True)
    print()

  if output_file != None:
    headers = list(results[0].keys())
    rows = [list(result.values()) for result in results]
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
      writer = csv.writer(file)
      writer.writerow(headers)
      writer.writerows(rows)
  else:
    return results

def eval_mcts_N(output_file = None):
  problems = [(Dice_Reroll_Problem, Realistic_Score_Table, 5, 6, r) for r in range(1,9)]

  results = []

  Ns = [1, 4, 16, 64, 256, 1024]

  print(f"n, {", ".join([str(N) for N in Ns])}")
  for i, problem in enumerate(problems):
    print(i, end=", ", flush=True)
    for N in Ns:
      result = evaluate(lambda problem: MCTS_Agent(problem, N), problem, 100)
      results.append({
        'agent': "MCTS_Agent",
        'N': N,
        'score_table': problem[1].__name__,
        'n': problem[2],
        'd': problem[3],
        'r': problem[4],
        'ex_time': result['ex_time'],
        'stime_ss': len(result['setup_times']),
        'stime_mn': mean(result['setup_times']),
        'stime_sd': stdev(result['setup_times']),
        'atime_ss': len(result['action_times']),
        'atime_mn': mean(result['action_times']),
        'atime_sd': stdev(result['action_times']),
        'score_ss': len(result['scores']),
        'score_mn': mean(result['scores']),
        'score_sd': stdev(result['scores']),
      })
      print(f"{result["ex_time"]:.3f}s", end=", ", flush=True)
    print()

  if output_file != None:
    headers = list(results[0].keys())
    rows = [list(result.values()) for result in results]
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
      writer = csv.writer(file)
      writer.writerow(headers)
      writer.writerows(rows)
  else:
    return results



  if output_file != None:
    headers = list(results[0].keys())
    rows = [list(result.values()) for result in results]
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
      writer = csv.writer(file)
      writer.writerow(headers)
      writer.writerows(rows)
  else:
    return results

    