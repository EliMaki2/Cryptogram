import pygame

def save_surface_to_file(surface, file_path, sprite=False, hitboxes: list[pygame.Rect]=None, save_generation_command=False, costume: list[str]=None):
    name = file_path.split("/")[-1]
    name = name.replace(".png", "")
    if sprite:
        if hitboxes:
            data_file_path = file_path.replace(".png", ".txt")
            data_file_path = data_file_path.split("/")
            data_file_path[1:-1] = ["sprite_metadata"]
            data_file_path[-1] = data_file_path[-1]
            data_file_path = "/".join(data_file_path)
            file = open(data_file_path, "w")
            file.write(f"Hitboxes for sprite {name}\n")
            for hitbox in hitboxes:
                file.write(f"hitbox= Left:{hitbox.x}, Top:{hitbox.y}, Width:{hitbox.width}, Height:{hitbox.height}\n")
        if costume:
            for c in costume:
                file.write(f"costume={c}\n")
            file.close()
        if save_generation_command:
            current = open("assets/pygame_drawing_saver.py", "r")
            current_code = []
            generation_command = False
            for line in current:
                if "#END WRITING GENERATION COMMAND" in line:
                    generation_command = False
                    continue
                if generation_command:
                    if line.strip() == "":
                        continue
                    current_code.append(line)
                if "#BEGIN WRITING GENERATION COMMAND" in line:
                    #END WRITING GENERATION COMMAND
                    generation_command = True
                    continue
            current.close()
            command_file_path = file_path.replace(".png", "_generation_command.txt")
            command_file_path = command_file_path.split("/")
            command_file_path[-1] = "sprite_metadata/" + command_file_path[-1]
            command_file_path = "/".join(command_file_path)
            file = open(command_file_path, "w")
            file.write(f"Generation command for sprite {name}\n\n")
            for line in current_code:
                file.write(line)
            file.close()
    pygame.image.save(surface, file_path)
    print(f"{name} saved to {file_path}")

#BEGIN WRITING GENERATION COMMAND
name = "moonpanel_path_full"
screen = pygame.display.set_mode((100, 20))
pygame.display.set_caption(f"Pygame Drawing Saver")
screen.fill((1, 1, 1)) # transparent masked color
#user drawing code starts here
rect = pygame.Rect(15, 5, 70, 10)
pygame.draw.rect(screen, (150,150,150), rect)
hitboxes = [rect]
costumes = [name, "moonpanel_path_full", "moonpanel_path_empty_gap"]
#END WRITING GENERATION COMMAND
pygame.display.flip()
#save_surface_to_file(screen, f"assets/{name}.png", True, hitboxes, True, costume=costumes)
save_surface_to_file(screen, f"assets/{name}.png")
pygame.quit()