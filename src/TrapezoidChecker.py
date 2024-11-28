import cv2 as cv
import math as math
import numpy as np


Vector = list[float]
Point = list[Vector]
PointsList = list[Point]


class Empty:
    pass


class Measure:
    deltaToA = Point
    deltaToB = Point
    deltaToC = Point
    deltaToD = Point
    colorNormThreshold = float

    def __init__(self, deltaToA, deltaToB, deltaToC, deltaToD):
        self.deltaToA = deltaToA
        self.deltaToB = deltaToB 
        self.deltaToC = deltaToC
        self.deltaToD = deltaToD
        
        self.colorNormThreshold = 0.
        
    def setColorNormThreshold(self, colors, amount):
        c1 = np.sum(colors[:,:1]*amount.reshape((amount.shape[0],1))) / np.sum(amount)
        c2 = np.sum(colors[:,1:2]*amount.reshape((amount.shape[0],1))) / np.sum(amount)
        c3 = np.sum(colors[:,2:3]*amount.reshape((amount.shape[0],1))) / np.sum(amount)
        mean = np.array([[c1,c2,c3]])        
        norm = np.linalg.norm(colors-mean, axis=0)
        
        self.colorNormThreshold = max(norm)

    def orderMeasure(self, externalMeasure):
        oldMeasure = np.array([self.deltaToA, self.deltaToB, self.deltaToC, self.deltaToD])
        extMeasure = np.array([externalMeasure.deltaToA, externalMeasure.deltaToB, externalMeasure.deltaToC, externalMeasure.deltaToD])
        i = 0
        
        for delta in extMeasure:
            diff = (oldMeasure - delta)
            sqrtDiff = np.sqrt(diff[:, :, 0]**2 + diff[:, :, 1]**2)
            argMin = np.argmin(sqrtDiff)
            
            if i==0:    self.deltaToA = oldMeasure[argMin]
            elif i==1:  self.deltaToB = oldMeasure[argMin]
            elif i==2:  self.deltaToC = oldMeasure[argMin]
            elif i==3:  self.deltaToD = oldMeasure[argMin]
            
            oldMeasure = np.delete(oldMeasure, argMin, 0)
            i += 1
            
def collectColors(img, pixels):
    colors = []
    
    for p in pixels:
        colors.append(img[p[1]][p[0]])
    
    return np.unique(np.array(colors), axis=0, return_counts=True)
        

class TrapezoidComponent:
    isRegistered = bool
    isStart = bool

    area = int
    center = Point
    contour = PointsList
    corners = PointsList
    pixels = PointsList

    def __init__(self, component, contour, corners):
        self.isRegistered = False
        self.isStart = False
        self.area = len(component.pixels)
        self.pixels = component.pixels
        self.contour = contour
        self.corners = np.array(corners)
        self.center = (np.sum(self.pixels, axis=0, keepdims=True) * 1/self.area).astype(int)

        cToA = self.corners[0] - self.center 
        cToB = self.corners[1] - self.center
        cToC = self.corners[2] - self.center
        cToD = self.corners[3] - self.center
        
        self.measure = Measure(cToA, cToB, cToC, cToD)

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
        self.minRegionSize = 0
        self.maxRegionSize = 0

    def add_element(self,i,j,ele):
        if not 0<=i<len(self.cell_construct) or not 0<=j<len(self.cell_construct[0]):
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
        elif isinstance(ele,TrapezoidComponent):
            if not isinstance(self.cell_construct[i][j], TrapezoidComponent):
                 ele.isRegistered = True
                 ele.measure.orderMeasure(self.measure)
                 self.cell_construct[i][j] = ele
                 self.found_trapezoids += 1
                
    
    def setColorThreshold(self, img):
        trapezoids = [
            cell 
            for row in self.cell_construct
            for cell in row
            if isinstance(cell, TrapezoidComponent)
        ]
        colorThresholds = np.array([tra.measure.colorNormThreshold for tra in trapezoids])
        self.measure.colorNormThreshold = np.max(colorThresholds)
        
        
    def setRegionSizeThresholds(self):
        trapezoids = [
            cell 
            for row in self.cell_construct
            for cell in row
            if isinstance(cell, TrapezoidComponent)
        ]
        amountPixels = np.array([len(tra.pixels) for tra in trapezoids])
        
        self.minRegionSize = np.min(amountPixels)
        self.maxRegionSize = np.max(amountPixels) 
        
        
    def getStartingPoint(self, i, j):
        circle = [
            (0,-1),
            (1,0),
            (0,1),
            (-1,0)
        ]
        
        for c in circle:
            if 0<=i+c[0]<len(self.cell_construct) and 0<=j+c[1]<len(self.cell_construct[0]):
                member = self.cell_construct[i+c[0]][j+c[1]]
                
                if isinstance(member, TrapezoidComponent):
                    if c==(0,-1):
                        projection = member.center + self.measure.deltaToC + self.measure.deltaToD
                    elif c==(1,0):
                        projection = member.center + self.measure.deltaToD + self.measure.deltaToA
                    if c==(0,1):
                        projection = member.center + self.measure.deltaToA + self.measure.deltaToB
                    else:
                        projection = member.center + self.measure.deltaToB + self.measure.deltaToC
                        
                    return projection[0]
    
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
    return np.any(np.all(trapezoid.pixels == point, axis=1))


