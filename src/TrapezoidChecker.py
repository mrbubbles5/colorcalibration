import cv2 as cv
import math as math
import numpy as np
import enum as Enum


Vector = list[float]
Point = list[Vector]
PointsList = list[Point]


class ColorInf:
    colors = {}
    mean = list[float]
    meanHVS = list[float]
    media = list[float]
    max = list[int]
    min = list[int]
    var = list[float]
    stdDeviation = list[float]
    
    def __init__(self, colors: np.ndarray, colorsHSV: np.ndarray):
        uColors, amount = np.unique(colors,axis=0, return_counts=True)

        for i in range(len(uColors)):
            self.colors[i] = (uColors[i], amount[i])
            
        weights = amount.reshape(-1,1)    
        
        self.mean = np.sum(colors, axis=0)/len(colors)
        self.var = np.sum((colors - self.mean)**2,axis=0)/len(colors)
        self.stdDeviation = self.var**(1/2)
        self.median = np.median(colors, axis=0)
        self.max = np.max(colors, axis=0)
        self.min = np.min(colors, axis=0)    
        self.meanHSV = np.sum(colorsHSV, axis=0)/len(colorsHSV)
        self.varHSV = np.sum((colorsHSV - self.meanHSV)**2,axis=0)/len(colorsHSV)
        self.stdDeviationHSV = self.varHSV**(1/2)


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
        
    def setColorNormThreshold(self, colors: np.ndarray):
        uColors, amount = np.unique(colors, axis=0, return_counts=True)
        mean = np.mean(uColors * amount.reshape(-1, 1), axis=0)
        norm = np.linalg.norm(uColors-mean, axis=0)
        
        self.colorNormThreshold = np.max(norm)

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
    
    return np.array(colors)


class TrapezoidComponent:
    isRegistered = bool
    isStart = bool

    area = int
    center = Point
    contour = PointsList
    corners = PointsList
    pixels = PointsList
    colorInfo = ColorInf

    def __init__(self, pixels, contour, corners):
        self.isRegistered = False
        self.isStart = False
        self.area = len(pixels)
        self.pixels = pixels
        self.contour = contour
        self.corners = np.array(corners)
        self.center = (np.sum(self.pixels, axis=0, keepdims=True) * 1/self.area).astype(int)

        cToA = self.corners[0] - self.center 
        cToB = self.corners[1] - self.center
        cToC = self.corners[2] - self.center
        cToD = self.corners[3] - self.center
        
        self.measure = Measure(cToA, cToB, cToC, cToD)
        self.colorInfo = None
    
    
    def setColorInfo(self, colorInfo: ColorInf):
        self.colorInfo = colorInfo
        

class ProjectedTrapezoidComponent(TrapezoidComponent):    
    registered = bool
    isVisited = bool
    isMean = bool
    
    def __init__(self, pixels, contour, corners):
        super().__init__(pixels, contour, corners)
        self.registered = False
        self.isVisited = False
        self.isMean = False

class Empty:
    pass                   

class Maybe:
    pointing_neighbours = int
    
    def __init__(self):
        self.pointing_neighbours = 0

class Rejected:
    pass

