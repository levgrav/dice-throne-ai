import numpy as np
import random
import math

from agents.agent import Agent
from dice_throne_game.game import Dice_Reroll_Problem

class MCT_Node:
  def __init__(self, state, parent = None, p = 1):
    self.state = state
    self.parent = parent
    self.children = {}
    self.N = 0
    self.U = 0
    self.p = p

class MCTS_Agent(Agent):
  def __init__(self, problem: Dice_Reroll_Problem, N: int = 100):
    super().__init__(problem)
    self.N = N

  def reinitialize(self):
    return MCTS_Agent(self.problem, self.N)

  def get_action(self, state, actions):
    if len(actions) == 1: return actions[0]

    root = MCT_Node(state=state)

    for _ in range(self.N):
      leaf = self.select(root)
      child = self.expand(leaf)
      result = self.simulate(child.state)
      self.backprop(child, result)

    return max(actions, key=lambda a: self.get_node(root, a).U)

  def get_node(self, node, action):
    for child, a in node.children.items():
      if a == action:
        return child

  def select(self, node: MCT_Node):
    if len(node.children) > 0:
      if node.state["next_action"] == "choose":
        return self.select(max(node.children.keys(), key = self.ucb))
      elif node.state["next_action"] == "roll":
        return self.select(min(node.children.keys(), key = lambda child: child.N / child.p))
      
    else:
      return node

  def expand(self, node: MCT_Node):
    if len(node.children) == 0 and not self.problem.is_terminal(node.state):
      if node.state["next_action"] == 'choose':
        node.children = {
          MCT_Node(state=self.problem.results(node.state, action), parent=node): action 
          for action in self.problem.actions(node.state) 
        }
      elif node.state["next_action"] == 'roll':
        node.children = {
          MCT_Node(state=state, parent=node, p = prob): 'roll'
          for prob, state in self.problem.results(node.state, 'roll')
        }
    return self.select(node)

  def simulate(self, state):
    while not self.problem.is_terminal(state):
      if state["next_action"] == 'roll':
        probs, states = zip(*self.problem.results(state, 'roll'))
        state = random.choices(states, weights=probs)[0]
      elif state["next_action"] == 'choose':
        action = random.choice(self.problem.actions(state))
        state = self.problem.results(state, action)
    return self.problem.utility(state)

  def backprop(self, node: MCT_Node, utility):
    node.U = (node.U * node.N + utility) / (node.N + 1)
    node.N += 1
    if node.parent != None:
      self.backprop(node.parent, utility)

  def ucb(self, node: MCT_Node, C=1.41):
    return np.inf if node.N == 0 else node.U + C * np.sqrt(np.log(node.parent.N) / node.N)