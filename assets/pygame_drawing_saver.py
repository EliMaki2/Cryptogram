import pygame

def save_surface(surface, name):
    file_path = f"assets/sprite_images/{name}.png"
    pygame.image.save(surface, file_path)
    print(f"Surface saved to {file_path}")

def save_metadata(name, hitboxes: list[pygame.Rect]=[], costumes: list[str]=[]):
    file_path = f"assets/sprite_metadata/{name}.txt"
    file = open(file_path, "w")
    if hitboxes:
        for hitbox in hitboxes:
            file.write(f"hitbox= Left:{hitbox.x}, Top:{hitbox.y}, Width:{hitbox.width}, Height:{hitbox.height}\n")
    if costumes:
        for costume in costumes:
            file.write(f"costume={costume}\n")
    file.close()
    print(f"Metadata saved to {file_path}")

def save_generation_command(name, Indexes:tuple[int, int]=None, comments:tuple[str, str]=None):
    if not (Indexes is None and comments is None):
        print(f"Saving Generation with lines: {Indexes} and comments: {comments}")
        file_path = f"assets/sprite_commands/{name}.txt"
        file = open(file_path, "w")
        current = open(f"assets/pygame_drawing_saver.py", "r")
        lines = current.readlines()
        current.close()
        if not comments == None and Indexes == None:
            print(f"Searching for comments: {comments}")
            recording = False
            for line in lines:
                if line.strip() == comments[0].strip():
                    recording = True
                    print(f"Found starting comment: {comments[0]}")
                elif line.strip() == comments[1].strip():
                    recording = False
                    print(f"Found ending comment: {comments[1]}")
                elif recording:
                    file.write(line)
        if not Indexes == None and comments == None:
            print(f"Searching for lines: {Indexes}")
            starting_line, ending_line = Indexes
            for i in range(starting_line-1, ending_line):
                file.write(lines[i])
        file.close()
        print(f"Generation command saved to {file_path}")

def reset_screen(screen, width=None, height=None):
    if width is not None and height is not None:
        screen = pygame.display.set_mode((width, height))
    screen.fill((1, 1, 1))
    return screen

#Screen Sprites Start
# Draws and saves all window elements
light_color = (200, 200, 200)
dark_color = (50, 50, 50)

screen = reset_screen(pygame.display.set_mode((500, 500)))
rect = pygame.Rect(0, 0, 500, 30)
rect2 = pygame.Rect(0, 0, 500, 8)
rect3 = pygame.Rect(0, 26, 500, 4)
pygame.draw.rect(screen, light_color, rect)
save_surface(screen, "window_topbar")
pygame.draw.rect(screen, dark_color, rect2)
pygame.draw.rect(screen, dark_color, rect3)
save_surface(screen, "window_topbar_detailed")
save_metadata("window_topbar", hitboxes=[rect], costumes=["window_topbar", "window_topbar_detailed"])

screen = reset_screen(screen)
rect = pygame.Rect(0, 0, 5, 500)
rect2 = pygame.Rect(0, 0, 3, 500)
pygame.draw.rect(screen, light_color, rect)
save_surface(screen, "window_leftbar")
pygame.draw.rect(screen, dark_color, rect2)
save_surface(screen, "window_leftbar_detailed")
save_metadata("window_leftbar", hitboxes=[rect], costumes=["window_leftbar", "window_leftbar_detailed"])

screen = reset_screen(screen)
rect = pygame.Rect(0, 495, 500, 5)
rect2 = pygame.Rect(0, 497, 500, 3)
pygame.draw.rect(screen, light_color, rect)
save_surface(screen, "window_bottombar")
pygame.draw.rect(screen, dark_color, rect2)
save_surface(screen, "window_bottombar_detailed")
save_metadata("window_bottombar", hitboxes=[rect], costumes=["window_bottombar", "window_bottombar_detailed"])