class Environment:
    foundTrapezoids = int
    foundProjectedTrapezoids = int
    color = (int,int,int)
    measure = Measure
    minRegionSize = int
    maxRegionSize = int
    meanStandardDeviation = float
    maxStandardDeviation = float
    minStandardDeviation = float
    homographies = tuple

    deltaLeft = int
    deltaRight = int
    deltaUp = int
    deltaDown = int

    def __init__(self):
        self.cellConstruct = [[Empty() for j in range(0,11)] for i in range(0,11)]
        self.foundTrapezoids = 0
        self.foundProjectedTrapezoids = 0
        self.color = (0,0,0)
        self.measure = None
        self.minRegionSize = 0
        self.maxRegionSize = 0
        self.meanStandardDeviation = 0.
        self.maxStandardDeviation = 0.
        self.minStandardDeviation = 0.
        self.meanStandardDeviationHSV = 0.
        self.homographies = (np.zeros((1,1)))
        
        self.startPoint = (5,5)
        self.deltaLeft = 0
        self.deltaRight = 0
        self.deltaUp = 0
        self.deltaDown = 0
        self.gap = None

        self.boundingBox = None

    
    def setBoundingBox(self):
        pixels = np.zeros((0,2))
        for row in self.cellConstruct:
            for ele in row:
                if isinstance(ele, TrapezoidComponent):
                    pixels = np.vstack((pixels, ele.pixels)) 

        rect = cv.minAreaRect(pixels.reshape((-1,1,2)).astype(np.int32))
        self.boundingBox = np.int0(cv.boxPoints(rect))


    def addElement(self,i,j,ele):
        if not 0<=i<len(self.cellConstruct) or not 0<=j<len(self.cellConstruct[0]):
            #print(f"WARNING: tried access to cells with indices i: {i} and j: {j}")
            return
        if ele is None:
            if isinstance(self.cellConstruct[i][j], Maybe):
                return
            elif isinstance(self.cellConstruct[i][j], Empty):
                self.cellConstruct[i][j] = Maybe()
                return
        elif isinstance(ele,TrapezoidComponent):
            if not isinstance(self.cellConstruct[i][j], TrapezoidComponent):
                 ele.isRegistered = True
                 ele.measure.orderMeasure(self.measure)
                 self.cellConstruct[i][j] = ele
                 self.foundTrapezoids += 1
        elif isinstance(ele, ProjectedTrapezoidComponent):
            if not isinstance(self.cellConstruct[i][j], ProjectedTrapezoidComponent):
                ele.isRegistered = True
                ele.measure.orderMeasure(self.measure)
                self.cellConstruct[i][j] = ele
                self.foundProjectedTrapezoids += 1
        elif isinstance(ele, Rejected):
            self.cellConstruct[i][j] = ele
                
    
    def setColorThreshold(self):
        trapezoids = [cell 
            for row in self.cellConstruct
                for cell in row
                    if isinstance(cell, TrapezoidComponent)
        ]
        colorThresholds = np.array([tra.measure.colorNormThreshold for tra in trapezoids])
        self.measure.colorNormThreshold = np.max(colorThresholds)
    

    def setGap(self):
        amountGapsR = 0
        amountGapsD = 0
        gapSumR = 0
        gapSumD = 0

        for i in range(len(self.cellConstruct)-1):
            for j in range(len(self.cellConstruct[i])-1):
                current = self.cellConstruct[i][j]
                neighbourR = self.cellConstruct[i][j+1]
                neighbourD = self.cellConstruct[i+1][j]
                
                if isinstance(current, TrapezoidComponent):
                    if isinstance(neighbourR, TrapezoidComponent):
                        gapSumR += current.center + current.measure.deltaToA - neighbourR.center + neighbourR.measure.deltaToD
                        amountGapsR += 1
                    if isinstance(neighbourD, TrapezoidComponent):
                        gapSumD += current.center + current.measure.deltaToB - neighbourD.center + neighbourD.measure.deltaToA
                        amountGapsD += 1

        amountGapsR = amountGapsR if amountGapsR != 0 else 1
        amountGapsD = amountGapsD if amountGapsD != 0 else 1
        
        self.gap = np.array([
            math.sqrt(np.sum((gapSumD/amountGapsD)**2)),
            math.sqrt(np.sum((gapSumR/amountGapsR)**2))])


    def setHomographies(self, homographies):
        self.homographies = homographies

        
    def setRegionSizeThresholds(self):
        trapezoids = [cell 
            for row in self.cellConstruct
                for cell in row
                    if isinstance(cell, TrapezoidComponent)
        ]
        amountPixels = np.array([len(tra.pixels) for tra in trapezoids])
        
        self.minRegionSize = np.min(amountPixels)
        self.maxRegionSize = np.max(amountPixels)
        
    
    def setMeanStandardDeviation(self):
        trapezoids = np.array([el.colorInfo.stdDeviation
            for row in self.cellConstruct
                for el in row
                    if isinstance(el, TrapezoidComponent)
        ])
        
        self.meanStandardDeviation = np.mean(trapezoids,axis=0)
        

    def setMeanStandardDeviationHSV(self):
        trapezoids = np.array([el.colorInfo.stdDeviationHSV
            for row in self.cellConstruct
                for el in row
                    if isinstance(el, TrapezoidComponent)
        ])
        
        self.meanStandardDeviationHSV = np.mean(trapezoids,axis=0)

    
    def setMaxStandardDeviation(self):
        trapezoids = np.array([el.colorInfo.stdDeviation
            for row in self.cellConstruct
                for el in row
                    if isinstance(el, TrapezoidComponent)
        ])
        
        self.maxStandardDeviation = np.max(trapezoids,axis=0)
        
    
    def setMinStandardDeviation(self):
        trapezoids = np.array([el.colorInfo.stdDeviation
            for row in self.cellConstruct
                for el in row
                    if isinstance(el, TrapezoidComponent)
        ])
        
        self.minStandardDeviation = np.min(trapezoids,axis=0)


    def getAllTrapezoids(self):
        x = np.array(self.cellConstruct).reshape((-1))
        return [tra.corners.reshape((-1,2)) for tra in x if isinstance(tra,TrapezoidComponent)]

            
    def toStr(self):
        output = "    |> Structure\n"
        color = (0,0,0)
        for j in range(0,len(self.cellConstruct[0])):
            output += "    |\t"
            for i in range(0,len(self.cellConstruct)):
                member = self.cellConstruct[i][j]
                
                if isinstance(member, Empty):
                    output += "E, "
                elif isinstance(member, Maybe):
                    output += "M, "
                elif isinstance(member,TrapezoidComponent):
                    #color = member.color
                    if member.isStart:
                        output += "*, "
                    else:
                        output += "T, "
            
            output += "\n"

        output += "    |"    
        return output
    
    
    def to_string_curr(self,x,y):
        output = ""
        for j in range(0,len(self.cellConstruct[0])):
            for i in range(0,len(self.cellConstruct)):
                member = self.cellConstruct[i][j]
                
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
        
   
    def truncateCellConstruct(self):
        self.cellConstruct = np.array(self.cellConstruct)[self.startPoint[1] - self.deltaUp: self.startPoint[1] + self.deltaDown + 1, self.startPoint[0]-self.deltaLeft:self.startPoint[0]+self.deltaRight + 1]    


    def evaluateMaybeCells(self,coloredImage, hsvImage):
            self.setHomographies(findHomographyAlt(self))
            
            if isinstance(self.homographies, np.ndarray): 
