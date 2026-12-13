import numpy as np

class Agent:
  def __init__(self):
    ...

  def get_action(state, actions: list):
    ...


class Random_Agent(Agent):
  def __init__(self):
    super().__init__()

  def get_action(state, actions):
    return np.random.choice(actions)