def findNeighboursTC(img, env:Environment, x:int, y:int, tra:TrapezoidComponent, neighbours:list[TrapezoidComponent]):
    if not 0<=x<len(env.cell_construct) or not 0<=y<len(env.cell_construct[0]):
        print(f"    > WARNING: tried to access cells with indices x: {x} and y: {y}")
        return 
    
    if tra == None or not tra.isRegistered:
        env.add_element(x, y, tra)
        
        if tra == None:
            return
   
        if isinstance(tra, TrapezoidComponent):            
            projections = [
                # [ 0,-1, tra.center + env.measure.deltaToA + env.measure.deltaToB],
                # [ 1, 0, tra.center + env.measure.deltaToB + env.measure.deltaToC],
                # [ 0, 1, tra.center + env.measure.deltaToC + env.measure.deltaToD],
                # [-1, 0, tra.center + env.measure.deltaToD + env.measure.deltaToA]
                [ 0,-1, tra.center + tra.measure.deltaToA + tra.measure.deltaToB],
                [ 1, 0, tra.center + tra.measure.deltaToB + tra.measure.deltaToC],
                [ 0, 1, tra.center + tra.measure.deltaToC + tra.measure.deltaToD],
                [-1, 0, tra.center + tra.measure.deltaToD + tra.measure.deltaToA]
            ]

            for p in projections:
                    [i,j,projection] = p   

                    if projection[0][0]==311 and projection[0][1]==992:
                        print("Test")

                    if not (0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[0])):
                        print("    > WARNING: tried to access out of bound cells")
                        return
                    if isinstance(env.cell_construct[x+i][y+j],TrapezoidComponent):
                        continue

                    # if 0<=projection[0][0]<img.shape[1] and 0<=projection[0][1]<img.shape[0]:
                    #     img[projection[0][1]][projection[0][0]] = env.color

                    for k,neighbour in enumerate(neighbours):
                        if not (neighbour.isRegistered or neighbour.isStart):
                            if includesPoint(neighbour, projection[0]):
                                if 0.9<tra.area/neighbour.area<1.1:    
                                    cv.drawContours(img,np.array([[projection,tra.center]]),-1,env.color,1)
                                    findNeighboursTC(img,env, x+i, y+j, neighbour, neighbours)
                                    break
                    else:
                        findNeighboursTC(img,env, x+i, y+j, None, neighbours)
                     

def isColinear(p1, p2, p3):
    a = (p2[1]-p1[1])/(p2[0]-p1[0]) if p2[0]!=p1[0] else True
    b = (p3[1]-p2[1])/(p3[0]-p2[0]) if p3[0]!=p2[0] else True
    
    return a == b
                                          

def collectFourPoints(env):
    trapezoidPositions = [] #np.array([[-1,-1]])
    foundTrapezoids = 0

    for i in range(len(env.cell_construct)):
        for j in range(len(env.cell_construct[i])):
            tra = env.cell_construct[i][j]
            if isinstance(tra, TrapezoidComponent):
                ## Simple colinear
                if foundTrapezoids >= 2 and all(isColinear(trapezoidPositions[k], trapezoidPositions[k + 1], [i, j]) 
                                                  for k in range(foundTrapezoids - 1)):
                    continue
                
                # if trapezoidPositions!=[] and i in np.array(trapezoidPositions)[:,:1]:
                #     break
                # if trapezoidPositions!=[] and j in np.array(trapezoidPositions)[:,1:]:
                #     continue

                trapezoidPositions.append([i,j])
                foundTrapezoids += 1
                
                if foundTrapezoids == 4:
                    return np.array(trapezoidPositions)
                
    return np.array(trapezoidPositions)


