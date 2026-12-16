import numpy as np
import math
from scipy.stats import binom
# from typing import Optional

if __package__:
  # Package import: ``import dice_throne_game.game``
  from .score_tables import Score_Table
else:
  # Direct script execution: ``python dice_throne_game/game.py``
  from score_tables import Score_Table


class Dice_Reroll_Problem:
  scores: Score_Table
  state: dict
  actions: list
  n: int
  d: int
  r: int

  def __init__(self, scores: Score_Table, n:int, d:int, r:int):
    self.scores = scores
    self.n = n
    self.d = d
    self.r = r

    self.state = {
      "dice": self.roll_dice(n, d),
      "rerolls": r,
      "next_action": 'choose' 
    }

    self.roll_probs = {}

  def take_action(self, action):
    if not self.valid_action(self.state, action): return -1
    elif self.state["next_action"] == 'roll':
      self.state["dice"] = self.roll_dice(self.n, self.d, self.state["dice"])
      self.state["rerolls"] -= 1
      self.state["next_action"] = 'choose'
    elif self.state["next_action"] == 'choose': 
      self.state["dice"] = action
      self.state["next_action"] = 'roll'
    return 0

  def results(self, state, action):
    if not self.valid_action(state, action): 
      return
    if action == 'roll':
      results = []
      for roll in self.get_dice_sets(self.n - sum(state["dice"]), self.d): 
        new_state = {
          "dice": self.add_dice(roll, state["dice"]),
          "rerolls": state["rerolls"] - 1,
          "next_action": 'choose'
        }
        results.append((self.probability(roll), new_state))
      return results
    else: 
      return {"dice": action, "rerolls": state["rerolls"], "next_action": 'roll'} 

  def actions(self, state=None):
    if state == None: state = self.state

    if state['next_action'] == 'roll': return ['roll']
    
    def dice_options(dice: list[int]):
      if len(dice) == 0:
        return [()]
      else:
        prev_options = dice_options(dice[1:])
        return [(r,) + o for o in prev_options for r in range(dice[0] + 1)]
    
    return dice_options(state["dice"])

  def is_terminal(self, state=None):
    if state == None: state = self.state
    return state["rerolls"] == 0

  def utility(self, state=None):
    if state == None: state = self.state

    if not self.is_terminal(state):
      return None

    else: 
      return self.scores.get_score(state["dice"])

  def reset(self):
    self.state = {
      "dice": self.roll_dice(self.n, self.d),
      "rerolls": self.r,
      "next_action": 'choose'
    }

  def roll_dice(self, n, d, keep = None):
    if keep == None:
      dice = [0] * d
    else:
      dice = list(keep)
      n -= sum(keep)

    for i in np.random.randint(0, d, n):
      dice[i] += 1 

    return tuple(dice)

  def get_dice_sets(self, n, d):
      if d == 1:
        return [(n,)]
  
      dice_sets = []
      for x in range(n + 1):
        for dice_set in self.get_dice_sets(n-x, d-1):
          dice_sets.append((x,) + dice_set)
  
      return dice_sets

  def add_dice(self, dice1, dice2):
    return tuple([dice1[i] + dice2[i] for i in range(len(dice1))])
  
  def sub_dice(self, dice1, dice2):
    return tuple([dice1[i] - dice2[i] for i in range(len(dice1))])
  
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

  def valid_action(self, state, action):
    if state['next_action'] == 'roll' and action == 'roll': return True
    elif state['next_action'] == 'choose':
      for ds, da in zip(state["dice"], action):
        if da > ds: return False
      return True