# agent.py
class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # If standing directly on food, or just wander / move towards coordinates
        pos = percept['agent_pos']
        # Simple heuristic or fallback random sweep
        return random.choice(self.actions_pool)

    
# new classes
class SimpleReflexAgent:
    """Pure IF-THEN rules, no memory."""

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('food_here'):
            return 'Suck'
        elif percept.get('wall_ahead'):
            return 'Left'
        else:
            return 'Up'


class ModelBasedAgent:
    """Keeps memory of the last percept/action to escape loops."""

    def __init__(self):
        self.last_percept = None
        self.last_action = None
        self.turn_options = ['Left', 'Right', 'Down', 'Up']

    def sense_and_act(self, percept: dict) -> str:
        repeated = (percept == self.last_percept)

        if percept.get('food_here'):
            action = 'Suck'
        elif percept.get('wall_ahead'):
            if repeated and self.last_action in self.turn_options:
                idx = self.turn_options.index(self.last_action)
                action = self.turn_options[(idx + 1) % len(self.turn_options)]
            else:
                action = 'Left'
        else:
            action = 'Up'

        self.last_percept = percept
        self.last_action = action
        return action