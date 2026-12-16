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
      self.scores[roll] = score
    
    return score

  def random_score(self, roll):
    return np.random.random()

class Sum_Score_Table(Score_Table):
  def __init__(self):
    self.n = None
    self.d = None
    super().__init__({})

  def get_score(self, roll):
    if self.n == None:
      self.n = sum(roll)

    if self.d == None:
      self.d = len(roll)

    if (score := self.scores.get(roll)) != None:
      return score
        
    score = sum([(i + 1) * x for i, x in enumerate(roll)])

    max_score = self.n * self.d
    min_score = self.n
    score_normalized = (score - min_score) / (max_score - min_score)
    self.scores[roll] = score_normalized
    return score_normalized

class Realistic_Score_Table(Score_Table):
  def __init__(self):
      super().__init__({})
  
  def get_score(self, roll):
    if (score := self.scores.get(roll)) != None:
      return score
        
    max_damage = 13
    min_damage = 0

    score = (self.calculate_damage(roll) - min_damage) / (max_damage - min_damage)
    self.scores[roll] = score

    return score

  def calculate_damage(self, roll: tuple[int, int, int, int, int, int]):
    '''
    Based on amount of damage dealt by Dice Throne Cursed Pirate character on any given roll. 
    '''

    powder_keg = 1
    num_cutlass = roll[0] + roll[1] + roll[2]
    num_booty = roll[3] + roll[4]
    num_skull = roll[5]
    
    if num_cutlass == 5:
      cutlass_strike = 7
    elif num_cutlass == 4:
      cutlass_strike = 6
    elif num_cutlass == 3:
      cutlass_strike = 5
    else:
      cutlass_strike = 0

    if cutlass_strike and max(roll) >= 4: cutlass_strike += powder_keg

    if num_booty >= 3:
      x_marks_the_spot = 3
    else: 
      x_marks_the_spot = 0
      
    in_a_row = 0
    max_in_a_row = 0
    for x in roll:
      if x > 0: in_a_row += 1
      else: in_a_row = 0
      max_in_a_row = max(max_in_a_row, in_a_row)

    if max_in_a_row == 5: 
      light_the_fuse = 9 + powder_keg
    elif max_in_a_row == 4:
      light_the_fuse = 7 + powder_keg
    else:
      light_the_fuse = 0
    
    black_spot = 7 if num_skull >= 4 else 0

    if num_cutlass >= 1 and num_booty >= 2 and num_skull >= 1:
      walk_the_plank = 7
    else:
      walk_the_plank = 0
    
    if num_cutlass >= 1 and num_skull >= 3:
      shiver_me_timbers = 7
    else:
      shiver_me_timbers = 0

    pirates_touch = 12 + powder_keg if num_skull == 5 else 0
    # print(cutlass_strike, x_marks_the_spot, light_the_fuse, black_spot, walk_the_plank, shiver_me_timbers, pirates_touch)
    return max(cutlass_strike, x_marks_the_spot, light_the_fuse, black_spot, walk_the_plank, shiver_me_timbers, pirates_touch)
