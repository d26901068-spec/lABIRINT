import random
import time
import os

WIDTH = 15
HEIGHT = 15
directions = ["top", "right", "bottom", "left"]

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.walls = {
            "top": False,
            "right": False,
            "bottom": False,
            "left": False
        }

class Solver2:

    def update(self, player):
        options = []
        for d in range(4):

            if not player.wall_in_direction(d):
                nx = player.cell.x
                ny = player.cell.y
                if directions[d] == "top":
                    ny -= 1
                elif directions[d] == "right":
                    nx += 1
                elif directions[d] == "bottom":
                    ny += 1
                elif directions[d] == "left":
                    nx -= 1
                visits = player.visited.get((nx, ny), 0)
                options.append((visits, d))
        if not options:
            return
        min_visits = min(v for v, _ in options)
        best_options = [d for v, d in options if v == min_visits]
        best_direction = random.choice(best_options)
        player.direction = best_direction
        player.move_forward()

class Solver3:

    def update(self, player):

        options = []
        opposite = (player.direction + 2) % 4
        for d in range(4):
            if player.wall_in_direction(d):
                continue
            weight = 1
            if d == player.direction:
                weight += 4
            if d == opposite:
                weight -= 0.7
            nx = player.cell.x
            ny = player.cell.y
            if directions[d] == "top":
                ny -= 1
            elif directions[d] == "right":
                nx += 1
            elif directions[d] == "bottom":
                ny += 1
            elif directions[d] == "left":
                nx -= 1
            visits = player.visited.get((nx, ny), 0)
            weight /= (visits + 1)
            options.append((d, weight))
        if not options:
            return
        total = sum(weight for _, weight in options)
        r = random.uniform(0, total)
        current = 0
        for d, weight in options:
            current += weight
            if r <= current:
                player.direction = d
                player.move_forward()
                return

class Player:

    def __init__(self, cell):

        self.cell = cell
        self.direction = 1
        self.steps = 0
        self.track_visits = True
        self.visited = {}
        self.mark_cell(cell)

    def mark_cell(self, cell):
        key = (cell.x, cell.y)
        if key not in self.visited:
            self.visited[key] = 0
        self.visited[key] += 1

    def get_mark(self, x, y):

        visits = self.visited.get((x, y), 0)
        if visits == 0:
            return "   "
        elif visits == 1:
            return " . "
        elif visits == 2:
            return " : "
        else:
            return " # "

    def turn_right(self):

        self.direction = (self.direction + 1) % 4

    def move_forward(self):

        x = self.cell.x
        y = self.cell.y
        moved = False
        if directions[self.direction] == "top":
            if not self.cell.walls["top"] and y > 0:
                self.cell = grid[y - 1][x]
                moved = True
        elif directions[self.direction] == "right":
            if not self.cell.walls["right"] and x < WIDTH - 1:
                self.cell = grid[y][x + 1]
                moved = True
        elif directions[self.direction] == "bottom":
            if not self.cell.walls["bottom"] and y < HEIGHT - 1:
                self.cell = grid[y + 1][x]
                moved = True
        elif directions[self.direction] == "left":
            if not self.cell.walls["left"] and x > 0:
                self.cell = grid[y][x - 1]
                moved = True
        if moved:
            self.steps += 1
            if self.track_visits:
                self.mark_cell(self.cell)

    def wall_in_direction(self, direction):

        return self.cell.walls[directions[direction]]

    def update(self):

        left_dir = (self.direction - 1) % 4
        if not self.wall_in_direction(left_dir):
            self.direction = left_dir
            self.move_forward()
        elif not self.wall_in_direction(self.direction):
            self.move_forward()
        elif not self.wall_in_direction((self.direction + 1) % 4):
            self.turn_right()
            self.move_forward()
        else:
            self.turn_right()
            self.turn_right()
            self.move_forward()

grid = [[Cell(x, y) for x in range(WIDTH)] for y in range(HEIGHT)]

def reset_all_walls():
    for y in range(HEIGHT):
        for x in range(WIDTH):
            grid[y][x].walls = {
                "top": True,
                "right": True,
                "bottom": True,
                "left": True
            }

def remove_wall(a, b):
    dx = b.x - a.x
    dy = b.y - a.y
    if dx == 1:
        a.walls["right"] = False
        b.walls["left"] = False
    elif dx == -1:
        a.walls["left"] = False
        b.walls["right"] = False
    elif dy == 1:
        a.walls["bottom"] = False
        b.walls["top"] = False
    elif dy == -1:
        a.walls["top"] = False
        b.walls["bottom"] = False
def generate_maze_dfs():
    reset_all_walls()
    visited = set()
    stack = []
    start = grid[0][0]
    visited.add((start.x, start.y))
    stack.append(start)
    while stack:
        current = stack[-1]
        x = current.x
        y = current.y
        neighbors = []
        if y > 0 and (x, y - 1) not in visited:
            neighbors.append(grid[y - 1][x])
        if x < WIDTH - 1 and (x + 1, y) not in visited:
            neighbors.append(grid[y][x + 1])
        if y < HEIGHT - 1 and (x, y + 1) not in visited:
            neighbors.append(grid[y + 1][x])
        if x > 0 and (x - 1, y) not in visited:
            neighbors.append(grid[y][x - 1])
        if neighbors:
            nxt = random.choice(neighbors)
            remove_wall(current, nxt)
            visited.add((nxt.x, nxt.y))
            stack.append(nxt)
        else:
            stack.pop()