screen = reset_screen(screen)
rect = pygame.Rect(495, 0, 5, 500)
rect2 = pygame.Rect(497, 0, 3, 500)
pygame.draw.rect(screen, light_color, rect)
save_surface(screen, "window_rightbar")
pygame.draw.rect(screen, dark_color, rect2)
save_surface(screen, "window_rightbar_detailed")
save_metadata("window_rightbar", hitboxes=[rect], costumes=["window_rightbar", "window_rightbar_detailed"])

screen = reset_screen(screen)
rect = pygame.Rect(470, 0, 30, 30)
pygame.draw.rect(screen, (200, 100, 100), rect)
pygame.draw.line(screen, (250, 150, 150), (475, 5), (495, 25), 2)
pygame.draw.line(screen, (250, 150, 150), (495, 5), (475, 25), 2)
save_surface(screen, "window_close_button")
pygame.draw.rect(screen, (180, 80, 80), rect, 3)
pygame.draw.line(screen, (250, 200, 200), (475, 5), (495, 25), 4)
pygame.draw.line(screen, (250, 200, 200), (495, 5), (475, 25), 4)
save_surface(screen, "window_close_button_detailed")
save_metadata("window_close_button", hitboxes=[rect], costumes=["window_close_button", "window_close_button_detailed"])

screen = reset_screen(screen)
rect = pygame.Rect(470, 470, 30, 30)
pygame.draw.rect(screen, light_color, rect)
pygame.draw.line(screen, (250, 250, 250), (500, 470), (470, 500), 2)
pygame.draw.line(screen, (250, 250, 250), (500, 480), (480, 500), 2)
pygame.draw.line(screen, (250, 250, 250), (500, 490), (490, 500), 2)
save_surface(screen, "window_resize_button")
screen = reset_screen(screen)
pygame.draw.line(screen, (250, 250, 250), (500, 470), (470, 500), 2)
pygame.draw.line(screen, (250, 250, 250), (500, 480), (480, 500), 2)
pygame.draw.line(screen, (250, 250, 250), (500, 490), (490, 500), 2)
save_surface(screen, "window_resize_button_transparent")
save_metadata("window_resize_button", hitboxes=[rect], costumes=["window_resize_button", "window_resize_button_transparent"])

screen = reset_screen(screen)
rect = pygame.Rect(440, 0, 30, 30)
inner_rect = pygame.Rect(445, 5, 20, 20)
small_rect = pygame.Rect(452, 12, 6, 6)
pygame.draw.rect(screen, (100, 100, 100), rect)
pygame.draw.rect(screen, light_color, inner_rect, 2)
save_surface(screen, "window_detail_button")
pygame.draw.rect(screen, light_color, small_rect)
pygame.draw.rect(screen, dark_color, rect, 2)
save_surface(screen, "window_detail_button_detailed")
save_metadata("window_detail_button", hitboxes=[rect], costumes=["window_detail_button", "window_detail_button_detailed"])