#                homography_center, _, _, _, _ = self.homographies
                homography_center = self.homographies
                maybeCells = []
                shape = coloredImage.shape
                
                print("    |> Evaluated maybe cells")
                print("    |   x\ty\t\tcalculated standard deviation => accepted")
                
                if homography_center.shape != (1,1):
                    for i in range(len(self.cellConstruct)):
                        for j in range(len(self.cellConstruct[i])):
                            member = self.cellConstruct[i][j]                 
        
                            if isinstance(member, Maybe): 
                                maybeCells.append((i,j))
                
                    while len(maybeCells)>0:
                        (i,j) = maybeCells.pop(0)                        
                        corners = getCornerProjections(self, i, j, shape)
                
                        if isinstance(corners, np.ndarray):                           
                            isAccepted, maybeTra = evaluateMaybeCell(coloredImage, hsvImage, self, corners, i, j)
                            
                            if isAccepted:
                                setNewMaybeNeighbours(self, maybeCells,i,j)
            
                            self.addElement(i,j,maybeTra)
                            
                        else:
                            self.addElement(i,j,Rejected())


def setNewMaybeNeighbours(env, maybeCells, i,j):
    circle = [
    (0,-1),(1,0),(0,1),(-1,0)    
    ]
    
    for (k,l) in circle:
        if 0<=i+k<len(env.cellConstruct) and 0<=j+l<len(env.cellConstruct[i]):
            ele = env.cellConstruct[i+k][j+l]
            
            if isinstance(ele, Empty):
                env.cellConstruct[i+k][j+l] = Maybe()
                if not (i+k,j+l) in maybeCells:
                    maybeCells.append((i+k,j+l))  
                    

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
    if not 0<=x<len(env.cellConstruct) or not 0<=y<len(env.cellConstruct[0]):
        return 
    
    if tra == None or not tra.isRegistered:
        env.addElement(x, y, tra)
        
        if tra == None:
            return
   
        if isinstance(tra, TrapezoidComponent):            
            projections = [
                [ 0,-1, tra.center + tra.measure.deltaToA + tra.measure.deltaToB],
                [ 1, 0, tra.center + tra.measure.deltaToD + tra.measure.deltaToA],
                [ 0, 1, tra.center + tra.measure.deltaToC + tra.measure.deltaToD],
                [-1, 0, tra.center + tra.measure.deltaToB + tra.measure.deltaToC]
            ]

            hChange = env.startPoint[1] - y
            vChange = env.startPoint[0] - x

            if hChange > 0:
                env.deltaLeft = env.deltaLeft if hChange <= env.deltaLeft else hChange
            elif  hChange < 0: 
                env.deltaRight = env.deltaRight if -hChange <= env.deltaRight else -hChange
            if vChange > 0:
                env.deltaUp = env.deltaUp if vChange <= env.deltaUp else vChange
            elif  vChange < 0: 
                env.deltaDown = env.deltaDown if -vChange <= env.deltaDown else -vChange

            for p in projections:
                    [i,j,projection] = p   
                    if not (0<=x+i<len(env.cellConstruct) and 0<=y+j<len(env.cellConstruct[0])):
                        #print("    > WARNING: tried to access out of bound cells")
                        return
                    if isinstance(env.cellConstruct[x+i][y+j],TrapezoidComponent):
                        continue

                    for k,neighbour in enumerate(neighbours):
                        if not (neighbour.isRegistered or neighbour.isStart):
                            if includesPoint(neighbour, projection[0]):
                                if 0.8<tra.area/neighbour.area<1.2:    
                                    #cv.drawContours(img,np.array([[projection,tra.center]]),-1,env.color,1)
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

    for i in range(len(env.cellConstruct)):
        for j in range(len(env.cellConstruct[i])):
            tra = env.cellConstruct[i][j]
            if isinstance(tra, TrapezoidComponent):
                ## Simple colinear
                if foundTrapezoids >= 2 and all(isColinear(trapezoidPositions[k], trapezoidPositions[k + 1], [i, j]) 
                                                  for k in range(foundTrapezoids - 1)):
                    continue

                trapezoidPositions.append([i,j])
                foundTrapezoids += 1
                
    return np.array(trapezoidPositions)


