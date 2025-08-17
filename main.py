from ursina import *
from settings import *

app = Ursina()

blocks = []

class Player(Entity):
    def __init__(self, **kwargs):
        super().__init__()
        self.speed = PLAYER_SPEED
        self.turn_speed = PLAYER_TURN_SPEED
        self.direction = 0  # Кут повороту в градусах
        self.height = 2  # Зріст гравця
        self.camera_pivot = Entity(parent=self, y=self.height-0.5)
        camera.parent = self.camera_pivot
        camera.position = (0, 0, 0)
        camera.rotation = (0, 0, 0)
        camera.fov = 90
        mouse.locked = True
        self.apply_knockback = False
        
        for key, value in kwargs.items():
            setattr(self, key, value)

    def update(self):
        # Обробка руху
        move_direction = Vec3(0, 0, 0)
        
        if held_keys['w']:
            move_direction += Vec3(math.sin(math.radians(self.direction)), 0, math.cos(math.radians(self.direction)))
        if held_keys['s']:
            move_direction -= Vec3(math.sin(math.radians(self.direction)), 0, math.cos(math.radians(self.direction)))
        if held_keys['a']:
            camera.rotation -= Vec3(0, self.turn_speed, 0)
        if held_keys['d']:
            camera.rotation += Vec3(0, self.turn_speed, 0)

        # Нормалізація вектора руху
        if move_direction.length() > 0:
            move_direction = move_direction.normalized()
        
        self.position += move_direction * self.speed * time.dt

        # Обробка повороту камери мишею
        if mouse.locked:
            self.direction -= mouse.velocity[0] * self.turn_speed * 40
            self.camera_pivot.rotation_x -= mouse.velocity[1] * self.turn_speed * 40
            self.camera_pivot.rotation_x = clamp(self.camera_pivot.rotation_x, -90, 90)

        # Оновлення ротації гравця
        self.rotation_y = self.direction

def hide_block(block: Entity):
    block.visible = False

def show_block(block: Entity):
    block.visible = True

def render_blocks(blocks: list):
    for block in blocks:
        dist = distance(player, block)
        if VIEW_RADIUS < dist:
            hide_block(block)
        else:
            show_block(block)

def collision_blocks(blocks: list):
    for block in blocks:
        if block.visible == True:
            block.collider = 'box'
        else:
            continue
        
def is_inside(x, y, z):
    return (0 < x < WORLD_WIDTH-1 and
            0 < y < WORLD_DEPTH-1 and
            0 < z < WORLD_LENGTH-1)

def mouse_events():
    if mouse.left:
        hit_ = raycast(camera.world_position, camera.forward, distance=5)
        if hit_.hit and hit_.entity in blocks:
            blocks.remove(hit_.entity)
            destroy(hit_.entity)

    if mouse.right:
        hit_ = raycast(camera.world_position, camera.forward, distance=5)
        if hit_.hit:
            t = "grass"  # текстура нового блоку
            new_block = Entity(
                model='cube',
                texture=t,
                position=hit_.point + hit_.normal,
                collider='box'
            )
            blocks.append(new_block)


def update():
    render_blocks(blocks)
    mouse_events()

# Генерація світу
for x in range(WORLD_WIDTH):
    for y in range(WORLD_DEPTH):
        for z in range(WORLD_LENGTH):
            if is_inside(x, y, z):  
                continue
            if y == 0:
                t = "grass"
            else:
                t = "stone"
            blocks.append(Entity(
                model='cube',
                texture=t,
                position=(x, -y, z),
                collider='box'
            ))

# Створення гравця
player = Player(position=(WORLD_WIDTH/2, 1, WORLD_LENGTH/2))

app.run()