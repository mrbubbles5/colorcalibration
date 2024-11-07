from enum import Enum

import math
import numpy as np

import cv2 as cv

Vector = list[float]

def scalMult(l: float, v: Vector):
    return [l * element for element in v]

def chop(v:Vector):
    return [int(math.floor(element)) for element in v]

def add(u:Vector, v:Vector):
    if len(u)==len(v):
        return [u[i] + v[i] for i in range(0,len(u))]

Point = list[Vector]

def pointZero():
    return [[0.0,0.0]]

def getx(v: Vector):
    return v[0][0]

def gety(v: Vector):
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
    isRegistered = bool
    isStart = bool
    
    area = float
    color = (int,int,int)
    center = Point
    measure = Measure
    points = PointsList

    def __init__(self, points, isStart, color):
        self.points = np.array(order_points(points))
        self.isStart = isStart
        self.isRegistered = False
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
        
        deltal = [[abs(getx(self.points[-1]) - getx(self.points[0])),
            abs(gety(self.points[-1]) - gety(self.points[0]))]]
        deltar = [[abs(getx(self.points[1]) - getx(self.points[0])),
            abs(gety(self.points[1]) - gety(self.points[0]))]]
        
        self.measure = Measure(deltal, deltar)

class TrapezoidComponent:
    isRegistered = bool
    isStart = bool

    area = int
    center = Point
    contour = PointsList
    corners = PointsList
    pixels = PointsList

    def __init__(self, pixels, contour, corners):
        self.isRegistered = False
        self.isStart = False
        
        self.area = len(pixels)
        self.pixels = pixels
        self.contour = contour
        self.corners = corners

        self.center = pointZero()
        self.center = [chop(self.center[0])] 
        for point in pixels:
            self.center = [chop(add(point, self.center[0]))]
        self.center = [chop(scalMult(1/len(pixels),self.center[0]))]
        
        deltal = [[abs(getx(self.corners[-1]) - getx(self.corners[0])),
            abs(gety(self.corners[-1]) - gety(self.corners[0]))]]
        deltar = [[abs(getx(self.corners[1]) - getx(self.corners[0])),
            abs(gety(self.corners[1]) - gety(self.corners[0]))]] 
        self.measure = Measure(deltal, deltar)

class Maybe:
    pointing_neighbours = int
    
    def __init__(self):
        self.pointing_neighbours = 0

class Environment:
    found_trapezoids = int
    color = (int,int,int)
    measure = Measure
    
    def __init__(self):
        self.cell_construct = [[Empty() for j in range(0,11)] for i in range(0,11)]
        self.found_trapezoids = 0
        self.color = (0,0,0)
        self.measure = None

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
                 ele.isRegistered = True
                 self.cell_construct[i][j] = ele
                 self.found_trapezoids += 1
        elif isinstance(ele,TrapezoidComponent):
            if not isinstance(self.cell_construct[i][j], TrapezoidComponent):
                 ele.isRegistered = True
                 self.cell_construct[i][j] = ele
                 self.found_trapezoids += 1
    
    def to_string(self):
        output = ""
        color = (0,0,0)
        for j in range(0,len(self.cell_construct[0])):
            for i in range(0,len(self.cell_construct)):
                member = self.cell_construct[i][j]
                
                if isinstance(member, Empty):
                    output += "E, "
                elif isinstance(member, Maybe):
                    output += "M, "
                elif isinstance(member, Trapezoid):
                    color = member.color
                    if member.isStart:
                        output += "*, "
                    else:
                        output += "T, "
                elif isinstance(member,TrapezoidComponent):
                    color = member.color
                    if member.isStart:
                        output += "*, "
                    else:
                        output += "T, "
            
            output += "\n"
        output += str(color) + "\n"
            
        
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
                elif isinstance(member, TrapezoidComponent):
                    output += "T, " 
            output += "\n"
        
        return output
        


def includes_point_RayCast(trapezoid, point):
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


def includesPoint(trapezoid, point):
    if point in trapezoid.pixels:
        return True 

    return False


