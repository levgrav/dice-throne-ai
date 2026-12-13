import random

class Agent:
  def __init__(self):
    ...

  def get_action(self, state, actions: list):
    ...


class Random_Agent(Agent):
  def __init__(self):
    super().__init__()

  def get_action(self, state, actions):
    return random.choice(actions)

class User_Agent(Agent):
  def __init__(self):
    super().__init__()

  def get_action(self, state, actions):
    print(f"State {state}"
          "\nActions:")
    for i, action in enumerate(actions):
      print(f" ({i}) {action}")

    i = int(input("Choice: "))
    
    return actions[i]
    