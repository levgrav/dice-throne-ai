import numpy as np
# from typing import Optional

from score_tables import Score_Table

def roll_dice(n, d, keep = None):
  if keep == None:
    dice = [0] * d
  else:
    dice = keep
    n -= sum(keep)

  for i in np.random.randint(0, d, n):
    dice[i] += 1 

  return dice

def all_rolls(n, d, keep = None):
  if keep == None:
    dice = [0] * d
  else:
    dice = keep
    n -= sum(keep)

  #TODO: return all possible dice roll + probabilities

  return []

def probability(roll):
  
  #TODO return probability of dice roll
  
  return 0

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
      "dice": roll_dice(n, d),
      "rerolls": r
    }

  def take_action(self, action):
    if action not in self.actions(): return
    self.state["dice"] = roll_dice(self.n, self.d, action)
    self.state["rerolls"] -= 1

  def results(self, state, action):
    if action not in self.actions(state): return
    
    return [(p, {"dice": roll, "rerolls": state["rerolls"] - 1}) for p, roll in all_rolls(self.n, self.d, action)]

  def actions(self, state=None):
    if state == None: state = self.state
    
    def dice_options(dice):
      ...
    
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

