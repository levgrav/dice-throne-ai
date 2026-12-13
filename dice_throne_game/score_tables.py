import numpy as np

class Score_Table:
  scores: dict[tuple, float]
  
  def __init__(self, scores):
    self.scores = scores

  def get_score(self, roll: tuple):
    self.scores.get(roll)

class Random_Score_Table(Score_Table):
  def __init__(self):
    super().__init__({})

  def get_score(self, roll):
    if (score := self.scores.get(roll)) == None:
      score = self.random_score(roll)
      self.scores[roll] = roll
    
    return score

  def random_score(self, roll):
    return np.random.random()