screen = reset_screen(screen)
step_amount = 16
step_length = (2*3.14)/step_amount
rect = pygame.Rect(10, 35, 50, 50)
pygame.draw.circle(screen, dark_color, (35, 60), 26)
save_surface(screen, "timer_0")
costumes = ["timer_0"]
for step in range(step_amount):
    start_angle = (step+(step_amount//4)) * step_length
    end_angle = (step+1+(step_amount//4)) * step_length
    pygame.draw.arc(screen, light_color, rect, start_angle, end_angle, 20)
    save_surface(screen, f"timer_{step+1}")
    costumes.append(f"timer_{step+1}")
save_metadata("timer", hitboxes=[rect], costumes=costumes)

#Screen Sprites End
save_generation_command("screen_sprites", comments = ("#Screen Sprites Start", "#Screen Sprites End"))

#Moonpanel Sprites Start
#Draws all the sprites for the moonpanel cryptogram
deactive_color = (50, 50, 50)
active_color = (200, 200, 200)
error_color = (100, 30, 30)
dim_color = (20, 20, 20)
black_color = (5, 5, 5)

screen = reset_screen(screen, 20, 20)
rect = pygame.Rect(0, 0, 20, 20)
pygame.draw.circle(screen, deactive_color, (10, 10), 10)
save_surface(screen, "moonpanel_cell_empty")
pygame.draw.circle(screen, active_color, (10, 10), 10)
save_surface(screen, "moonpanel_cell_full")
save_metadata("moonpanel_cell", hitboxes=[rect], costumes=["moonpanel_cell_empty", "moonpanel_cell_full"])

screen = reset_screen(screen, 40, 40)
rect = pygame.Rect(0, 0, 40, 40)
points = [(5, 20), (20, 5), (35, 20), (20, 35)]
pygame.draw.polygon(screen, deactive_color, points)
save_surface(screen, "moonpanel_end_empty")
pygame.draw.polygon(screen, active_color, points)
save_surface(screen, "moonpanel_end_full")
save_metadata("moonpanel_end", hitboxes=[rect], costumes=["moonpanel_end_empty", "moonpanel_end_full"])

screen = reset_screen(screen, 40, 40)
rect = pygame.Rect(0, 0, 40, 40)
pygame.draw.circle(screen, deactive_color, (20, 20), 15)
save_surface(screen, "moonpanel_start_empty")
pygame.draw.circle(screen, active_color, (20, 20), 15)
save_surface(screen, "moonpanel_start_full")
save_metadata("moonpanel_start", hitboxes=[rect], costumes=["moonpanel_start_empty", "moonpanel_start_full"])

screen = reset_screen(screen, 120, 30)
rect = pygame.Rect(15, 10, 90, 10)
pygame.draw.rect(screen, deactive_color, rect)
save_surface(screen, "moonpanel_path_empty")
pygame.draw.rect(screen, active_color, rect)
save_surface(screen, "moonpanel_path_full")
screen = reset_screen(screen, 120, 30)
rect1 = pygame.Rect(15, 10, 30, 10)
rect2 = pygame.Rect(75, 10, 30, 10)
pygame.draw.rect(screen, deactive_color, rect1)
pygame.draw.rect(screen, deactive_color, rect2)
save_surface(screen, "moonpanel_path_gap")
save_metadata("moonpanel_path", hitboxes=[rect], costumes=["moonpanel_path_empty", "moonpanel_path_full", "moonpanel_path_gap"])

screen = reset_screen(screen, 30, 30)
rect = pygame.Rect(0, 0, 30, 30)
pygame.draw.circle(screen, black_color, (15, 15), 8)
save_surface(screen, "moonpanel_dot")
pygame.draw.circle(screen, error_color, (15, 15), 8)
save_surface(screen, "moonpanel_dot_flashing")
save_metadata("moonpanel_dot", hitboxes=[rect], costumes=["moonpanel_dot", "moonpanel_dot_flashing"])

screen = reset_screen(screen, 120, 120)
rect = pygame.Rect(20, 20, 80, 80)
orbit_lone = pygame.Rect(45, 45, 30, 30)
orbit_half1 = pygame.Rect(30, 45, 25, 30)
orbit_half2 = pygame.Rect(65, 45, 25, 30)
orbit1 = pygame.Rect(30, 30, 25, 25)
orbit2 = pygame.Rect(65, 30, 25, 25)
orbit3 = pygame.Rect(30, 65, 25, 25)
orbit4 = pygame.Rect(65, 65, 25, 25)

pygame.draw.rect(screen, active_color, orbit_lone, 5)
save_surface(screen, "moonpanel_orbit0")
pygame.draw.rect(screen, error_color, orbit_lone, 5)
save_surface(screen, "moonpanel_orbit0_flashing")
screen = reset_screen(screen)
pygame.draw.rect(screen, active_color, orbit_lone)
save_surface(screen, "moonpanel_orbit1")
pygame.draw.rect(screen, error_color, orbit_lone)
save_surface(screen, "moonpanel_orbit1_flashing")
screen = reset_screen(screen)
pygame.draw.rect(screen, active_color, orbit_half1)
pygame.draw.rect(screen, active_color, orbit_half2)
save_surface(screen, "moonpanel_orbit2")
pygame.draw.rect(screen, error_color, orbit_half1)
pygame.draw.rect(screen, error_color, orbit_half2)
save_surface(screen, "moonpanel_orbit2_flashing")
screen = reset_screen(screen)
pygame.draw.rect(screen, active_color, orbit1)
pygame.draw.rect(screen, active_color, orbit2)
pygame.draw.rect(screen, active_color, orbit3)
save_surface(screen, "moonpanel_orbit3")
pygame.draw.rect(screen, error_color, orbit1)
pygame.draw.rect(screen, error_color, orbit2)
pygame.draw.rect(screen, error_color, orbit3)
save_surface(screen, "moonpanel_orbit3_flashing")
screen = reset_screen(screen)
pygame.draw.rect(screen, active_color, orbit1)
pygame.draw.rect(screen, active_color, orbit2)
pygame.draw.rect(screen, active_color, orbit3)
pygame.draw.rect(screen, active_color, orbit4)
save_surface(screen, "moonpanel_orbit4")
pygame.draw.rect(screen, error_color, orbit1)
pygame.draw.rect(screen, error_color, orbit2)
pygame.draw.rect(screen, error_color, orbit3)
pygame.draw.rect(screen, error_color, orbit4)
save_surface(screen, "moonpanel_orbit4_flashing")
save_metadata("moonpanel_orbit", hitboxes=[rect], costumes=["moonpanel_orbit0", "moonpanel_orbit0_flashing", "moonpanel_orbit1", "moonpanel_orbit1_flashing", "moonpanel_orbit2", "moonpanel_orbit2_flashing", "moonpanel_orbit3", "moonpanel_orbit3_flashing", "moonpanel_orbit4", "moonpanel_orbit4_flashing"])

screen = reset_screen(screen, 20, 20)
rect = pygame.Rect(0, 0, 20, 20)
pygame.draw.circle(screen, active_color, (10, 10), 10, 4)
save_surface(screen, "moonpanel_movement_avalible_animation")
screen = reset_screen(screen)
pygame.draw.circle(screen, error_color, (10, 10), 10, 2)
save_surface(screen, "moonpanel_movement_undo_animation")
screen = reset_screen(screen, 40, 40)
pygame.draw.circle(screen, active_color, (20, 20), 15, 3)
save_surface(screen, "moonpanel_movement_start_animation")
screen = reset_screen(screen, 40, 40)
points = [(5, 20), (20, 5), (35, 20), (20, 35)]
pygame.draw.polygon(screen, active_color, points, 3)
save_surface(screen, "moonpanel_movement_end_animation") 
save_metadata("moonpanel_movement_animation", hitboxes=[rect], costumes=["moonpanel_movement_avalible_animation", "moonpanel_movement_undo_animation", "moonpanel_movement_start_animation", "moonpanel_movement_end_animation"])

screen = reset_screen(screen, 100, 100)
rect = pygame.Rect(0, 0, 100, 100)
rect2 = pygame.Rect(50, 0, 50, 50)
rect3 = pygame.Rect(0, 50, 50, 50)
pygame.draw.rect(screen, dim_color, rect)
pygame.draw.rect(screen, black_color, rect2)
pygame.draw.rect(screen, black_color, rect3)

save_surface(screen, "moonpanel_background")
save_metadata("moonpanel_background", hitboxes=[rect], costumes=["moonpanel_background"])

#Moonpanel Sprites End
save_generation_command("Moonpanel Sprites", comments=("#Moonpanel Sprites Start", "#Moonpanel Sprites End"))

#AppSprites Start
screen = reset_screen(screen, 70, 70)
rect = pygame.Rect(5, 5, 60, 60)
pygame.draw.rect(screen, (50, 50, 50), rect)
for i in range(1,7):
    pygame.draw.line(screen, (100, 100, 200), (i * 9.9, 9), (i * 9.9, 59), 2)
    pygame.draw.line(screen, (100, 100, 200), (9, i * 9.9), (59, i * 9.9), 2)
save_surface(screen, "app_moonpanel")
save_metadata("app", hitboxes=[rect], costumes=["app_moonpanel"])
#AppSprites End