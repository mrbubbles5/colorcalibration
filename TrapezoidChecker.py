from enum import Enum

import math
import numpy as np

import cv2 as cv

Vector = list[float]

def skal_mult(l: float, v: Vector):
    return [l * element for element in v]

def chop(v:Vector):
    return [int(math.floor(element)) for element in v]

def add(u:Vector, v:Vector):
    if len(u)==len(v):
        return [u[i] + v[i] for i in range(0,len(u))]

Point = list[Vector]

def get_x(v: Vector):
    return v[0][0]

def get_y(v: Vector):
    return v[0][1]


PointsList = list[Point]

def order_points(points: PointsList):
    c = 0

    while not c==4:
        if points[0][0][0] <= points[1][0][0] and points[0][0][1] <= points[-1][0][1]:
            c = 4
        else:
            points = shift_r(points)
            c += 1

    return points

def shift_r(points: PointsList):
    return [points[i-1] for i in range(len(points))]


class Empty:
    pass

class Measure:
    deltal = Point
    deltar = Point

    def __init__(self, deltal, deltar):
        self.deltal = deltal
        self.deltar = deltar

class Trapezoid:
    is_registered = bool
    is_start = bool
    
    area = float
    color = (int,int,int)
    center = Point
    measure = Measure
    points = PointsList

    def __init__(self, points, is_start, color):
        self.points = np.array(order_points(points))
        self.is_start = is_start
        self.is_registered = False
        self.color = color
        self.area=abs(0.5 * (
            (self.points[0][0][0]*self.points[1][0][1]-self.points[0][0][1]*self.points[1][0][0])
            +(self.points[1][0][0]*self.points[2][0][1]-self.points[1][0][1]*self.points[2][0][0])
            +(self.points[2][0][0]*self.points[3][0][1]-self.points[2][0][1]*self.points[3][0][0])
            +(self.points[3][0][0]*self.points[0][0][1]-self.points[3][0][1]*self.points[0][0][0])))
        self.center = [[
            math.floor(0.25 * (self.points[0][0][0]+self.points[1][0][0]+self.points[2][0][0]+self.points[3][0][0])),  
            math.floor(0.25 * (self.points[0][0][1]+self.points[1][0][1]+self.points[2][0][1]+self.points[3][0][1]))  
        ]]  
        
        deltal = [[abs(get_x(self.points[-1]) - get_x(self.points[0])),
            abs(get_y(self.points[-1]) - get_y(self.points[0]))]]
        deltar = [[abs(get_x(self.points[1]) - get_x(self.points[0])),
            abs(get_y(self.points[1]) - get_y(self.points[0]))]]
        
        self.measure = Measure(deltal, deltar)

class Maybe:
    pointing_neighbours = int
    
    def __init__(self):
        self.pointing_neighbours = 0

class Environment:
    found_trapezoids = int
    def __init__(self):
        self.cell_construct = [[Empty() for j in range(0,11)] for i in range(0,7)]
        self.found_trapezoids = 0

    def add_element(self,i,j,ele):
        if not 0<=i<len(self.cell_construct) or not 0<=j<len(self.cell_construct[0]):
        #    cv.drawContours(original_image, [member.points], -1, member.color, 2)
            print(f"WARNING: tried access to cells with indices i: {i} and j: {j}")
            return
        if ele is None:
            if isinstance(self.cell_construct[i][j], Maybe):
                self.cell_construct[i][j].pointing_neighbours += 1
                return
            elif isinstance(self.cell_construct[i][j], Empty):
                self.cell_construct[i][j] = Maybe()
                self.cell_construct[i][j].pointing_neighbours += 1
                return
        elif isinstance(ele,Trapezoid):
            if not isinstance(self.cell_construct[i][j], Trapezoid):
                 ele.is_registered = True
                 self.cell_construct[i][j] = ele
                 self.found_trapezoids += 1
    
    def to_string(self):
        output = ""
        for j in range(0,len(self.cell_construct[0])):
            for i in range(0,len(self.cell_construct)):
                member = self.cell_construct[i][j]
                
                if isinstance(member, Empty):
                    output += "E, "
                elif isinstance(member, Maybe):
                    output += "M, "
                elif isinstance(member, Trapezoid):
                    if member.is_start:
                        output += "*, "
                    else:
                        output += "T, "
            
            output += "\n"
        
        return output
    
    def to_string_curr(self,x,y):
        output = ""
        for j in range(0,len(self.cell_construct[0])):
            for i in range(0,len(self.cell_construct)):
                member = self.cell_construct[i][j]
                
                if x==i and y==j:
                    output += "*, "
                elif isinstance(member, Empty):
                    output += "E, "
                elif isinstance(member, Maybe):
                    output += "M, "
                elif isinstance(member, Trapezoid):
                    output += "T, "
            
            output += "\n"
        
        return output
        