def collectPoints(env):
    trapezoidPositions = []

    for i in range(len(env.cellConstruct)):
        for j in range(len(env.cellConstruct[i])):
            tra = env.cellConstruct[i][j]
            if isinstance(tra, TrapezoidComponent):
                trapezoidPositions.append([i,j])
    return np.array(trapezoidPositions)

 
def findHomography(env):
    srcCoords = collectPoints(env)
    dstTrapezoids = [env.cellConstruct[p[0]][p[1]]  for p in srcCoords]
    dstCoords_center = np.array([tra.center[0]  for tra in dstTrapezoids])
    dstCoords_deltaToA = np.array([tra.center[0] + tra.measure.deltaToA for tra in dstTrapezoids])
    dstCoords_deltaToB = np.array([tra.center[0] + tra.measure.deltaToB for tra in dstTrapezoids])
    dstCoords_deltaToC = np.array([tra.center[0] + tra.measure.deltaToC for tra in dstTrapezoids])
    dstCoords_deltaToD = np.array([tra.center[0] + tra.measure.deltaToD for tra in dstTrapezoids])
    homography_center, valC = cv.findHomography(srcCoords, dstCoords_center)
    homography_deltaToA, valA = cv.findHomography(srcCoords, dstCoords_deltaToA)
    homography_deltaToB, valB = cv.findHomography(srcCoords, dstCoords_deltaToB)
    homography_deltaToC, valC = cv.findHomography(srcCoords, dstCoords_deltaToC)
    homography_deltaToD, valD = cv.findHomography(srcCoords, dstCoords_deltaToD)
    
    if isinstance(homography_center, np.ndarray):
        print("    |> Homography")
        print("    |   Used Point\tSource\t\tDestination")
        for i in range(len(srcCoords)):
            print(f"    |   {valC[i][0]}\t\t{srcCoords[i]}\t\t{dstCoords_center[i]}")
            
        print("    |")
        print("    |   Homography matrix")
        print(f"    |   {homography_center[0]}")
        print(f"    |   {homography_center[1]}")
        print(f"    |   {homography_center[2]}")
        print("    |")
        print("    |   Controll")
        for point in srcCoords:
            p = np.matmul(homography_center,np.append(point,1))
            print(f"    |   {point}\t->\t{p}\t->\t{p[:2]/p[2]}")
            
        print("    |")
    
        return (homography_center, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD)
    else:
        print("    |> Homography failed: Not enough colinear points")
        return None