def generate_maze_prim():

    reset_all_walls()

    start = grid[0][0]
    visited = set()
    visited.add((start.x, start.y))

    frontier = []

    def add_frontier(cell):
        x = cell.x
        y = cell.y
        neighbors = []

        if y > 0:
            neighbors.append(grid[y - 1][x])
        if x < WIDTH - 1:
            neighbors.append(grid[y][x + 1])
        if y < HEIGHT - 1:
            neighbors.append(grid[y + 1][x])
        if x > 0:
            neighbors.append(grid[y][x - 1])

        for n in neighbors:
            if (n.x, n.y) not in visited:
                frontier.append((cell, n))

    add_frontier(start)

    while frontier:
        current, nxt = random.choice(frontier)
        frontier.remove((current, nxt))

        if (nxt.x, nxt.y) in visited:
            continue

        remove_wall(current, nxt)
        visited.add((nxt.x, nxt.y))
        add_frontier(nxt)


def create_entrance_exit():
    grid[0][0].walls["left"] = False
    grid[HEIGHT - 1][WIDTH - 1].walls["right"] = False

def is_exit(cell):
    return cell.x == WIDTH - 1 and cell.y == HEIGHT - 1

def draw_maze(player):
    os.system("cls" if os.name == "nt" else "clear")
    maze = []
    top = ""
    for x in range(WIDTH):
        top += "+"
        if grid[0][x].walls["top"]:
            top += "---"
        else:
            top += "   "
    top += "+"
    maze.append(top)
    for y in range(HEIGHT):
        line1 = ""
        line2 = ""
        for x in range(WIDTH):
            cell = grid[y][x]
            if cell.walls["left"]:
                line1 += "|"
            else:
                if player.show_marks:
                    line1 += player.get_mark(x, y)
                else:
                    line1 += " "
            if player.cell.x == x and player.cell.y == y:
                line1 += " P "
            elif is_exit(cell):
                line1 += " E "
            else:
                line1 += player.get_mark(x, y)
            line2 += "+"
            if cell.walls["bottom"]:
                line2 += "---"
            else:
                line2 += "   "
        if grid[y][WIDTH - 1].walls["right"]:
            line1 += "|"
        else:
            line1 += " "
        line2 += "+"
        maze.append(line1)
        maze.append(line2)
    print("\n".join(maze))
    print(f"\nХодов: {player.steps}")

def generate_new_maze(algorithm):

    if algorithm == 1:
        generate_maze_dfs()
    elif algorithm == 2:
        generate_maze_prim()
    create_entrance_exit()

def run_simulation(render=False, algorithm=1, solver=1):
    generate_new_maze(algorithm)
    player = Player(grid[0][0])
    if solver == 2:
        player.show_marks = True
        player.track_visits = True
    else:
        player.show_marks = False
        player.track_visits = False
    MAX_STEPS = 10000
    while player.steps < MAX_STEPS:
        if render:
            draw_maze(player)
            time.sleep(0.03)
        if is_exit(player.cell):
            return player.steps
        if solver == 1:
            player.update()
        elif solver == 2:
            Solver2().update(player)
        elif solver == 3:
            Solver3().update(player)
    return MAX_STEPS

print("1 - Визуальный режим")
print("2 - Сбор статистики")
mode = input("\nВыберите режим: ")
print("\nВыберите алгоритм генерации:")
print("1 - DFS (длинные коридоры, далекие тупики")
print("2 - Prim (хаос, много поворотоов)")
print("3 - Случайный (только статистика)")
algorithm = int(input("\nВаш выбор: "))
print("\nВыберите алгоритм прохождения:")
print("1 - Левая рука")
print("2 - Алгоритм Тремо (по посещениям)")
print("3 - Случайная мышь 🐭")
solver = int(input("\nВаш выбор: "))

if mode == "1":

    if algorithm == 3:
        print("\nСлучайный режим доступен только в статистике.")
        input()
        exit()
    steps = run_simulation(render=True, algorithm=algorithm, solver=solver)
    print(f"\nЛабиринт пройден за {steps} ходов!")

elif mode == "2":
    simulations = int(input("\nСколько симуляций запустить: "))
    total_steps = 0
    best = float("inf")
    worst = 0
    start = time.time()
    for i in range(simulations):
        current_algorithm = algorithm
        if algorithm == 3:
            current_algorithm = random.randint(1, 2)
        steps = run_simulation(render=False, algorithm=current_algorithm, solver=solver)
        total_steps += steps
        if steps < best:
            best = steps
        if steps > worst:
            worst = steps
            print(f"Симуляция {i + 1}/{simulations} -> {steps} ходов")
            elapsed = round(time.time() - start, 2)
            average = round(total_steps / simulations, 2)

    print("\n===== СТАТИСТИКА =====")
    print(f"Симуляций: {simulations}")
    print(f"Среднее число ходов: {average}")
    print(f"Минимум: {best}")
    print(f"Максимум: {worst}")
    print(f"Время выполнения: {elapsed} сек")

else:
    print("Неверный режим.")
input()