def includes_point(trapezoid, point):
# An Algorithm for Judging Points Inside or Outside A Polygon
# Ye, Guangrui, Shiqi

    f = 0      
    points_len = len(trapezoid.points)
    
    for i,curr_point in enumerate(trapezoid.points):
            if i == points_len-1:
                border1 = 0
            else:
                border1 = i+1
                
            if i == 0:
                border2 = -1
            else:
                border2 = i-1
                
            if (curr_point[0][0] < point[0][0] 
                and trapezoid.points[border1][0][0]>=point[0][0]):
                val = ((point[0][1]-curr_point[0][1])*(trapezoid.points[border1][0][0]-curr_point[0][0])
                        -(trapezoid.points[border1][0][1]-curr_point[0][1])*(point[0][0]-curr_point[0][0]))
                
                if val>0:
                    f+=1
            
            elif (curr_point[0][0] < point[0][0]
                and trapezoid.points[border2][0][0]>=point[0][0]):                
                val = ((point[0][1]-curr_point[0][1])*(trapezoid.points[border2][0][0]-curr_point[0][0])
                       -(trapezoid.points[border2][0][1]-curr_point[0][1])*(point[0][0]-curr_point[0][0]))
                    
                if val>0:
                    f+=1
        
    if f%2==1:
        return True
    
    return False


def find_neighbours(original_image, env: Environment, x:int, y:int, tra: Trapezoid, neighbours: list[Trapezoid]):
    if not 0<=x<len(env.cell_construct) or not 0<=y<len(env.cell_construct[0]):
        print(f"WARNING: tried access to cells with indices x: {x} and y: {y}")
        return 
    
    if tra == None or not tra.is_registered:
        env.add_element(x, y, tra)
        
        
        
        
        
        #print(env.to_string_curr(x,y))
        
        if tra == None:
            return
        
        #cv.drawContours(original_image, [tra.points], -1, (0,255,0), 2)
        
       # name = f"{x}-{y}.jpeg"        
        #cv.imwrite(name, original_image)

        if isinstance(tra, Trapezoid):
            for i in range(-1,2,1):
                for j in range (-1,2,1):
                    if isinstance(env.cell_construct[x+i][y+j],Trapezoid):
                        continue

                    projection = [chop(add(tra.center[0],
                        add(
                            skal_mult(1.2 * i, tra.measure.deltal[0]), 
                            skal_mult(1.2 * j, tra.measure.deltar[0])
                        )))]
                    
                    for neighbour in neighbours:
                        if not neighbour.is_registered:
                            if not (i==0 and j==0):    
                                if includes_point(neighbour, projection):
                                    neighbour.color = tra.color
                                    find_neighbours(original_image, env, x+i, y+j, neighbour, neighbours)
                                    break
                    else:
                        find_neighbours(original_image, env, x+i, y+j, None, neighbours)


def interpolate_trapezoid(env: Environment, x:int, y:int):
    center = [0,0]
    deltal = [0,0]
    deltar = [0,0]
    l = 1/env.cell_construct[x][y].pointing_neighbours

    for i in range(-1,2,1):
        for j in range(-1,2,1):
            if 0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[i]):
                if not (i==0 and j==0):
                    if isinstance(env.cell_construct[x+i][y+j],Trapezoid):
                        print(str(env.cell_construct[x+i][y+i].center[0]))
                        center = add(center, env.cell_construct[x+i][y+j].center[0])
                        deltal = add(deltal, env.cell_construct[x+i][y+j].measure.deltal[0])
                        deltar = add(deltar, env.cell_construct[x+i][y+j].measure.deltar[0])     
    
    center = chop(skal_mult(l, center))
    deltal = chop(skal_mult(l, deltal))
    deltar = chop(skal_mult(l, deltar))
    points = [
        [chop(add(center, add(skal_mult(-1, deltal), skal_mult(-1, deltar))))],
        [chop(add(center, add(skal_mult(-1, deltal), skal_mult(1, deltar))))],
        [chop(add(center, add(skal_mult(1, deltal), skal_mult(1, deltar))))],
        [chop(add(center, add(skal_mult(1, deltal), skal_mult(-1, deltar))))]]
    tra = Trapezoid(np.array(points), False, (255,0,0))
    tra.is_registered = True
    env.cell_construct[x][y] = tra
    
    return tra
    
        
    
    
    
    
    
    
