import random

class Agent:
  def __init__(self, problem):
    self.problem = problem

  def get_action(self, state, actions: list):
    ...

  def reinitialize(self) -> "Agent":
    return Agent(self.problem)



class Random_Agent(Agent):
  def __init__(self, problem):
    super().__init__(problem)

  def get_action(self, state, actions):
    return random.choice(actions)

  def reinitialize(self):
    return Random_Agent(self.problem)

class User_Agent(Agent):
  def __init__(self, problem):
    super().__init__(problem)

  def get_action(self, state, actions):
    print(f"State {state}"
          "\nActions:")
    for i, action in enumerate(actions):
      print(f" ({i}) {action}")

    i = int(input("Choice: "))
    
    return actions[i]

  def reinitialize(self):
    return User_Agent(self.problem)
    