def collectPoints(env):
    trapezoidPositions = []

    for i in range(len(env.cell_construct)):
        for j in range(len(env.cell_construct[i])):
            tra = env.cell_construct[i][j]
            if isinstance(tra, TrapezoidComponent):
                trapezoidPositions.append([i,j])

    return np.array(trapezoidPositions)

 
def findHomography(env):
    srcCoords = collectFourPoints(env)
    dstCoords_center = np.array([env.cell_construct[p[0]][p[1]].center[0]  for p in srcCoords])
    # dstCoords_deltaToA = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToA for p in srcCoords])
    # dstCoords_deltaToB = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToB for p in srcCoords])
    # dstCoords_deltaToC = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToC for p in srcCoords])
    # dstCoords_deltaToD = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToD for p in srcCoords])
    if len(srcCoords)>=4:
        homography_center, val = cv.findHomography(srcCoords, dstCoords_center)
        # homography_deltaToA, val = cv.findHomography(srcCoords, dstCoords_deltaToA)
        # homography_deltaToB, val = cv.findHomography(srcCoords, dstCoords_deltaToB)
        # homography_deltaToC, val = cv.findHomography(srcCoords, dstCoords_deltaToC)
        # homography_deltaToD, val = cv.findHomography(srcCoords, dstCoords_deltaToD)

        # return homography_center, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD
        return homography_center
    else: return np.array([[-1]])
    # return homography_center, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD


def findHomography_normalized(env,shape):
    srcCoords = collectFourPoints(env)
    dstCoords_center = np.array([env.cell_construct[p[0]][p[1]].center[0]  for p in srcCoords])
    # dstCoords_deltaToA = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToA[0] for p in srcCoords])
    # dstCoords_deltaToB = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToB[0] for p in srcCoords])
    # dstCoords_deltaToC = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToC[0] for p in srcCoords])
    # dstCoords_deltaToD = np.array([env.cell_construct[p[0]][p[1]].center[0] + env.cell_construct[p[0]][p[1]].measure.deltaToD[0] for p in srcCoords])
    if len(srcCoords)==4:
        homography_center, val = cv.findHomography(srcCoords/[shape[1],shape[0]], dstCoords_center/[shape[1],shape[0]], method = 0)
    # homography_deltaToA, val = cv.findHomography(srcCoords, dstCoords_deltaToA)
    # homography_deltaToB, val = cv.findHomography(srcCoords, dstCoords_deltaToB)
    # homography_deltaToC, val = cv.findHomography(srcCoords, dstCoords_deltaToC)
    # homography_deltaToD, val = cv.findHomography(srcCoords, dstCoords_deltaToD)

        return homography_center
    else: return np.array([[-1]])
    # return homography_center, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD


# def interpolate_trapezoid(env: Environment, x:int, y:int):
#     # TODO: Does not work properly
#     center = [0,0]
#     l = 1/env.cell_construct[x][y].pointing_neighbours

#     for i in range(-1,2,1):
#         for j in range(-1,2,1):
#             if 0<=x+i<len(env.cell_construct) and 0<=y+j<len(env.cell_construct[i]):
#                 if not (i==0 and j==0):
#                     if isinstance(env.cell_construct[x+i][y+j],TrapezoidComponent):
#                         center = add(center, env.cell_construct[x+i][y+j].center[0])     
    
#     center = chop(scalMult(l, center))
#     deltal = env.measure.deltal[0]
#     deltar = env.measure.deltar[0]
#     points = [
#         [chop(add(center, add(scalMult(-1/2, deltal), scalMult(-1/2, deltar))))],
#         [chop(add(center, add(scalMult(-1/2, deltal), scalMult(1/2, deltar))))],
#         [chop(add(center, add(scalMult(1/2, deltal), scalMult(1/2, deltar))))],
#        [chop(add(center, add(scalMult(1/2, deltal), scalMult(-1/2, deltar))))]]
#     # tra = Trapezoid(np.array(points), False, env.color)
#     # tra.isRegistered = True
#     # env.cell_construct[x][y] = tra
    
#     return tra
    
        
    
    
    
    
    
    
