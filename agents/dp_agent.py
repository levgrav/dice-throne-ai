from scipy.stats import binom
import time

from agents.agent import Agent
from dice_throne_game.game import Dice_Reroll_Problem

class DP_Agent(Agent):
  def __init__(self, problem: Dice_Reroll_Problem):
    super().__init__(problem)
    self.roll_probs = {}
    self.rolls = self.problem.get_dice_sets(problem.n, problem.d)
    self.dice_sets = self.calculate_all_dice_sets()
    self.values = {}
    self.calculate_all_values()
    

  def reinitialize(self):
    return DP_Agent(self.problem)

  def get_action(self, state, actions):
    if actions == ['roll']: return 'roll'
    action = max(actions, key = lambda action: self.get_value(self.problem.results(state, action)))
    return action

  def calculate_all_values(self):
    '''
    DPE: score(dice, r, type) = 
      if r = 0: get_score(dice) 
      if next_action == 'roll': sum([score(roll, r-1, choice) * prob for prob, roll in all_rolls(n, d, keep = node["dice"])])
      if next_action == 'choose': max([score(action, r, chance) for action in actions(dice, r-1)])
    '''
    for roll in self.rolls:
      self.set_value({"dice": roll, "rerolls": 0, "next_action": 'choose'}, self.problem.scores.get_score(roll))
    
    for r in range(1, self.problem.r + 1):
      # calculate values chance nodes
      for dice_set in self.dice_sets:
        state = {"dice": dice_set, "rerolls": r, "next_action": 'roll'} 
        self.set_value(state, sum([p * self.get_value(s) for p, s in self.problem.results(state, 'roll')]))
      
      # calculate values of choice nodes
      for roll in self.rolls:
        state = {"dice": roll, "rerolls": r, "next_action": 'choose'}
        self.set_value(state, max([self.get_value(self.problem.results(state, action)) for action in self.problem.actions(state)]))

  def calculate_all_dice_sets(self):
    dice_sets = []
    for n in range(self.problem.n + 1):
      dice_sets += self.problem.get_dice_sets(n, self.problem.d)

    return dice_sets

  def set_value(self, state, value):
    self.values[tuple(state.values())] = value

  def get_value(self, state):
    return self.values.get(tuple(state.values()))

