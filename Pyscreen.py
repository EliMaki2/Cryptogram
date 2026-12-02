import pygame
import math

pygame.init()

desktop_sizes = pygame.display.get_desktop_sizes()
user_width, user_height = desktop_sizes[0]
user_width -= 30
user_height -= 30
target_width = 1920
target_height = 1080
width_ratio = user_width / target_width
height_ratio = user_height / target_height
print(f"User screen size: width={user_width}, height={user_height}, target_width={target_width}, target_height={target_height}, width_ratio={width_ratio}, height_ratio={height_ratio}")

screen = pygame.display.set_mode((target_width*width_ratio, target_height*height_ratio))

def import_image(name, colorkey=(1, 1, 1)):
    image = pygame.image.load(f"assets/sprite_images/{name}.png")
    image.set_colorkey(colorkey)
    return image

mouse_down = False

def point_to_logical(point):
    return (point[0] / width_ratio, point[1] / height_ratio)

def put_item_on_top(list, item):
    if item in list:
        list.remove(item)
    list.append(item)

class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def add(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def subtract(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def multiply(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    def normalise(self):
        magnitude = self.magnitude()
        if magnitude == 0:
            return Vector(0, 0)
        return Vector(self.x / magnitude, self.y / magnitude)

    def magnitude(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def to_tuple(self):
        return (self.x, self.y)

class Sprite:
    def __init__(
            self, 
            image, 
            x, 
            y, 
            hitboxes:list[pygame.Rect]=None, 
            scale=1, 
            rotation=0, 
            pivot:tuple[int,int]=(0,0), 
            scale_x=None, 
            scale_y=None, 
            costumes=None):
        self.image = image
        self.x = x
        self.y = y
        self.scale_x = scale if scale_x is None else scale_x
        self.scale_y = scale if scale_y is None else scale_y
        if self.scale_x <= 0 or self.scale_y <= 0:
            raise ValueError("Sprite scale factors must be positive")
        self.rotation = rotation
        self._original_hitboxes = [hitbox.copy() for hitbox in (hitboxes or [])]
        self.hitboxes = []
        self.pivot_offset = pivot
        self._update_hitboxes()
        self.costumes = costumes

    @property
    def pivot(self):
        return (self.x + self.pivot_offset[0], self.y + self.pivot_offset[1])

    def _scaled_size(self):
        return (
            max(1, round(self.image.get_width() * self.scale_x)),
            max(1, round(self.image.get_height() * self.scale_y)),
        )

    def _image_center(self):
        pivot_offset = pygame.math.Vector2(self.pivot[0] - self.x, self.pivot[1] - self.y)
        rotated_offset = pivot_offset.rotate(-self.rotation)
        return (self.pivot[0] + rotated_offset[0], self.pivot[1] + rotated_offset[1])

    def _update_hitboxes(self):
        width, height = self._scaled_size()
        image_width, image_height = self.image.get_size()
        center = pygame.Rect(0, 0, 0, 0)
        center.center = self._image_center()
        hitboxes = []
        for hitbox in self._original_hitboxes:
            points = []
            for x, y in (hitbox.topleft, hitbox.topright, hitbox.bottomleft, hitbox.bottomright):
                offset = pygame.math.Vector2(
                    x * width / image_width - width / 2,
                    y * height / image_height - height / 2,
                ).rotate(-self.rotation)
                points.append((center.centerx + offset.x, center.centery + offset.y))
            left = math.floor(round(min(point[0] for point in points), 9))
            top = math.floor(round(min(point[1] for point in points), 9))
            right = math.ceil(round(max(point[0] for point in points), 9))
            bottom = math.ceil(round(max(point[1] for point in points), 9))
            hitboxes.append(pygame.Rect(left, top, right - left, bottom - top))
        self.hitboxes = hitboxes

    def draw_loop(self, target_surface):
        scaled_image = pygame.transform.smoothscale(self.image, self._scaled_size())
        rotated_image = pygame.transform.rotozoom(scaled_image, self.rotation, 1)
        rect = rotated_image.get_rect(center=self._image_center())
        target_surface.blit(rotated_image, rect.topleft)

    def rotate(self, angle):
        self.rotation += angle
        self._update_hitboxes()

    def change_costume(self, index):
        if index < 0 or index >= len(self.costumes):
            raise ValueError("Invalid costume index")
        self.image = self.costumes[index]
        self._update_hitboxes()

    def scale(self, factor_x=1, factor_y=None):
        if factor_y is None:
            factor_y = factor_x
        if factor_x <= 0 or factor_y <= 0:
            raise ValueError("Sprite scale factors must be positive")
        self.scale_x *= factor_x
        self.scale_y *= factor_y
        self._update_hitboxes()

    def collide_point(self, point):
        for hitbox in self.hitboxes:
            if hitbox.collidepoint(point):
                return True
        return False

def create_sprite(name, x, y, tint=(0,0,0), scale=1, rotation=0, pivot=(0,0), scale_x=None, scale_y=None, costume=0):
    costumes = []
    hitboxes = []
    file = open(f"assets/sprite_metadata/{name}.txt", "r")
    for line in file.readlines()[1:]:
        if line.startswith("hitbox="):
            parts = line.strip().split(", ")
            hitbox = pygame.Rect(
                int(parts[0].split(":")[1]),
                int(parts[1].split(":")[1]),
                int(parts[2].split(":")[1]),
                int(parts[3].split(":")[1])
            )
            hitboxes.append(hitbox)
        elif line.startswith("costume="):
            costume_image = pygame.image.load(f"assets/sprite_images/{line.strip().split('=')[1]}.png")
            costume_image.set_colorkey((1, 1, 1))
            costume_surface = pygame.Surface(costume_image.get_size(), pygame.SRCALPHA)
            costume_surface.blit(costume_image, (0, 0))
            tint_surface = pygame.Surface(costume_image.get_size(), pygame.SRCALPHA)
            tint_surface.fill((*tint, 0))
            costume_surface.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
            costumes.append(costume_surface)
    file.close()
    image = costumes[costume]
    image.set_colorkey((1, 1, 1))
    image_surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    image_surface.blit(image, (0, 0))
    tint_surface = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    tint_surface.fill((*tint, 0))
    image_surface.blit(tint_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    image = image_surface
    sprite = Sprite(image, x, y, hitboxes=hitboxes, scale=scale, rotation=rotation, pivot=pivot, scale_x=scale_x, scale_y=scale_y, costumes=costumes)
    print(f"Created sprite with image {name} at position ({x}, {y}) with hitboxes {hitboxes} and costumes {costumes}, current costume: {costume}")
    return sprite

class Window:
    def __init__(self, width, height, x, y, draggable=True, resizable=True, closable=True, detailable=True, ui_tint=(200,200,200), sprites: dict[str, list[Sprite]]={}, timer = -1):
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.screen = pygame.Surface((self.width, self.height))
        self.sprites = sprites
        self.closing = False
        self.closable = closable
        self.selected = False
        self.dragging = False
        self.resizing = False
        self.draggable = draggable
        self.resizable = resizable
        self.detail_toggle = False
        self.detailable = detailable
        self.drag_offset = (0, 0)
        self.animation_frame = 0
        self.ui_tint = ui_tint
        self.ui_elements = {"topbar": create_sprite("window_topbar", 0, 0), "rightbar": create_sprite("window_rightbar", 0, 0), "leftbar": create_sprite("window_leftbar", 0, 0), "bottombar": create_sprite("window_bottombar", 0, 0), "resize_button": create_sprite("window_resize_button", 0, 0), "close_button": create_sprite("window_close_button", 0, 0), "detail_button": create_sprite("window_detail_button", 0, 0), "timer": create_sprite("timer", 0, 0)}
        self.timer = timer
        self.max_time = timer

    def get_screen(self):
        return self.screen

    def is_in_screen(self, position):
        local_x, local_y = self.get_position_local(position)
        if local_x < 0 or local_y < 0 or local_x >= self.width or local_y >= self.height:
            return False
        return True

    def is_in_topbar(self, position):
        if not self.is_in_screen(position):
            return False
        local_x, local_y = self.get_position_local(position)
        if local_y < 0 or local_y >= 30:  # Assuming top bar height is 30 pixels
            return False
        return True

    def is_in_close_button(self, position):
        if not self.is_in_screen(position):
            return False
        if not self.is_in_topbar(position):
            return False
        local_x, local_y = self.get_position_local(position)
        if local_x < self.width - 35 or local_x >= self.width+5:  # Assuming close button is 30x30 pixels at top-right
            return False
        return True

    def is_in_resize_button(self, position):
        if not self.is_in_screen(position):
            return False
        local_x, local_y = self.get_position_local(position)
        if local_x < self.width - 35 or local_x >= self.width+5:  # Assuming resize button is 30x30 pixels at bottom-right
            return False
        if local_y < self.height - 35 or local_y >= self.height+5:
            return False
        return True

    def is_in_detail_button(self, position):
        if not self.is_in_screen(position):
            return False
        if not self.is_in_topbar(position):
            return False
        local_x, local_y = self.get_position_local(position)
        if local_x < self.width - 70 or local_x >= self.width-40:  # Assuming detail button is 30x30 pixels at top-right, next to close button
            return False
        if local_y < 0 or local_y >= 30:
            return False
        return True

    def get_position_local(self, position):
        position = point_to_logical(position)
        local_x = position[0] - self.x
        local_y = position[1] - self.y
        return (local_x, local_y)

    def draw_loop(self, target_surface):
        self.screen.fill((0, 0, 0))
        ui = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for height in range(1+(self.height//500)):
            ui.blit(self.ui_elements["leftbar"].image, (0, height*500))
            ui.blit(self.ui_elements["rightbar"].image, (self.width - self.ui_elements["rightbar"].image.get_width(), height*500))
        for width in range(1+(self.width//500)):
            ui.blit(self.ui_elements["topbar"].image, (width*500, 0))
            ui.blit(self.ui_elements["bottombar"].image, (width*500, self.height - self.ui_elements["bottombar"].image.get_height()))
        if self.detailable:
            ui.blit(self.ui_elements["detail_button"].image, (self.width - self.ui_elements["detail_button"].image.get_width(), 0))
        if self.closable:
            ui.blit(self.ui_elements["close_button"].image, (self.width - self.ui_elements["close_button"].image.get_width(), 0))
        if self.resizable:
            ui.blit(self.ui_elements["resize_button"].image, (self.width - self.ui_elements["resize_button"].image.get_width(), self.height - self.ui_elements["resize_button"].image.get_height()))
        if self.timer != -1:
            ui.blit(self.ui_elements["timer"].image, (0, 0))
        ui.fill(self.ui_tint, special_flags=pygame.BLEND_RGB_MULT)
        selection = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        selection.fill((255, 255, 200, 50))  # Semi-transparent overlay for selection effect

        for key in self.sprites:
            for sprite in self.sprites[key]:
                sprite = sprite[0]
                sprite.draw_loop(self.screen)

        self.screen.blit(ui, (0, 0))
        if self.selected:
            self.screen.blit(selection, (0, 0))
        target_surface.blit(self.screen, (0, 0))

    def update_loop(self):
        global selected_window
        if selected_window == self:
            if self.timer != -1:
                self.timer -= 1
            if self.timer == 0:
                self.closing = True
        if self.timer != -1:
            self.ui_elements["timer"].change_costume(round(self.timer / self.max_time * (len(self.ui_elements["timer"].costumes)-1)))
        if self.dragging:
            mouse_pos = pygame.mouse.get_pos()
            mouse_x, mouse_y = point_to_logical(mouse_pos)
            self.x = mouse_x + self.drag_offset[0]
            self.y = mouse_y + self.drag_offset[1]
        if self.resizing:
            mouse_pos = pygame.mouse.get_pos()
            mouse_x, mouse_y = point_to_logical(mouse_pos)
            self.width = round(max(60, mouse_x - self.x+10))
            self.height = round(max(60, mouse_y - self.y+10))
            self.screen = pygame.Surface((self.width, self.height))
        if self.x < 0 or self.x + self.width > target_width:
            self.x = max(0, min(self.x, target_width - self.width))
        if self.y < 0 or self.y + self.height > target_height:
            self.y = max(0, min(self.y, target_height - self.height))
        if self.detail_toggle:
            for key in self.ui_elements:
                if not key == "timer":
                    self.ui_elements[key].change_costume(1)
        else:
            for key in self.ui_elements:
                if not key == "timer":
                    self.ui_elements[key].change_costume(0)

    def event_loop(self, event):
        global selected_window, mouse_down
        mouse_pos = pygame.mouse.get_pos()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_in_topbar(mouse_pos) and self.draggable:
                mouse_local = point_to_logical(mouse_pos)
                drag_x = self.x - mouse_local[0]
                drag_y = self.y - mouse_local[1]
                if not self.dragging:
                    self.drag_offset = (drag_x, drag_y)
                self.dragging = True
            if self.is_in_resize_button(mouse_pos) and self.resizable:
                self.resizing = True
            if self.is_in_detail_button(mouse_pos) and self.detailable:
                self.detail_toggle = not self.detail_toggle
            if self.is_in_close_button(mouse_pos) and self.closable:
                self.closing = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
            self.resizing = False

windows:list[Window] = []
selected_window: Window | None = None

class App:
    def __init__(self, image, window:Window, x, y, size = 50, single_open=True):
        self.image = image
        self.x = x
        self.y = y
        self.size = size
        self.clicked = False
        self.double_click_time = 0
        self.window_to_open = window
        self.single_open = single_open
        self.dragging = False
        self.drag_offset = (0, 0)

    def is_in_app(self, position):
        if position[0] > self.x and position[0] < self.x+self.size and position[1] > self.y and position[1] < self.y + self.size:
            return True
        return False 

    def open_window(self):
        window = Window(self.window_to_open.width, self.window_to_open.height, self.window_to_open.x, self.window_to_open.y, ui_tint=self.window_to_open.ui_tint)
        global selected_window
        if not selected_window:
            selected_window = window
        windows.append(window)

    def draw_loop(self,screen:pygame.Surface):
        image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        image.blit(self.image, (0, 0))
        screen.blit(image, (0,0))

    def update_loop(self):
        if self.double_click_time > 0:
            self.double_click_time -= 1
        if self.dragging:
            mouse_pos = pygame.mouse.get_pos()
            mouse_pos = point_to_logical(mouse_pos)
            self.x = mouse_pos[0] - self.drag_offset[0]
            self.y = mouse_pos[1] - self.drag_offset[1]
        
    def event_loop(self,event):
        mouse_pos = pygame.mouse.get_pos()
        mouse_pos = point_to_logical(mouse_pos)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_in_app(mouse_pos):
                if not self.clicked:
                    if self.double_click_time > 0:
                        self.open_window()
                        self.double_click_time = 0
                    else:
                        self.double_click_time = 30
                else:
                    self.dragging = True
                    self.drag_offset = (mouse_pos[0] - self.x, mouse_pos[1] - self.y)
                self.clicked = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.clicked = False
            self.dragging = False
            self.drag_offset = (0, 0)

apps:list[App] = []

def update_screen_loop():
    for window in windows:
        window.update_loop()
        if window.closing:
            windows.remove(window)
    for app in apps:
        app.update_loop()

def event_screen_loop(event):
    global selected_window
    for window in windows:
        if selected_window != window:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if window.is_in_screen(event.pos):
                    selected_window = window
                    put_item_on_top(windows, window)
            continue
        window.event_loop(event)
    for app in apps:
        app.event_loop(event)

def draw_screen_loop(target_surface, width_scale, height_scale):
    target_surface.fill((50, 50, 50))
    for app in apps:
        app_surface = pygame.Surface((app.size, app.size), pygame.SRCALPHA)
        app.draw_loop(app_surface)
        scaled_app_surface = pygame.transform.scale(
            app_surface,
            (int(app.size * width_scale), int(app.size * height_scale))
        )
        target_surface.blit(
            scaled_app_surface,
            (int(app.x * width_scale), int(app.y * height_scale))
        )
    for window in windows:
        window_surface = pygame.Surface((window.width, window.height))
        window.draw_loop(window_surface)
        scaled_surface = pygame.transform.scale(
            window_surface,
            (int(window.width * width_scale), int(window.height * height_scale))
        )
        target_surface.blit(
            scaled_surface,
            (int(window.x * width_scale), int(window.y * height_scale))
        )

if __name__ == "__main__":
    running = True
    clock = pygame.time.Clock()
    windows.append(Window(500, 500, 500, 500))
    windows.append(Window(100, 100, 100, 100))
    windows.append(Window(200, 200, 150, 150))
    windows.append(Window(300, 300, 200, 200))
    while running:
        update_screen_loop()
        draw_screen_loop(screen, width_ratio, height_ratio)
        pygame.display.flip()
        for event in pygame.event.get():
            event_screen_loop(event)
            if event.type == pygame.QUIT:
                running = False
        clock.tick(60)
    pygame.quit()