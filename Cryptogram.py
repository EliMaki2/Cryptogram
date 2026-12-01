import pygame
from Pyscreen import Window, create_sprite
import Pyscreen
import random
import time

pygame.init()

active_upgrades = []

class Moonpanel(Window):
    def __init__(self, width, height, x, y, color=(50,100,50), ui_tint=(200,200,200), difficulty=1):
        super().__init__(width, height, x, y, True, False, True, ui_tint)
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
        self.color = color
        self.start = (0, 0)
        self.end = (self.grid_x - 1, self.grid_y - 1)
        self.grid = []
        self.visited = []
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
        self.sprite_dict = {"Cells": (0,0), "Hpaths": (0,0), "Vpaths": (0,0), "Start": (0,0), "End": (0,0), "Dots": (0,0), "Orbits": (0,0), "Animations": (0,0)}
        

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
                else:
                    if "Moonpanel_Dots" in active_upgrades:
                        if random.random() < self.dot_chance:
                            self.grid[col][row] = "o"
                            self.dots.append((col, row))

        for col in range(1, self.grid_x):
            for row in range(1, self.grid_y):
                if "Moonpanel_Orbital" in active_upgrades:
                    if random.random() < self.orbital_chance:
                        orbital_amount = 0
                        if self.grid[col-1][row-1] in path:
                            orbital_amount += 1
                        if self.grid[col-1][row] in path:
                            orbital_amount += 1
                        if self.grid[col][row-1] in path:
                            orbital_amount += 1
                        if self.grid[col][row] in path:
                            orbital_amount += 1
                        self.orbits.append((col, row, orbital_amount))

        self.grid[self.start[0]][self.start[1]] = "s"
        self.grid[self.end[0]][self.end[1]] = "e"

        self.visited = [(self.start[0], self.start[1])]

    def initialize_sprites(self):
        self.sprites = []
        self.sprite_dict = {"Cells": (0, 0), "Hpaths": (0, 0), "Vpaths": (0, 0), "Start": (0, 0), "End": (0, 0), "Dots": (0, 0), "Orbits": (0, 0), "Animations": (0, 0)}
        sprite_list_top = 0
        cell_width = self.width // (self.grid_x+1)
        cell_height = self.height // (self.grid_y+1)
        path_x_scale = cell_width / 60
        path_y_scale = cell_height / 60

        temp = sprite_list_top
        for col in range(self.grid_x):
            for row in range(self.grid_y):
                self.sprites.append(create_sprite("moonpanel_cell_empty", (col+1)*cell_width, (row+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale))
                sprite_list_top += 1
        self.sprite_dict["Cells"] = (temp, sprite_list_top)

        temp = sprite_list_top
        for col in range(self.grid_x):
            for row in range(self.grid_y):
                if col + 1 < self.grid_x:
                    if self.grid[col][row] == "x" or self.grid[col+1][row] == "x":
                        costume = 3
                    else:
                        costume = 0
                    self.sprites.append(create_sprite("moonpanel_path_empty", (col+1)*cell_width+(.5*cell_width), (row+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, costume=costume))
                    sprite_list_top += 1
        self.sprite_dict["Hpaths"] = (temp, sprite_list_top)

        temp = sprite_list_top
        for col in range(self.grid_x):
            for row in range(self.grid_y):
                if row + 1 < self.grid_y:
                    if self.grid[col][row] == "x" or self.grid[col][row+1] == "x":
                        costume = 3
                    else:
                        costume = 0
                    self.sprites.append(create_sprite("moonpanel_path_empty", (col+1)*cell_width, (row+1)*cell_height+(.5*cell_height), tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale, rotation=90, costume=costume))
                    sprite_list_top += 1
        self.sprite_dict["Vpaths"] = (temp, sprite_list_top)

        temp = sprite_list_top
        self.sprites.append(create_sprite("moonpanel_start", (self.start[0]+1)*cell_width, (self.start[1]+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale))
        sprite_list_top += 1
        self.sprite_dict["Start"] = (temp, sprite_list_top)

        temp = sprite_list_top
        self.sprites.append(create_sprite("moonpanel_end_empty", (self.end[0]+1)*cell_width, (self.end[1]+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale))
        sprite_list_top += 1
        self.sprite_dict["End"] = (temp, sprite_list_top)

        temp = sprite_list_top
        for dot in self.dots:
            self.sprites.append(create_sprite("moonpanel_dot", (dot[0]+1)*cell_width, (dot[1]+1)*cell_height, tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale))
            sprite_list_top += 1
        self.sprite_dict["Dots"] = (temp, sprite_list_top)

        temp = sprite_list_top
        for orbit in self.orbits:
            self.sprites.append(create_sprite("moonpanel_orbit", (orbit[0]+1)*cell_width-(.5*cell_width), (orbit[1]+1)*cell_height-(.5*cell_height), tint=self.color, scale_x=path_x_scale, scale_y=path_y_scale))
            sprite_list_top += 1
        self.sprite_dict["Orbits"] = (temp, sprite_list_top)


    def event_loop(self, event):
        super().event_loop(event)
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            col = mouse_pos[0] // (self.width // self.grid_x)
            row = mouse_pos[1] // (self.height // self.grid_y)
            cell_width = self.width // (self.grid_x+1)
            cell_height = self.height // (self.grid_y+1)
            if (col, row) not in self.visited:
                past_col, past_row = self.visited[-1] if self.visited else (col, row)
                if abs(past_col - col) <= 1 and abs(past_row - row) <= 1:
                    self.visited.append((col, row))
                    past_col, past_row = self.visited[-1] if self.visited else (col, row)
                    target = (0,0)
                    if past_col == col:
                        lowest_row = min(past_row, row)
                        target = (col, lowest_row)
                        rotation = "Vpaths"
                        print(f"Vertical path detected at column {col}, lowest row {lowest_row}")
                    if past_row == row:
                        lowest_col = min(past_col, col)
                        target = (lowest_col, row)
                        rotation = "Hpaths"
                        print(f"Horizontal path detected at row {row}, lowest column {lowest_col}")
                    index_change = self.sprite_dict[rotation][0]
                    index_change += target[0]*self.grid_y + target[1]
                    sprite:Pyscreen.Sprite = self.sprites[index_change]
                    sprite.change_costume(2)
                    print(f"Changed costume for path at index {index_change}")
                    index_change = self.sprite_dict["Cells"][0]
                    index_change += col*self.grid_y + row
                    sprite:Pyscreen.Sprite = self.sprites[index_change]
                    sprite.change_costume(2)
                    print(f"Changed costume for cell at index {index_change}")


    def update_loop(self):
        super().update_loop()

if __name__ == "__main__":
    test_panel = Moonpanel(800, 800, 0, 0)
    test_panel.generate_grid()
    test_panel.initialize_sprites()
    Pyscreen.windows.append(test_panel)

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
