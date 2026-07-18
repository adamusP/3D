
class Dot:
    def __init__(self, x, y, z):
        
        self.x = x
        self.y = y
        self.z = z

        self.bx = 0
        self.by = 0

        self.dz = 0    

    def distance(self, p):
        return (self.x - p.x) ** 2 + (self.y - p.y) ** 2 + (self.z - p.z) ** 2


class Polygon:
    def __init__(self, dots, color):
        self.dots = dots
        self.color = color
        self.w = 2

    def center_point(self):

        return Dot(sum(a.x for a in self.dots) / len(self.dots),
                   sum(a.y for a in self.dots) / len(self.dots),
                   sum(a.z for a in self.dots) / len(self.dots))

    def closest_point(self, p):
        return sorted(self.dots, key = lambda x: x.distance(p))[0]

    def farest_point(self, p):
        return sorted(self.dots, key = lambda x: x.distance(p))[-1]

    def middle_point(self, p):
        d1 = self.closest_point(p)
        d2 = self.farest_point(p)
        return Dot((d1.x + d2.x) / 2, (d1.y + d2.y) / 2, (d1.z + d2.z) / 2)


class Box:
    def __init__(self, d1, d2, color):
        self.d1 = d1
        self.d2 = d2
        self.width = d1.x - d2.x
        self.height = d1.y - d2.y
        self.depth = d1.z - d2.z

        self.x = (d1.x + d2.x) / 2
        self.y = (d1.y + d2.y) / 2
        self.z = (d1.z + d2.z) / 2

        self.dots = [d1,
                     Dot(d2.x, d1.y, d1.z),
                     Dot(d2.x, d1.y, d2.z),
                     Dot(d1.x, d1.y, d2.z),
                     Dot(d2.x, d2.y, d1.z),
                     Dot(d1.x, d2.y, d1.z),
                     Dot(d1.x, d2.y, d2.z),
                     d2]

        self.polygons = [Polygon(self.dots[:4], color),
                         Polygon(self.dots[4:], color),
                         Polygon(self.dots[:2] + self.dots[4:6], color),
                         Polygon(self.dots[2:4] + self.dots[6:], color),
                         Polygon(self.dots[1:3] + [self.dots[7], self.dots[4]], color),
                         Polygon([self.dots[3], self.dots[0]] + self.dots[5:7], color)]
                            
        