def findHomographyAlt(env):
    srcCoords = collectPoints(env)
    dstTrapezoids = [env.cellConstruct[p[0]][p[1]]  for p in srcCoords]
    dstCoords_center = np.array([tra.center[0]  for tra in dstTrapezoids])
    dstCoords_deltaToA = np.array([tra.center[0] + tra.measure.deltaToA for tra in dstTrapezoids])
    dstCoords_deltaToB = np.array([tra.center[0] + tra.measure.deltaToB for tra in dstTrapezoids])
    dstCoords_deltaToC = np.array([tra.center[0] + tra.measure.deltaToC for tra in dstTrapezoids])
    dstCoords_deltaToD = np.array([tra.center[0] + tra.measure.deltaToD for tra in dstTrapezoids])
    srcCoords = np.array([[
        [100*p[0]+40,100*p[1]+40],
        #[100*p[0],100*p[1]],
        #[100*p[0]+80,100*p[1]],
        #[100*p[0]+80,100*p[1]+80],
        #[100*p[0],100*p[1]+80]
        ] for p in srcCoords]).reshape((-1,2))
    dstCoords = np.array([
        dstCoords_center.reshape((-1,2)),
        #dstCoords_deltaToA.reshape((-1,2)), 
        #dstCoords_deltaToB.reshape((-1,2)), 
        #dstCoords_deltaToC.reshape((-1,2)), 
        #dstCoords_deltaToD.reshape((-1,2))
        ]).transpose(1,0,2).reshape((-1,2))
    homography, val = cv.findHomography(srcCoords,dstCoords)

    if isinstance(homography, np.ndarray):
        print("    |> Homography")
        print("    |   Source\t\tDestination")
        for i in range(len(srcCoords)):
            print(f"    |   {srcCoords[i]}\t\t{dstCoords[i]}")
            
        print("    |")
        print("    |   Homography matrix")
        print(f"    |   {homography[0]}")
        print(f"    |   {homography[1]}")
        print(f"    |   {homography[2]}")
        print("    |")
        print("    |   Controll")
        for point in srcCoords:
            p = np.matmul(homography,np.append(point,1))
            print(f"    |   {point}\t->\t{p}\t->\t{p[:2]/p[2]}")
            
        print("    |")
        return homography
    else:
        print("    |> Homography failed: Not enough colinear points")
        return None


def evaluateMaybeCell(coloredImage, hsvImage, env, corners, x, y):
    shape = coloredImage.shape
    mask = np.zeros((shape[0],shape[1]))
    
    cv.drawContours(mask, [corners], -1, 1, thickness=cv.FILLED)
    cv.drawContours(mask, [corners], -1, 2, 1)
        
    contour = np.argwhere((mask == 2))
    pixels = np.vstack((np.argwhere((mask == 1)), contour))
    tra = ProjectedTrapezoidComponent(pixels[...,::-1], contour[...,::-1], corners)        
    colors = collectColors(coloredImage, tra.pixels)
    colorsHSV = collectColors(hsvImage, tra.pixels)

    tra.measure.setColorNormThreshold(colors)
    tra.setColorInfo(ColorInf(colors, colorsHSV))
    
    if tra.colorInfo.stdDeviationHSV[0] < env.meanStandardDeviationHSV[0] + (360*0.1):
        print(f"    |   {x}\t{y}\t{tra.colorInfo.stdDeviationHSV}\t=>\t{True}, Mean")
        tra.isMean = True 
        return True, tra
