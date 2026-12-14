import numpy as np
import math

from agents.agent import Agent
from dice_throne_game.game import Dice_Reroll_Problem

class MCT_Node:
  def __init__(self, state, action_type, parent = None):
    self.state = state
    self.action_type = action_type
    self.parent = parent
    self.children = {}
    self.N = 0
    self.U = 0
    self.next_select = None

class MCTS_Agent(Agent):
  def __init__(self, problem: Dice_Reroll_Problem, N: int):
    self.problem = problem
    self.N = N
    super().__init__()

  def get_action(self, state, actions):
    root = MCT_Node(state=state, action_type="roll")

    for _ in range(self.N):
      leaf = self.select(root)
      child = self.expand(leaf)
      result = self.simulate(child.state, child.action_type)
      self.backprop(child, result)

    return -1

  def select(self, node: MCT_Node):
    if node.action_type == "roll":
      if len(node.children) > 0:
        self.select(max(node.children.keys(), key = self.ucb))
      else:
        return node
    elif node.action_type == "action":
      if len(node.children) > 0:
        # ensure even selection accross children
        ...
      else:
        return node
  
  def expand(self, node: MCT_Node):
    if node.action_type == "roll":
      if len(node.children) == 0 and not self.problem.is_terminal(node.state):
        node.children = {
          MCT_Node(state=self.problem.result(node.state, action), action_type="action", parent=node): action 
          for action in self.problem.actions(node.state) 
        }
      return self.select(node)
    elif node.action_type == "action":
      # expand chance node with probabilities
      ...

  def simulate(self, state, action_type):
    while not self.problem.is_terminal(state):
      if action_type == "roll":
        ...
      elif action_type == "action":
        ...
    return self.problem.utility(state)

  def backprop(self, node: MCT_Node, utility):
    node.U = (node.U * node.N + utility) / (node.N + 1)
    node.N += 1
    if node.parent != None:
      self.backprop(node.parent, utility)

  def ucb(self, node: MCT_Node, C=1.41):
    np.inf if node.N == 0 else node.U + C * np.sqrt(np.log(node.parent.N) / node.N)