def findNeighboursTC(img, env:Environment, x:int, y:int, tra:TrapezoidComponent, neighbours:list[TrapezoidComponent]):
    if not 0<=x<len(env.cell_construct) or not 0<=y<len(env.cell_construct[0]):
        print(f"WARNING: tried to access cells with indices x: {x} and y: {y}")
        return 
    
    if tra == None or not tra.isRegistered:
        env.add_element(x, y, tra)
        
        if tra == None:
            return
   
        if isinstance(tra, TrapezoidComponent):
            for i in range(-1,2,1):
                for j in range (-1,2,1):
                    if not (0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[0])):
                        print(f"WARNING: tried to access out of bound cells")
                        return
                    if isinstance(env.cell_construct[x+i][y+j],TrapezoidComponent):
                        continue

                    pList = [chop(add(tra.center[0],
                        add(
                            scalMult(1.2 * i, env.measure.deltal[0]), 
                            scalMult(1.2 * j, env.measure.deltar[0])
                        )))]
                    projection = (pList[0][0],pList[0][1])

                    if 0<=projection[0]<img.shape[1] and 0<=projection[1]<img.shape[0]:
                        img[projection[1]][projection[0]] = env.color
                    
                    for k,neighbour in enumerate(neighbours):
                        if not neighbour.isRegistered and not neighbour.isStart:
                            if not (i==0 and j==0):    
                                if includesPoint(neighbour, projection) and 0.8<tra.area/neighbour.area<1.2:
                                    cv.drawContours(img,np.array([[pList,tra.center]]),-1,env.color,1)
                                    findNeighboursTC(img,env, x+i, y+j, neighbour, neighbours)
                                    break
                    else:
                        findNeighboursTC(img,env, x+i, y+j, None, neighbours)


def find_neighbours(img, env: Environment, x:int, y:int, tra: Trapezoid, neighbours: list[Trapezoid]):
    if not 0<=x<len(env.cell_construct) or not 0<=y<len(env.cell_construct[0]):
        print(f"WARNING: tried to access cells with indices x: {x} and y: {y}")
        return 
    
    if tra == None or not tra.isRegistered:
        env.add_element(x, y, tra)
        
        if tra == None:
            return
   
        if isinstance(tra, Trapezoid):
        #if isinstance(tra, TrapezoidComponent):
            for i in range(-1,2,1):
                for j in range (-1,2,1):
                    if not (0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[0])):
                        print(f"WARNING: tried to access out of bound cells")
                        return
                    if isinstance(env.cell_construct[x+i][y+j],Trapezoid):
                    #if isinstance(env.cell_construct[x+i][y+j],TrapezoidComponent):
                        continue
                    
                    

                    pList = chop(add(tra.center[0],
                        add(
                            scalMult(1.2 * i, env.measure.deltal[0]), 
                            scalMult(1.2 * j, env.measure.deltar[0])
                        )))
                    projection = (pList[0],pList[1])
                    

                    if 0<=projection[0][0]<len(img[0]) and 0<=projection[0][1]<len(img):
                        img[projection[0][1]][projection[0][0]] = env.color
                    
                    for k,neighbour in enumerate(neighbours):
                        if not neighbour.isRegistered and not neighbour.isStart:
                            if not (i==0 and j==0):    
                                if includesPoint(neighbour, projection) and 0.9<tra.area/neighbour.area<1.1:
                                    neighbour.color = tra.color
                                    cv.drawContours(img,np.array([[projection,tra.center]]),-1,tra.color,1)
                                    find_neighbours(img,env, x+i, y+j, neighbour, neighbours)
                                    break
                    else:
                        find_neighbours(img,env, x+i, y+j, None, neighbours)
                        

def interpolate_trapezoid(env: Environment, x:int, y:int):
    # TODO: Does not work properly
    center = [0,0]
    l = 1/env.cell_construct[x][y].pointing_neighbours

    for i in range(-1,2,1):
        for j in range(-1,2,1):
            if 0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[i]):
                if not (i==0 and j==0):
                    if isinstance(env.cell_construct[x+i][y+j],Trapezoid):
                        center = add(center, env.cell_construct[x+i][y+j].center[0])     
    
    center = chop(scalMult(l, center))
    deltal = env.measure.deltal[0]
    deltar = env.measure.deltar[0]
    points = [
        [chop(add(center, add(scalMult(-1/2, deltal), scalMult(-1/2, deltar))))],
        [chop(add(center, add(scalMult(-1/2, deltal), scalMult(1/2, deltar))))],
        [chop(add(center, add(scalMult(1/2, deltal), scalMult(1/2, deltar))))],
       [chop(add(center, add(scalMult(1/2, deltal), scalMult(-1/2, deltar))))]]
    tra = Trapezoid(np.array(points), False, env.color)
    tra.isRegistered = True
    env.cell_construct[x][y] = tra
    
    return tra
    
        
    
    
    
    
    
    
