import math
import numpy as np
import sys

import random
import cv2 as cv

Image = arraylist=(int,int,int)


def collectAndProvideLabel_iterative(tTable, visitedNodes, target, label):
    stack = [target]
    
    while stack:
        current_target = stack.pop()
        tLabel, tPointToList, tPointedByList = tTable[current_target]
        
        # Process node if it hasn't been visited
        if visitedNodes[current_target - 1] == -1:
            visitedNodes[current_target - 1] = current_target
            if tLabel != -1 and tLabel != current_target:
                label = tLabel
                
            if label != -1:
                # Update label
                tTable[current_target] = (label, tPointToList, tPointedByList)
                
                # Add children to stack
                stack = tPointToList + tPointedByList + stack
            else:
                if not tPointToList:
                    continue
                
                stack = tPointToList + tPointedByList + stack
        else:
            if tLabel != -1:
                visitedNodes[current_target - 1] = current_target
                continue
                
    return label


def labelConnectingComponents(tTable):
    visitedNodes = [-1 for i in range(len(tTable))]

    for key, value in tTable.items():
        (label, pointToList, pointedByList) = value
        if label != -1 and key==label:
            collectAndProvideLabel_iterative(tTable, visitedNodes, key, label) 

    n = len(tTable)
    
    for key, value in tTable.items():
        if visitedNodes[key-1] == -1:
            (label, pointToList, pointedByList) = value
        
            if label == -1:
                label = n
                collectAndProvideLabel_iterative(tTable, visitedNodes, key, label)
                tTable[key] = (label,pointToList,pointedByList)
                n += 1
    
def sequenceComponentLabeling(img: Image) -> list:    
    n = 0  
    equivalenceList = {}
    label = 1
    shape = img.shape
    scale = shape[0]*shape[1]
    components = np.zeros(shape, dtype=int)
    
    print("    > first iteration over the image starting") 
    print("      process: 0.00%")
    for x in range(shape[1]):
        for y in range(shape[0]):
            #if 1<=x and 1<=y:    
                if img[y][x]==255:
                    if x!=0:
                        aNeighbour = components[y-1][x]
                    else:
                        aNeighbour = 0
                    
                    if y!=0:
                        lNeighbour = components[y][x-1]
                    else:
                        lNeighbour = 0

                    if (lNeighbour != n) != (aNeighbour != n):
                        if lNeighbour != n:    
                            components[y][x] = lNeighbour
                        else:
                            components[y][x] = aNeighbour 
                    elif lNeighbour == aNeighbour and aNeighbour != n:
                        components[y][x] = aNeighbour
                    elif lNeighbour != n and aNeighbour != n:
                        components[y][x] = aNeighbour 
                        (aLabel, aPointToList, aPointedByList) = equivalenceList[aNeighbour]
                        (lLabel, lPointToList, lPointedByList) = equivalenceList[lNeighbour]
                        lLabel = -1

                        aPointedByList.append(lNeighbour)
                        lPointToList.append(aNeighbour)
                                                
                        equivalenceList[aNeighbour] = (aLabel,aPointToList, aPointedByList)
                        equivalenceList[lNeighbour] = (lLabel,lPointToList, lPointedByList)
                    else:
                        components[y][x] = label
                        
                        if not label in equivalenceList:    
                            equivalenceList[label]=(label,[],[])
                        
                        label += 1
    
        status = round(((x+1)*(y+1))/scale*100,2) 
        print(f"\033[A      process: {status}%  ")

    print("    > labeling of graphs starting")
    labelConnectingComponents(equivalenceList)

    print("    > second iteration over the image starting")
    print("      process: 0.00%")
    lastLabel = 0
    lastTranslation = 0
    
    for x in range(shape[1]):
        for y in range(shape[0]):
            if components[y][x] != n:
                (label, _, _) = equivalenceList[components[y][x]]
                lastLabel = components[y][x]
                lastTranslation = label
                components[y][x] = label
        status = round(((x+1)*(y+1))/scale*100,2) 
        print(f"\033[A      process: {status}%  ")

    return components 


class Component:
    label:int
    pixelList:list

    def __init__(self, label, pixel):
        self.label = label
        self.pixelList = [pixel]


def collectComponents(img:Image) -> list:
    componentList = {} # [[] for i in range(np.max(img))]
    shape = img.shape
    scale = shape[0]*shape[1]
    latestComponent = None
    
    print("    -> start collecting components")
    print("         process: 0.00%")
    for x in range(shape[1]):
        for y in range(shape[0]):
            label = img[y][x]
            if label != 0:
                if label in componentList:
                    pixels = componentList[label]
                    pixels.append((x,y))
                    componentList[label] = pixels
                else:
                    componentList[label] = [(x,y)]

        status = round(((x+1)*(y+1))/scale*100,2) 
        print(f"\033[A        process: {status}%      ")    
    print("    ->   collected components")

    return componentList


def filterComponentsByCircularity(ratio, components):
    toRemove = []
    for c in components:   
        if (math.pi*4)*len(components[c][0])/math.pow(len(components[c][1]),2) < ratio:
            toRemove.append(c)

    for c in toRemove:
        components.pop(c)


def filterComponentByMass(imgSize,components:dict, lowerBoundary:float, upperBoundary:float):
    toDelete = []

    for c in components:
        component = components[c]
        if not lowerBoundary < len(component)/imgSize < upperBoundary:
            toDelete.append(c)

    for c in toDelete:
        components.pop(c)