#    elif np.all(tra.colorInfo.stdDeviation < env.meanStandardDeviation + (255*0.05)):
#    #elif nLEQ(tra.colorInfo.stdDeviation, env.maxStandardDeviation, 2): 
#    #np.linalg.norm(tra.colorInfo.stdDeviation) <= np.linalg.norm(env.maxStandardDeviation):
#        #mean = tra.colorInfo.mean
#        #stdDeviation = tra.colorInfo.stdDeviation
#        #deviation = np.abs(colors-mean)
#        #inRangeArg = np.argwhere(np.all(deviation<=env.meanStandardDeviation, axis=1))
#        #inRange = np.array([tra.pixels[i] for i in inRangeArg]).reshape((-1,2))
#        #tra.pixels = inRange
#        print(f"    |   {x}\t{y}\t{tra.colorInfo.stdDeviationHSV}\t=>\t{True}, Partial") 
#        return True, tra    
        
    print(f"    |   {x}\t{y}\t{tra.colorInfo.stdDeviationHSV}\t=>\t{False}")
    
    return False, Rejected()
    
        
def getCornerProjections(env,i,j,shape):
#    _, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD = env.homographies
#    newA = np.matmul(homography_deltaToA,np.array([i,j,1]))
#    newB = np.matmul(homography_deltaToB,np.array([i,j,1]))
#    newC = np.matmul(homography_deltaToC,np.array([i,j,1]))
#    newD = np.matmul(homography_deltaToD,np.array([i,j,1]))
    homography = env.homographies
    newA = np.matmul(homography,np.array([100*i+5,100*j+5,1]))
    newB = np.matmul(homography,np.array([100*i+80-5,100*j+5,1]))
    newC = np.matmul(homography,np.array([100*i+80-5,100*j+80-5,1]))
    newD = np.matmul(homography,np.array([100*i+5,100*j+80-5,1]))
    
    corners = np.array([
        newA[:2]/newA[2],
        newB[:2]/newB[2],
        newC[:2]/newC[2],
        newD[:2]/newD[2]
    ]).reshape((4,2)).astype(np.int64)
    
    if not np.all((corners[:, 1] >= 0) & (corners[:, 1] < shape[0]) &
                  (corners[:, 0] >= 0) & (corners[:, 0] < shape[1])):
        return None
    
    return corners
                
        
def cleanProjectedCell(env, i, j):
    circle = [
    (0,-1),(1,0),(0,1),(-1,0)    
    ]
    neighboursToCheck = []
    neighbourCount = 0
    projectedNeighbourCount = 0
    current = env.cellConstruct[i][j]

    for (k,l) in circle:
        if 0<=i+k<len(env.cellConstruct) and 0<=j+l<len(env.cellConstruct[i]):
            neighbour = env.cellConstruct[i+k][j+l]
            
            if isinstance(neighbour, ProjectedTrapezoidComponent):
                if neighbour.registered:
                    neighbourCount += 1
                else:
                    if not neighbour.isVisited:    
                        neighbour.isVisited = True
                        neighboursToCheck.append((i+k,j+l))
            elif isinstance(neighbour, TrapezoidComponent):
                neighbourCount += 1

    if len(neighboursToCheck)!=0:
        for (k,l) in neighboursToCheck:
            cleanProjectedCell(env,k,l)
               
    current.isVisited = False

    if neighbourCount >= 2:
            current.registered = True


def cleanProjectedCells(env):
    for i in range(len(env.cellConstruct)):
        for j in range(len(env.cellConstruct[i])):
            cleanProjectedCell(env, i, j)

    for i in range(len(env.cellConstruct)):
        for j in range(len(env.cellConstruct[i])):
            tra = env.cellConstruct[i][j]

            if isinstance(tra, ProjectedTrapezoidComponent) and not tra.registered:
                    env.cellConstruct[i][j] = Rejected()

    
            
    
    
    
    
    
