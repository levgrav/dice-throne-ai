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
      "rerolls": r
    }

  def take_action(self, action):
    if action not in self.actions(): return -1
    self.state["dice"] = self.roll_dice(self.n, self.d, action)
    self.state["rerolls"] -= 1
    return 0

  def results(self, state, action):
    if action not in self.actions(state): return
    
    return [(p, {"dice": roll, "rerolls": state["rerolls"] - 1}) for p, roll in self.all_rolls(self.n, self.d, action)]

  def actions(self, state=None):
    if state == None: state = self.state
    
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
      "rerolls": self.r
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

  def all_rolls(self, n, d, keep = None):
    if keep != None:
      n -= sum(keep)

    def _rolls_plus_probs(n, d):
      if d == 1:
        return [(1, (n,))]

      rolls = []
      for x in range(n + 1):
        other_rolls = _rolls_plus_probs(n-x, d-1)
        for prob, roll in other_rolls:
          new_roll = (x,) + roll
          prob *= binom.pmf(x, n, 1/d)
          rolls.append((prob, new_roll))

      return rolls

    rolls = _rolls_plus_probs(n, d)
    rolls_plus_keep = [(prob, tuple([r + k for r, k in zip(roll, keep)])) for prob, roll in rolls]
    return rolls_plus_keep