def erode(img):
    circle = [
    ( 0, -1), 
    ( 1,  0), 
    ( 0,  1), 
    (-1,  0)]
    erotionImg = np.array(img, copy=True, dtype=int)
    shape = img.shape
    
    for x in range(shape[1]):
        for y in range(shape[0]):
            for (i,j) in circle:
                if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                    if img[y][x]!=img[y+j][x+i]:
                        erotionImg[y][x] = 0
                else:
                    if img[y][x]!=0:
                        erotionImg[y][x] = 0
    return erotionImg


def fillHoles(img, components):
    print("    > filling holes")

    shape = img.shape
    circle = [
        ( 0, -1), 
        ( 1,  0), 
        ( 0,  1), 
        (-1,  0)] 
    for c in components:
        cmpt = components[c]
        component = cmpt[0]
        border = cmpt[1]
        k = 0       
        while k<len(component):
            (x,y) = component[k]
            if not (x,y) in border:
                for (i,j) in circle:
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        if img[y+j][x+i] == 0:
                            img[y+j][x+i] = img[y][x]
                            component.append((x+i,y+j))
                                    
            k += 1


def collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole):
    if 0 <= x+i < shape[1] and 0 <= y+j < shape[0]:
        ref = img[y+j][x+i]
        
        if ref==-1 and startX == x+i and startY == y+j:        
            result = [(0,0) for i in range(n+1)]    
            result[n] = (x,y)
            return result
        elif ref==-1:    
            border = collectBorder(img, shape, startX, startY, -i, -j, x+i, y+j, label, n+1, isHole)
            if border != []: border[n] = (x,y)
            return border
        elif ref == label:
            border = collectBorder(img, shape, startX, startY, -i, -j, x+i, y+j, label, n+1, isHole)
            if border != []: border[n] = (x,y)
            return border
        
    return []
        
    
def collectBorder(img, shape, startX, startY, fx, fy, x, y, label, n, isHole):
    #circle = [
    #(-1, -1), ( 0, -1), ( 1, -1),
    #( 1,  0), ( 1,  1), 
    #( 0,  1), (-1,  1), 
    #(-1,  0)]
    circle = [
    ( 0, -1), 
    ( 1,  0),
    ( 0,  1), 
    (-1,  0)  
    ]
    
    if fx == 0 and fy == 0:    
        start = 0
    else:
        start = circle.index((fx,fy))
        
    img[y][x] = -1
    
    if isHole:
        border = []
        return border
        for k in range(start-1, start - 9, -1):
            (i,j) = circle[k]
            border = collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole)
            if border != []: break
        else:
            result = [(0,0) for i in range(n+1)]    
            result[n] = (x,y)
            return result
    else:
        #for k in range(start - 7, start):
        for k in range(start - 3, start):
            (i,j) = circle[k]
            border = collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole)
            if border != []: break 
        else:
            result = [(0,0) for i in range(n+1)]    
            result[n] = (x,y)
            return result

    return border


def collectContours(img, components):
    cImg = img.copy()
    shape = img.shape
    borders = {}

    for x in range(shape[1]):
        for y in range(shape[0]):
            label = cImg[y][x]
            if label != 0 and label != -1:
                if label in components:
                    isHole = label in borders
                    border = collectBorder(cImg, shape, x, y, 0, 0, x, y, label, 0, False)
                
                    if not label in borders:
                        borders[label] = (components[label],border)
                        #border = borders[label]    
            
                    #borders[label] = border

    return borders


def matchBorders(labeledImage, components):
    erodedImage = erode(labeledImage)
    borders = labeledImage - erodedImage
    matchedComponents = collectContours(borders, components)
    
    return matchedComponents


def filterComponents(img, components):
    componentsToDelete = []

    for c in components:
        component = components[c]

        if component[1]==[]: componentsToDelete.append(c)
        elif not component[1][0][0]-component[1][-1][0] in [-1,1] and not component[1][0][1]-component[1][-1][1] in [-1,1]: componentsToDelete.append(c)
    
    for c in componentsToDelete:
        components.pop(c)

def updateImageWithComponents(img,shape,components):
    if img==None:
        img = np.zeros(shape)

    for _,component in components.items():
        for point in component[1]:
            img[point[1]][point[0]] = np.uint(255)
    
    return img


def collectRelevantComponentsAndBorders(img, areaPerimeterRatio, lowerBoundary, upperBoundary):
    print("    > start sequencing component labels")
    labeledBinImage = sequenceComponentLabeling(img)
    components = collectComponents(labeledBinImage)
    
    testImg = np.zeros((img.shape[0],img.shape[1],3))
    for c in components:
        color = (np.uint8(random.randint(0,255)),np.uint8(random.randint(0,255)),np.uint8(random.randint(0,255)))
        for point in components[c]:
            testImg[point[1]][point[0]] = color
    cv.imwrite("../sequenceImg.png", testImg) 


    print("    > filtering by total mass")
    #filterComponentByMass(img.shape[0]*img.shape[1], components, lowerBoundary, upperBoundary)
    
    print("    > collecting borders")
    components = matchBorders(labeledBinImage, components)

    print("    > filtering by inner area to perimeter ratio")
    #filterComponentsByCircularity(areaPerimeterRatio, components)
    #filterComponents(labeledBinImage, components)
    
    testImg = np.zeros((img.shape[0],img.shape[1],3))
    for c in components:
        color = (np.uint8(random.randint(0,255)),np.uint8(random.randint(0,255)),np.uint8(random.randint(0,255)))
        for point in components[c][1]:
            testImg[point[1]][point[0]] = color
    cv.imwrite("../contours_sequenceImg.png", testImg) 
    
    return components
    

