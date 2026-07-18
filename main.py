from tkinter import Tk, Canvas
from objects import Box, Dot
from time import perf_counter
from math import sin, cos, tan, radians, pi

class Game:
    def __init__(self):
        self.objects = [Box(Dot(100, 0, -100), Dot(200, 200, -300), "orange"),
                        Box(Dot(200, 0, 400), Dot(350, 80, 580), "magenta"),
                        Box(Dot(800, 200, 400), Dot(1000, 280, 900), "green")]

        self.player = Player(0, 500, 0)

        self.FOV = 120
        self.ez = w / 2 / tan(radians(self.FOV / 2))
        self.c_plane = 15
        self.cursor = 6
        self.center_x = w // 2
        self.center_y = h // 2
        
    def set_screen_size(self, width, height):
        global w, h

        w = width
        h = height
        self.ez = w / 2 / tan(radians(self.FOV / 2))
        self.center_x = w // 2
        self.center_y = h // 2
        self.player.set_screen_size(width, height)

    def update(self):

        self.player.motion()
        self.player.move()
        self.player.check_floor()
        self.player.check_boxes(self.objects)

        c.delete("all")
        self.show_polygons()
        #c.create_oval(w/2 - self.cursor, h/2 + self.cursor, w/2 + self.cursor, h/2 - self.cursor, fill = "black")
        c.create_line(self.center_x - self.cursor, self.center_y, self.center_x + self.cursor, self.center_y, fill = "black")
        c.create_line(self.center_x, self.center_y - self.cursor, self.center_x, self.center_y + self.cursor, fill = "black")

    def to_camera(self, dx, dy, dz):
        sy = self.player.sinya
        cy = self.player.cosya
        sx = self.player.sinxa
        cx = self.player.cosxa

        delx = dx * cy - dz * sy
        dely = - dx * sy * sx + dy * cx - dz * cy * sx
        delz = dx * sy * cx + dy * sx + dz * cy * cx

        return [delx, dely, delz]

    def project(self, x, y, z):
        bx = self.ez * x / z
        by = self.ez * y / z

        return [bx + self.center_x, -by + self.center_y, z]

    def clip_near_plane(self, points):
        clipped = []

        for i, current in enumerate(points):
            previous = points[i - 1]
            current_inside = current[2] >= self.c_plane
            previous_inside = previous[2] >= self.c_plane

            if current_inside != previous_inside:
                t = (self.c_plane - previous[2]) / (current[2] - previous[2])
                clipped.append([
                    previous[0] + (current[0] - previous[0]) * t,
                    previous[1] + (current[1] - previous[1]) * t,
                    self.c_plane,
                ])

            if current_inside:
                clipped.append(current)

        return clipped

    def show_polygons(self):
        polys = []
        for box in self.objects:
            polys += box.polygons
        polys = sorted(polys, key = lambda x: x.center_point().distance(self.player), reverse = True)
        
        for o in polys:
            camera_points = [
                self.to_camera(dot.x - self.player.x, dot.y - self.player.y, dot.z - self.player.z)
                for dot in o.dots
            ]
            camera_points = self.clip_near_plane(camera_points)
            if len(camera_points) < 3:
                continue

            screen_points = [self.project(*point) for point in camera_points]

            if not all(point[0] > w for point in screen_points) and not all(point[0] < 0 for point in screen_points) and \
               not all(point[1] > h for point in screen_points) and not all(point[1] < 0 for point in screen_points):

                c.create_polygon([[point[0], point[1]] for point in screen_points],
                                fill = o.color, outline = "black", width = o.w)


