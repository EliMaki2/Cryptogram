import pygame
from Pyscreen import Window, App, create_sprite, import_image
import Pyscreen
import random
import time

pygame.init()

difficulty = 1

colors = [(50, 50, 50),  (50, 100, 50),  (50, 150, 50),
          (100, 50, 50), (100, 100, 50), (100, 150, 50),
          (150, 50, 50), (150, 100, 50), (150, 150, 50),

          (50, 50, 100),  (50, 100, 100),  (50, 150, 100),
          (100, 50, 100), (100, 100, 100), (100, 150, 100),
          (150, 50, 100), (150, 100, 100), (150, 150, 100),

          (50, 50, 150),  (50, 100, 150),  (50, 150, 150),
          (100, 50, 150), (100, 100, 150), (100, 150, 150),
          (150, 50, 150), (150, 100, 150), (150, 150, 150), 
          ]

active_upgrades = ["Moonpanel_Spatial", "Moonpanel_Orbital", "Moonpanel_Dots"]

class Moonpanel(Window):
    def __init__(self, width, height, x, y, color=(50,100,50), ui_tint=(200,200,200), difficulty=1):
        super().__init__(width, height, x, y, True, False, True, ui_tint, timer=600)
        self.difficulty = difficulty
        if self.difficulty < 300:
            if self.difficulty < 100:
                if self.difficulty < 50:
                    if self.difficulty < 10:
                        self.grid_x = self.difficulty + 4
                        self.grid_y = self.difficulty + 4
                    else:
                        self.grid_x = self.difficulty // 2
                        self.grid_y = self.difficulty // 2 
                else:
                    self.grid_x = self.difficulty // 10
                    self.grid_y = self.difficulty // 10 
            else:
                self.grid_x = self.difficulty // 30
                self.grid_y = self.difficulty // 30 
        else:
            self.grid_x = self.difficulty // 50
            self.grid_y = self.difficulty // 50 
        self.mousedown = False
        self.color = color
        self.start = (0, 0)
        self.end = (self.grid_x - 1, self.grid_y - 1)
        self.grid = []
        self.visited = []
        self.barriers = []
        self.gap_chance = min(0.6, 0.1 + self.difficulty*.02)
        self.dots = []
        self.dot_chance = min(0.5, 0.05 + self.difficulty*.01)
        self.orbits = []
        self.orbital_chance = min(0.7, 0.1 + self.difficulty*.01)
        if "Moonpanel_Spatial" in active_upgrades:
            if random.choice([True, False]):
                self.start = (random.randint(0, self.grid_x//2), 0+random.randint(0, min(self.difficulty//10, self.grid_y//2)))
            else:
                self.start = (0+random.randint(0, min(self.difficulty//10, self.grid_y//2)), random.randint(0, self.grid_y//2))
        self.animation_frame = 0
        self.max_animation_frames = 10
        self.finished_count = 0      

    def check_available_moves(self, x, y, path=None):
        moves = []
        if x < self.grid_x - 1:
            moves.append((x + 1, y))
        if y < self.grid_y - 1:
            moves.append((x, y + 1))
        if x > 0:
            moves.append((x - 1, y))
        if y > 0:
            moves.append((x, y - 1))
        if self.end in self.visited:
            return []
        return [
            move for move in moves
            if (not path or move not in path)
            and move not in self.visited
            and self.grid[move[0]][move[1]] != "x"
        ]

    def get_cell_ahead(self, past, position):
        if not past or len(past) < 2:
            return None
        x, y = past[-2]
        px, py = position
        dx = px - x
        dy = py - y
        ahead = (px + dx, py + dy)
        if 0 <= ahead[0] < self.grid_x and 0 <= ahead[1] < self.grid_y:
            return ahead
        return None

    def get_positive_move(self, position, available_moves):
        positive_moves = []
        for move in available_moves:
            if move[0] >= position[0] and move[1] >= position[1]:
                positive_moves.append(move)
        if positive_moves:
            return positive_moves
        return None

    def generate_path(self):
        path = [self.start]
        explored = {self.start}
        while path:
            x, y = path[-1]
            if (x, y) == self.end:
                return path
            available_moves = [
                move for move in self.check_available_moves(x, y)
                if move not in explored
            ]
            if not available_moves:
                path.pop()
                continue
            positive_moves = self.get_positive_move((x, y), available_moves) or []
            weights = [5 if move in positive_moves else 1 for move in available_moves]
            next_move = random.choices(available_moves, weights=weights, k=1)[0]
            explored.add(next_move)
            path.append(next_move)
        raise ValueError("No path exists from the start to the end")

    def generate_grid(self):
        self.grid = []
        for x in range(self.grid_x):
            col = []
            for y in range(self.grid_y):
                col.append(" ")
            self.grid.append(col)

        path = self.generate_path()

        for col in range(self.grid_x):
            for row in range(self.grid_y):
                if (col, row) not in path:
                    if random.random() < self.gap_chance:
                        self.grid[col][row] = "x"
                        self.barriers.append((col, row))
                else:
                    if "Moonpanel_Dots" in active_upgrades and (col, row) not in (self.start, self.end):
                        if random.random() < self.dot_chance:
                            self.grid[col][row] = "o"
                            self.dots.append((col, row))

        for col in range(1, self.grid_x):
            for row in range(1, self.grid_y):
                if "Moonpanel_Orbital" in active_upgrades:
                    if random.random() < self.orbital_chance:
                        orbital_amount = 0
                        for cell in ((col-1, row-1), (col-1, row), (col, row-1), (col, row)):
                            if cell in path:
                                orbital_amount += 1
                        self.orbits.append((col, row, orbital_amount))

        self.grid[self.start[0]][self.start[1]] = "s"
        self.grid[self.end[0]][self.end[1]] = "e"

    def initialize_sprites(self):
        self.sprites: dict = {"Background": [], "Paths": [], "Cells": [], "Start": [], "End": [], "Dots": [], "Orbits": [], "Animation": []}
        cell_width = self.width // (self.grid_x+1)
        cell_height = self.height // (self.grid_y+1)
        path_x_scale = cell_width / 100
        path_y_scale = cell_height / 100
        self.animation_base_scale = (path_x_scale, path_y_scale)

        for x in range((self.width//100)+2):
            for y in range((self.height//100)+2):
                sprite = create_sprite("moonpanel_background", (x)*100, (y)*100, scale_x=1, scale_y=1, tint=(round(self.color[0]*.2), round(self.color[1]*.2), round(self.color[2]*.2)))
                self.sprites["Background"].append((sprite, (x, y)))

        for col in range(self.grid_x):
            for row in range(self.grid_y):
                sprite = create_sprite("moonpanel_cell", (col+1)*cell_width, (row+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale)
                self.sprites["Cells"].append((sprite, (col, row)))

        for col in range(self.grid_x):
            for row in range(self.grid_y):
                if col + 1 < self.grid_x:
                    if self.grid[col][row] == "x" or self.grid[col+1][row] == "x":
                        costume = 2
                    else:
                        costume = 0
                    sprite = create_sprite("moonpanel_path", (col+1)*cell_width+(.5*cell_width), (row+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, costume=costume)
                    self.sprites["Paths"].append((sprite, (col, row), (col+1, row)))

        for col in range(self.grid_x):
            for row in range(self.grid_y):
                if row + 1 < self.grid_y:
                    if self.grid[col][row] == "x" or self.grid[col][row+1] == "x":
                        costume = 2
                    else:
                        costume = 0
                    sprite = create_sprite("moonpanel_path", (col+1)*cell_width, (row+1)*cell_height+(.5*cell_height), tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, rotation=90, costume=costume)
                    self.sprites["Paths"].append((sprite, (col, row), (col, row+1)))

        sprite = create_sprite("moonpanel_start", (self.start[0]+1)*cell_width, (self.start[1]+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale)
        self.sprites["Start"].append((sprite, (self.start[0], self.start[1])))
        sprite = create_sprite("moonpanel_end", (self.end[0]+1)*cell_width, (self.end[1]+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale)
        self.sprites["End"].append((sprite, (self.end[0], self.end[1])))

        for dot in self.dots:
            sprite = create_sprite("moonpanel_dot", (dot[0]+1)*cell_width, (dot[1]+1)*cell_height, scale_x=path_x_scale*.5, scale_y=path_y_scale*.5)
            self.sprites["Dots"].append((sprite, (dot[0], dot[1])))

        for orbit in self.orbits:
            sprite = create_sprite("moonpanel_orbit", (orbit[0]+1)*cell_width-(.5*cell_width), (orbit[1]+1)*cell_height-(.5*cell_height), scale_x=path_x_scale*.5, scale_y=path_y_scale*.5, costume=orbit[2]*2)
            self.sprites["Orbits"].append((sprite, (orbit[0], orbit[1])))

        for i in range(3):
            sprite = create_sprite("moonpanel_movement_animation", (-2)*cell_width, (-2)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale)
            self.sprites["Animation"].append((sprite, (-2, -2)))
        sprite = create_sprite("moonpanel_movement_animation", (-2)*cell_width, (-2)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, costume=1)
        self.sprites["Animation"].append((sprite, (-2, -2)))
        sprite = create_sprite("moonpanel_movement_animation", (-2)*cell_width, (-2)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, costume=2)
        self.sprites["Animation"].append((sprite, (-2, -2)))
        sprite = create_sprite("moonpanel_movement_animation", (-2)*cell_width, (-2)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, costume=3)
        self.sprites["Animation"].append((sprite, (-2, -2)))

    def event_loop(self, event):
        super().event_loop(event)
        if self.finished_count > 0:
            return
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.mousedown:
                self.mousedown = False
                self.visited.clear()
            else:
                mouse_pos = pygame.mouse.get_pos()
                mouse_pos = self.get_position_local(mouse_pos)
                col = round(mouse_pos[0] / (self.width // (self.grid_x + 1))) - 1
                row = round(mouse_pos[1] / (self.height // (self.grid_y + 1))) - 1
                if col == self.start[0] and row == self.start[1]:
                    self.mousedown = True
                    self.visited.append(self.start)
        if event.type == pygame.MOUSEMOTION and self.mousedown:
            mouse_pos = pygame.mouse.get_pos()
            mouse_pos = self.get_position_local(mouse_pos)
            col = round(mouse_pos[0] / (self.width // (self.grid_x + 1))) - 1
            row = round(mouse_pos[1] / (self.height // (self.grid_y + 1))) - 1
            cell_width = self.width // (self.grid_x + 1)
            cell_height = self.height // (self.grid_y + 1)
            if col < 0 or col >= self.grid_x or row < 0 or row >= self.grid_y:
                return
            if len(self.visited) == 0:
                self.visited.append(self.start)
            elif (col, row) not in self.visited:
                past_col, past_row = self.visited[-1] if self.visited else (col, row)
                if not (abs(past_col - col) + abs(past_row - row) > 1):
                    if not self.grid[col][row] == "x":
                        self.visited.append((col, row))
                        print(f"Visited cell added: ({col}, {row})")
            elif len(self.visited) > 1 and (col, row) == self.visited[-2]:
                past_col, past_row = self.visited[-1] if self.visited else (col, row)
                self.visited.pop()
                print(f"Visited cell removed: ({col}, {row})")
                for cell in self.sprites["Cells"]:
                    sprite, (cell_col, cell_row) = cell
                    if (cell_col, cell_row) == (col, row):
                        sprite.change_costume(0)
                for path in self.sprites["Paths"]:
                    sprite, (start_col, start_row), (end_col, end_row) = path
                    if ((start_col, start_row) == (col, row) and (end_col, end_row) == (past_col, past_row)) or ((end_col, end_row) == (col, row) and (start_col, start_row) == (past_col, past_row)):
                        sprite.change_costume(0)
                for cell in self.sprites["Start"]:
                    sprite, (cell_col, cell_row) = cell
                    if (cell_col, cell_row) == (col, row):
                        sprite.change_costume(0)
                for cell in self.sprites["End"]:
                    sprite, (cell_col, cell_row) = cell
                    if (cell_col, cell_row) == (col, row):
                        sprite.change_costume(0)

        self.update_animation()

    def update_animation(self):
        cell_width = self.width // (self.grid_x + 1)
        cell_height = self.height // (self.grid_y + 1)
        animation = self.sprites["Animation"]

        def place(index, cell):
            animation[index][0].x = (cell[0] + 1) * cell_width
            animation[index][0].y = (cell[1] + 1) * cell_height

        for sprite, _ in animation:
            sprite.x = -2 * cell_width
            sprite.y = -2 * cell_height

        if not self.mousedown or not self.visited:
            if not self.mousedown:
                place(4, self.start)

        slot = 0
        for move in self.check_available_moves(self.visited[-1][0] if len(self.visited) > 0 else -2, self.visited[-1][1] if len(self.visited) > 0 else -2):
            if move == self.start:
                place(4, move)
            elif move == self.end:
                place(5, move)
            elif slot < 3:
                place(slot, move)
                slot += 1

        if len(self.visited) >= 2:
            previous = self.visited[-2]
            if previous == self.start:
                place(4, previous)
            elif previous == self.end:
                place(5, previous)
            else:
                place(3, previous)

    def update_loop(self):
        super().update_loop()
        for sprite, (col, row) in self.sprites["Background"]:
            sprite.x += 2
            sprite.y += 1
            if sprite.x > self.width + 100:
                sprite.x = -100
            if sprite.y > self.height + 100:
                sprite.y = -100
        for cell in self.sprites["Cells"]:
            sprite, (cell_col, cell_row) = cell
            if (cell_col, cell_row) in self.visited:
                sprite.change_costume(1)
            else:
                sprite.change_costume(0)
        for path in self.sprites["Paths"]:
            sprite, (start_col, start_row), (end_col, end_row) = path
            if (start_col, start_row) in self.visited:
                index = self.visited.index((start_col, start_row))
                if ((end_col, end_row) == self.visited[index+1] if index+1 < len(self.visited) else False) or ((end_col, end_row) == self.visited[index-1] if index-1 >= 0 else False):
                    sprite.change_costume(1)
            else:
                sprite.change_costume(0)
            if (start_col, start_row) in self.barriers or (end_col, end_row) in self.barriers:
                sprite.change_costume(2)
        for sprite, (col, row) in self.sprites["Start"]:
            if (col, row) in self.visited:
                sprite.change_costume(1)
            else:
                sprite.change_costume(0)
        for sprite, (col, row) in self.sprites["End"]:
            if (col, row) in self.visited:
                sprite.change_costume(1)
            else:
                sprite.change_costume(0)

        progress = (self.animation_frame) / (self.max_animation_frames)
        if progress < 0:
            progress = 0
        for sprite, (col, row) in self.sprites["Animation"]:
            sprite.scale_x = self.animation_base_scale[0] * progress+0.1
            sprite.scale_y = self.animation_base_scale[1] * progress+0.1
        self.animation_frame += 1
        if self.animation_frame > self.max_animation_frames:
            self.animation_frame = -10

        if self.end in self.visited:
            dots_check = True
            for dot in self.dots:
                if not dot in self.visited:
                    dots_check = False
                    for sprite, (col, row) in self.sprites["Dots"]:
                        if (col, row) == dot:
                            if self.animation_frame < self.max_animation_frames/2:
                                sprite.change_costume(1)
                            else:
                                sprite.change_costume(0)
            orbital_check = True
            for orbital in self.orbits:
                orbit_amount = 0
                if (orbital[0], orbital[1]) in self.visited:
                    orbit_amount += 1
                if (orbital[0]-1, orbital[1]) in self.visited:
                    orbit_amount += 1
                if (orbital[0], orbital[1]-1) in self.visited:
                    orbit_amount += 1
                if (orbital[0]-1, orbital[1]-1) in self.visited:
                    orbit_amount += 1
                if orbit_amount != orbital[2]:
                    orbital_check = False
                    for sprite, (col, row) in self.sprites["Orbits"]:
                        if (col, row) == (orbital[0], orbital[1]):
                            if self.animation_frame < self.max_animation_frames/2:
                                sprite.change_costume(orbital[2]*2+1)
                            else:
                                sprite.change_costume(orbital[2]*2)
            if orbital_check and dots_check:
                if self.finished_count == 0:
                    self.finished_count = 30
                    self.ui_tint = (100, 255, 100)
        else:
            for orbital in self.orbits:
                for sprite, (col, row) in self.sprites["Orbits"]:
                    if (col, row) == (orbital[0], orbital[1]):
                        sprite.change_costume(orbital[2]*2)
            for dot in self.dots:
                for sprite, (col, row) in self.sprites["Dots"]:
                    if (col, row) == dot:
                        sprite.change_costume(0)
        if self.finished_count > 0:
            self.finished_count -= 1
        if self.finished_count == 1:
            self.closing = True


class Moonpanel_App(App):
    def __init__(self):
        super().__init__(import_image("app_moonpanel"), Moonpanel(800, 800, 100, 100, random.choice(colors)), 0, 0)

    def open_window(self):
        window = Moonpanel(800, 800, 100, 100, random.choice(colors), difficulty = difficulty)
        window.generate_grid()
        window.initialize_sprites()
        Pyscreen.windows.append(window)

if __name__ == "__main__":
    moonpanel_app_instance = Moonpanel_App()
    Pyscreen.apps.append(moonpanel_app_instance)

    test_window = Moonpanel(800, 800, 0, 0, random.choice(colors))
    test_window.generate_grid()
    test_window.initialize_sprites()
    Pyscreen.windows.append(test_window)

    running = True
    clock = pygame.time.Clock()
    screen = Pyscreen.screen
    width_ratio = Pyscreen.width_ratio
    height_ratio = Pyscreen.height_ratio
    while running:
        Pyscreen.update_screen_loop()
        Pyscreen.draw_screen_loop(screen, width_ratio, height_ratio)
        pygame.display.flip()
        for event in pygame.event.get():
            Pyscreen.event_screen_loop(event)
            if event.type == pygame.QUIT:
                running = False
        clock.tick(60)
    pygame.quit()
