from scipy.stats import binom
import time

from agents.agent import Agent
from dice_throne_game.game import Dice_Reroll_Problem, all_rolls

class DP_Agent(Agent):
  def __init__(self, problem: Dice_Reroll_Problem):
    self.problem = problem
    self.roll_probs = {}
    self.rolls = self.get_dice_sets(problem.n, problem.d)
    self.dice_sets = self.calculate_all_dice_sets()
    self.values = self.calculate_all_values()
    
    super().__init__()

  def get_action(self, state, actions):
    action = max(actions, key = lambda action: self.values[(action, state["rerolls"], "action")])
    # print(*[self.values[(action, state["rerolls"], "action")] for action in actions])
    # print(action, self.values[(action, state["rerolls"], "action")])
    return action

  def calculate_all_values(self):
    '''
    DPE: score(dice, r, type) = 
      if r = 0: get_score(dice) 
      if chance node: sum([score(roll, r-1, choice) * prob for prob, roll in all_rolls(n, d, keep = node["dice"])])
      if choice node: max([score(action, r, chance) for action in actions(dice, r-1)])
    '''
    values = {}
    
    for roll in self.rolls:
      values[(roll, 0, "roll")] = self.problem.scores.get_score(roll)
    
    for r in range(1, self.problem.r + 1):
      # calculate values of actions
      for dice_set in self.dice_sets:
        values[(dice_set, r, "action")] = sum([
          self.probability(roll) * values[(self.add_dice(roll, dice_set), r-1, "roll")] 
          for roll in self.get_dice_sets(self.problem.n - sum(dice_set), self.problem.d)])
      
      # calculate values of rolls
      for roll in self.rolls:
        values[(roll, r, "roll")] = max([values[((dice_set, r, "action"))] for dice_set in self.problem.actions({"dice": roll, "rerolls": r})])

    return values

  def add_dice(self, dice1, dice2):
    return tuple([dice1[i] + dice2[i] for i in range(len(dice1))])
  
  def sub_dice(self, dice1, dice2):
    return tuple([dice1[i] - dice2[i] for i in range(len(dice1))])

  def calculate_all_dice_sets(self):
    dice_sets = []
    for n in range(self.problem.n + 1):
      dice_sets += self.get_dice_sets(n, self.problem.d)

    return dice_sets

  def get_dice_sets(self, n, d):
    if d == 1:
      return [(n,)]

    dice_sets = []
    for x in range(n + 1):
      for dice_set in self.get_dice_sets(n-x, d-1):
        dice_sets.append((x,) + dice_set)

    return dice_sets

  def probability(self, roll, dice = None):
    if dice != None:
      roll = self.sub_dice(roll, dice)
    roll = tuple(sorted(roll))

    if (prob := self.roll_probs.get(roll)) != None:
      return prob

    def _prob(roll, n, d):
      if d == 1: return 1

      prob = _prob(roll[1:], n-roll[0], d - 1)
      prob *= binom.pmf(roll[0], n, 1/d)
      return prob

    prob = _prob(roll, sum(roll), len(roll))
    self.roll_probs[roll] = prob
    return prob