class Player:
    def __init__(self, x, y, z):

        self.x = x
        self.y = y
        self.z = z

        self.height = 120
        self.radius = 30

        self.xspeed = 0
        self.yspeed = 0
        self.zspeed = 0

        self.speed = 7

        self.yangle = 0
        self.xangle = 0

        self.sinya = 0
        self.cosya = 0

        self.sinxa = 0
        self.cosxa = 0

        self.dir = [0, 0]

        self.jumping = True
        self.crouching = False

        self.jump_height = 1.5
        self.center_x = w // 2
        self.center_y = h // 2
        self.mouse_ready = False

        self.bind_keys()

    def set_screen_size(self, width, height):
        self.center_x = width // 2
        self.center_y = height // 2
        self.mouse_ready = False

    def bind_keys(self):

        root.bind("<KeyPress-w>", self.move_fd)
        root.bind("<KeyPress-s>", self.move_bk)
        root.bind("<KeyPress-a>", self.move_lt)
        root.bind("<KeyPress-d>", self.move_rt)
        root.bind("<KeyPress-W>", self.move_fd)
        root.bind("<KeyPress-S>", self.move_bk)
        root.bind("<KeyPress-A>", self.move_lt)
        root.bind("<KeyPress-D>", self.move_rt)
        root.bind("<KeyPress-space>", self.jump)
        root.bind("<KeyPress-Shift_L>", self.crouch)

        root.bind("<KeyRelease-w>", self.stop_fd_move)
        root.bind("<KeyRelease-s>", self.stop_bk_move)
        root.bind("<KeyRelease-a>", self.stop_lt_move)
        root.bind("<KeyRelease-d>", self.stop_rt_move)
        root.bind("<KeyRelease-W>", self.stop_fd_move)
        root.bind("<KeyRelease-S>", self.stop_bk_move)
        root.bind("<KeyRelease-A>", self.stop_lt_move)
        root.bind("<KeyRelease-D>", self.stop_rt_move)
        root.bind("<KeyRelease-Shift_L>", self.stop_crouch)

    def move_fd(self, event):
        if self.dir[1] != 1:
            self.dir[1] = 1

    def move_bk(self, event):
        if self.dir[1] != -1:
            self.dir[1] = -1

    def move_lt(self, event):
        if self.dir[0] != -1:
            self.dir[0] = -1

    def move_rt(self, event):
        if self.dir[0] != 1:
            self.dir[0] = 1

    def jump(self, event):
        if not self.jumping:
            self.yspeed = self.jump_height
            self.jumping = True

    def crouch(self, event):
        if not self.crouching:
            self.height /= 2
            self.y -= self.height
            self.speed *= 0.75
            self.crouching = True

    def stop_fd_move(self, event):
        if self.dir[1] == 1:
            self.dir[1] = 0

    def stop_bk_move(self, event):
        if self.dir[1] == -1:
            self.dir[1] = 0

    def stop_rt_move(self, event):
        if self.dir[0] == 1:
            self.dir[0] = 0

    def stop_lt_move(self, event):
        if self.dir[0] == -1:
            self.dir[0] = 0 

    def stop_crouch(self, event):
        self.height *= 2
        self.y += self.height / 2
        self.speed /= 0.75
        self.crouching = False

    def move(self):

        self.gravity()

        self.sinya = sin(self.yangle)
        self.cosya = cos(self.yangle)
        self.sinxa = sin(self.xangle)
        self.cosxa = cos(self.xangle)
        if self.dir != [0, 0]:

            self.xspeed = self.sinya * self.dir[1] + self.cosya * self.dir[0]
            self.zspeed = self.cosya * self.dir[1] - self.sinya * self.dir[0]

            if abs(self.dir[0]) + abs(self.dir[1]) == 2:
            
                self.xspeed *= 0.7071
                self.zspeed *= 0.7071
  
            self.x += self.xspeed * self.speed
            self.z += self.zspeed * self.speed


        self.y += self.yspeed * self.speed

    def gravity(self):
        self.yspeed -= 0.035

    def motion(self):
        x = root.winfo_pointerx() - root.winfo_rootx()
        y = root.winfo_pointery() - root.winfo_rooty()
        
        dx = x - self.center_x
        dy = self.center_y - y

        mouse_sensitivity = 500

        if self.mouse_ready:
            self.yangle += dx / mouse_sensitivity
            self.xangle += dy / mouse_sensitivity
            self.xangle = max(-pi / 2, min(pi / 2, self.xangle))
        else:
            self.mouse_ready = True

        if dx or dy:
            root.event_generate('<Motion>', warp=True, x=self.center_x, y=self.center_y)

    def check_floor(self):
        self.jumping = True
        if self.y - self.height < 0:
            self.y = self.height
            self.yspeed = 0
            self.jumping = False

    def check_boxes(self, boxes):
        for box in boxes:
            if type(box) == Box:

                wid = abs(box.width / 2)
                hei = abs(box.height / 2)
                dep = abs(box.depth / 2)

                if self.x + self.radius > box.x - wid and self.x - self.radius < box.x + wid and \
                   self.z + self.radius > box.z - dep and self.z - self.radius < box.z + dep and \
                   self.y - self.height < box.y + hei  and self.y > box.y - hei:

                   self.handle_collision(box, wid, hei, dep)   
                
                
    def handle_collision(self, box, wid, hei, dep):

        if self.y - self.height + abs(self.yspeed) * self.speed < box.y + hei  and self.y - abs(self.yspeed) * self.speed > box.y - hei:

                if self.z + self.radius - abs(self.zspeed) * self.speed > box.z - dep and self.z - self.radius + abs(self.zspeed) * self.speed < box.z + dep:
                    if self.x + self.radius > box.x - wid and self.x < box.x:
                        self.x = box.x - wid - self.radius
                        self.xspeed = 0
                    elif self.x - self.radius < box.x + wid and self.x > box.x:
                        self.x = box.x + wid + self.radius
                        self.xspeed = 0

                elif self.x + self.radius - abs(self.xspeed) * self.speed > box.x - wid and self.x - self.radius + abs(self.xspeed) * self.speed < box.x + wid:
                    if self.z + self.radius > box.z - dep and self.z < box.z:
                        self.z = box.z - dep - self.radius
                        self.zspeed = 0
                    elif self.z - self.radius < box.z + dep and self.z > box.z:
                        self.z = box.z + dep + self.radius
                        self.zspeed = 0      

        elif self.x + self.radius > box.x - wid and self.x - self.radius < box.x + wid and \
             self.z + self.radius > box.z - dep and self.z - self.radius < box.z + dep:
                if self.y - self.height < box.y + hei and self.y > box.y:
                    self.y = box.y + hei + self.height
                    self.yspeed = 0
                    self.jumping = False
                elif self.y > box.y - hei and self.y < box.y:
                    self.y = box.y - hei
                    self.yspeed *= -1

