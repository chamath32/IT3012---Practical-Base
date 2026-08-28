# agent.py
from collections import deque
import heapq
import math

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


## adding a search agent
class SearchAgent:
    """Goal-based agent using BFS/DFS/UCS to plan a route to the nearest food."""

    DIRECTIONS = {'Up': (0, 1), 'Down': (0, -1), 'Left': (-1, 0), 'Right': (1, 0)}

    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'
        self.pos = (0, 0)  # tracks its own position since percept has no agent_pos

    def _neighbors(self, pos, walls, grid_size):
        width, height = grid_size
        x, y = pos
        for action, (dx, dy) in self.DIRECTIONS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in walls:
                yield action, (nx, ny)

    def manhattan_distance(self, pos, goal):
        x1, y1 = pos
        x2, y2 = goal
        return abs(x1 - x2) + abs(y1 - y2)

    def euclidean_distance(self, pos, goal):
        x1, y1 = pos
        x2, y2 = goal
        return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    def bfs_search(self, start_pos, goal_pos, walls, grid_size):
        walls = set(walls)
        frontier = deque([(start_pos, [])])
        reached = {start_pos}
        while frontier:
            pos, path = frontier.popleft()
            if pos == goal_pos:
                return path
            for action, nxt in self._neighbors(pos, walls, grid_size):
                if nxt not in reached:
                    reached.add(nxt)
                    frontier.append((nxt, path + [action]))
        return None

    

    def dfs_search(self, start_pos, goal_pos, walls, grid_size):
        walls = set(walls)
        frontier = [(start_pos, [])]
        reached = {start_pos}
        while frontier:
            pos, path = frontier.pop()
            if pos == goal_pos:
                return path
            for action, nxt in self._neighbors(pos, walls, grid_size):
                if nxt not in reached:
                    reached.add(nxt)
                    frontier.append((nxt, path + [action]))
        return None

    def ucs_search(self, start_pos, goal_pos, walls, grid_size):
        walls = set(walls)
        counter = 0
        frontier = [(0, counter, start_pos, [])]
        best_cost = {start_pos: 0}
        while frontier:
            cost, _, pos, path = heapq.heappop(frontier)
            if pos == goal_pos:
                return path
            if cost > best_cost.get(pos, float('inf')):
                continue
            for action, nxt in self._neighbors(pos, walls, grid_size):
                new_cost = cost + 1
                if new_cost < best_cost.get(nxt, float('inf')):
                    best_cost[nxt] = new_cost
                    counter += 1
                    heapq.heappush(frontier, (new_cost, counter, nxt, path + [action]))
        return None

    def astar_search(self, start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan'):
        walls = set(walls)
        heuristic_fn = self.manhattan_distance if heuristic_type == 'manhattan' else self.euclidean_distance

        counter = 0
        g0 = 0
        h0 = heuristic_fn(start_pos, goal_pos)
        f0 = g0 + h0
        frontier = [(f0, g0, start_pos, [])]
        reached_states = set()

        while frontier:
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(frontier)

            if current_pos == goal_pos:
                return path_taken

            if current_pos in reached_states:
                continue
            reached_states.add(current_pos)

            for action, nxt in self._neighbors(current_pos, walls, grid_size):
                if nxt not in reached_states:
                    g_new = g_cost + 1
                    h_new = heuristic_fn(nxt, goal_pos)
                    f_new = g_new + h_new
                    counter += 1
                    heapq.heappush(frontier, (f_new, g_new, nxt, path_taken + [action]))
        return None

    def sense_and_act(self, percept: dict) -> str:
        if not self.plan:
            walls = percept.get('walls', [])
            grid_size = percept.get('grid_size', (10, 10))
            all_food = [tuple(f) for f in percept.get('all_food', [])]
            if not all_food:
                return 'Up'
            goal = min(all_food, key=lambda f: abs(f[0] - self.pos[0]) + abs(f[1] - self.pos[1]))

            if self.active_algo == 'BFS':
                path = self.bfs_search(self.pos, goal, walls, grid_size)
            elif self.active_algo == 'DFS':
                path = self.dfs_search(self.pos, goal, walls, grid_size)
            elif self.active_algo == 'UCS':
                path = self.ucs_search(self.pos, goal, walls, grid_size)
            elif self.active_algo == 'AStar':
                path = self.astar_search(self.pos, goal, walls, grid_size)
            else:
                path = self.bfs_search(self.pos, goal, walls, grid_size)

            self.plan = path if path else []

        if not self.plan:
            return 'Up'
        action = self.plan.pop(0)
        dx, dy = self.DIRECTIONS[action]
        self.pos = (self.pos[0] + dx, self.pos[1] + dy)
        return action


if __name__ == "__main__":
    sa = SearchAgent()
    print(sa.manhattan_distance((0, 0), (3, 4)))   # should print 7
    print(sa.euclidean_distance((0, 0), (3, 4)))   # should print 5.0