"""AI Agent using A* pathfinding with BFS tail-safety verification."""

from collections import deque
import heapq

from config import ALL_DIRECTIONS, GRID_COLS, GRID_ROWS


class SnakeAIAgent:
    """Controls the snake using A* search and tail-reachability safety checks."""

    def __init__(self, cols=GRID_COLS, rows=GRID_ROWS):
        self.cols = cols
        self.rows = rows
        self.last_reason = "Waiting to start"

    def get_next_move(self, snake, food, current_direction):
        """Return the best next direction (dx, dy) for the snake head."""
        head = snake[0]

        # 1. Try finding the shortest path to food using A*
        path_to_food = self._astar_search(head, food, snake)

        # 2. Verify the path does not trap the snake in a dead end
        if path_to_food and self._is_path_safe(snake, path_to_food, food):
            next_cell = path_to_food[0]
            self.last_reason = "A* Path to Food (Safe)"
            return (next_cell[0] - head[0], next_cell[1] - head[1])

        # 3. Fallback: pick a safe move that keeps the tail reachable or maximizes space
        fallback_dir = self._find_safe_fallback_move(snake, food, current_direction)
        if fallback_dir is not None:
            return fallback_dir

        # 4. No valid moves left (boxed in)
        self.last_reason = "Trapped (No Safe Move)"
        return current_direction

    def _in_bounds(self, pos):
        x, y = pos
        return 0 <= x < self.cols and 0 <= y < self.rows

    def _manhattan(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def _astar_search(self, start, goal, snake):
        """Find shortest path from start to goal avoiding walls and snake body."""
        # The tail tip will move forward on the next step, so exclude snake[-1]
        obstacles = set(snake[:-1])
        neck = snake[1] if len(snake) > 1 else None

        open_heap = []
        heapq.heappush(open_heap, (self._manhattan(start, goal), 0, start))
        came_from = {}
        g_score = {start: 0}
        closed = set()

        while open_heap:
            _, current_g, current = heapq.heappop(open_heap)
            if current in closed:
                continue
            closed.add(current)

            if current == goal:
                return self._reconstruct_path(came_from, start, goal)

            for dx, dy in ALL_DIRECTIONS:
                nxt = (current[0] + dx, current[1] + dy)
                if not self._in_bounds(nxt):
                    continue
                # Prevent immediate 180-degree reversal onto the neck
                if current == start and nxt == neck:
                    continue
                if nxt in obstacles and nxt != goal:
                    continue

                tentative_g = current_g + 1
                if tentative_g < g_score.get(nxt, float("inf")):
                    came_from[nxt] = current
                    g_score[nxt] = tentative_g
                    f_score = tentative_g + self._manhattan(nxt, goal)
                    heapq.heappush(open_heap, (f_score, tentative_g, nxt))

        return None

    def _reconstruct_path(self, came_from, start, goal):
        """Rebuild path as a list of cells excluding the starting position."""
        path = []
        cur = goal
        while cur != start:
            path.append(cur)
            cur = came_from[cur]
        path.reverse()
        return path

    def _simulate_path(self, snake, path, food):
        """Simulate moving the snake along `path` and return the final body list."""
        sim_snake = list(snake)
        for pos in path:
            sim_snake.insert(0, pos)
            if pos != food:
                sim_snake.pop()
        return sim_snake

    def _is_path_safe(self, snake, path, food):
        """Check whether the simulated snake can still reach its tail after eating."""
        future_snake = self._simulate_path(snake, path, food)
        return self._can_reach_tail(future_snake)

    def _can_reach_tail(self, snake):
        """Use BFS to check if a path exists from the snake's head to its tail tip."""
        if len(snake) <= 1:
            return True

        head = snake[0]
        tail = snake[-1]
        neck = snake[1]
        obstacles = set(snake[:-1])

        queue = deque([head])
        visited = {head}

        while queue:
            cur = queue.popleft()
            for dx, dy in ALL_DIRECTIONS:
                nxt = (cur[0] + dx, cur[1] + dy)
                if not self._in_bounds(nxt):
                    continue
                if cur == head and nxt == neck:
                    continue
                if nxt == tail:
                    return True
                if nxt not in obstacles and nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

        return False

    def _flood_fill_count(self, start, snake):
        """Count how many empty cells are reachable from `start`."""
        obstacles = set(snake)
        queue = deque([start])
        visited = {start}

        while queue:
            cur = queue.popleft()
            for dx, dy in ALL_DIRECTIONS:
                nxt = (cur[0] + dx, cur[1] + dy)
                if self._in_bounds(nxt) and nxt not in obstacles and nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

        return len(visited)

    def _find_safe_fallback_move(self, snake, food, current_direction):
        """Choose the safest adjacent move when direct food path is unsafe or blocked."""
        head = snake[0]
        obstacles = set(snake[:-1])
        neck = snake[1] if len(snake) > 1 else None

        tail_safe_candidates = []
        survival_candidates = []

        for d in ALL_DIRECTIONS:
            nxt = (head[0] + d[0], head[1] + d[1])
            if not self._in_bounds(nxt):
                continue
            if nxt == neck or nxt in obstacles:
                continue

            # Simulate taking this single step
            sim_snake = [nxt] + list(snake)
            if nxt != food:
                sim_snake.pop()

            free_space = self._flood_fill_count(nxt, sim_snake)
            dist_to_food = self._manhattan(nxt, food)

            if self._can_reach_tail(sim_snake):
                # Prefer moves with plenty of open space; break ties by staying flexible
                tail_safe_candidates.append((free_space, dist_to_food, d))
            else:
                survival_candidates.append((free_space, dist_to_food, d))

        if tail_safe_candidates:
            tail_safe_candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
            self.last_reason = "Tail-Safety Fallback"
            return tail_safe_candidates[0][2]

        if survival_candidates:
            survival_candidates.sort(key=lambda item: item[0], reverse=True)
            self.last_reason = "Survival Flood-Fill"
            return survival_candidates[0][2]

        return None