def end_game(event=None):
     root.destroy()

def toggle_fullscreen(event=None):
    root.attributes("-fullscreen", not root.attributes("-fullscreen"))

def handle_resize(event):
    if event.widget != root:
        return

    game.set_screen_size(event.width, event.height)
    c.config(width=event.width, height=event.height)
    
if __name__ == '__main__':

    root = Tk()
    w = 1024
    h = int(w * 1080 / 1920) - 1
    root.geometry(str(w) + "x" + str(h))
    #root.attributes('-fullscreen', True)
    root.resizable(0, 0)
    root.title("3D")
    root.config(cursor = "none")
    root.bind("<Escape>", end_game)
    root.bind("<KeyPress-f>", toggle_fullscreen)
    root.bind("<KeyPress-F>", toggle_fullscreen)

    c = Canvas(root, width = w, height = h, bg = "white")
    c.pack(fill="both", expand=True)

    game = Game()

    waiting_time = 8
    stats = {
        "frame_count": 0,
        "slow_frames": 0,
        "start_time": perf_counter(),
    }

    def run_frame():
        start = perf_counter()

        game.update()

        elapsed_ms = (perf_counter() - start) * 1000
        if elapsed_ms > waiting_time:
            stats["slow_frames"] += 1

        stats["frame_count"] += 1
        root.after(max(0, waiting_time - int(elapsed_ms)), run_frame)

    def print_stats():
        frame_count = stats["frame_count"]
        if frame_count:
            print("FPS: " + str(round(frame_count / (perf_counter() - stats["start_time"]), 2)))
            print(str(round(100 * stats["slow_frames"] / frame_count, 2)) + " %")

    root.protocol("WM_DELETE_WINDOW", end_game)
    root.bind("<Configure>", handle_resize)
    root.bind("<Destroy>", lambda event: print_stats() if event.widget == root else None)
    root.after(0, run_frame)
    root.mainloop()
        


"""
TO DO

FIX RENDER ZO ZADU
FIX OTOCENIE
PRIDAŤ ZBRAŇ A STRELY
VYTVORIT ZEM

"""
