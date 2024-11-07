import numpy as np
import sys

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
                # for i in tPointToList:
                #     stack.append((i, label))
                # for i in tPointedByList:
                #     stack.append((i, label))
            else:
                if not tPointToList:
                    continue
                
                stack = tPointToList + tPointedByList + stack
        else:
            if tLabel != -1:
                visitedNodes[current_target - 1] = current_target
                continue
                
    return label


def collectAndProvideLabel(tTable, visitedNodes, target, label):
    (tLabel, tPointToList, tPointedByList) = tTable[target]
    
    # Collecting the label of branches below
    if visitedNodes[target-1] == -1:
        visitedNodes[target-1] = target
        if tLabel != -1 and tLabel!=target:
           label = tLabel
                
        if label != -1:
            #provide label to following branch of target
            tTable[target] = (label, tPointToList, tPointedByList)
            
            for i in tPointToList:
                collectAndProvideLabel(tTable, visitedNodes, i, label)
        else:
            if tPointToList == []:
                return target
                    
            for i in tPointToList:
                label = collectAndProvideLabel(tTable, visitedNodes, i, label)
                
                if label!=-1: 
                    tTable[target] = (label, tPointToList, tPointedByList)   
    else:
        if tLabel != -1:
            visitedNodes[target-1] = target
            return tLabel

    if label == -1:
        visitedNodes[target-1] = -1
        
    return label


def labelConnectingComponents(tTable):
    visitedNodes = [-1 for i in range(len(tTable))]

    for key, value in tTable.items():
        (label, pointToList, pointedByList) = value
        if label != -1 and key==label:
            collectAndProvideLabel_iterative(tTable, visitedNodes, key, label) 
        #provideLabel(tTable, visitedNodes, pointedByList, foundLabel)

    n = len(tTable)
    
    for key, value in tTable.items():
        if visitedNodes[key-1] == -1:
            (label, pointToList, pointedByList) = value
            #label = 
        
            if label == -1:
                label = n
                collectAndProvideLabel_iterative(tTable, visitedNodes, key, label)
                tTable[key] = (label,pointToList,pointedByList)
                n += 1
    
def sequenceComponentLabeling(img: Image) -> list:    
    n = 0

    #if len(img[0][0])==3:
    #    n = (0,0,0)
    #else:
    #    n = 0
    
    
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
                #componentList[img[y][x]-1].append([x,y])
        status = round(((x+1)*(y+1))/scale*100,2) 
        print(f"\033[A        process: {status}%      ")
    
    print("    ->   collected components")

    return componentList


def filterComponentsByAreaPerimeterRatio(img, ratio, borderPoints, innerPoints):
    for c in borderPoints:
        if c in innerPoints:
            amountInnerPoints = len(innerPoints[c])
        else:
            amountInnerPoints = 0
    
        if amountInnerPoints/len(borderPoints[c]) < ratio:
            if amountInnerPoints != 0:
                for point in innerPoints[c]:       
                    img[point[1]][point[0]] = 0

            for point in borderPoints[c]:
                img[point[1]][point[0]] = 0
            
    #for i in range(len(borderPoints)):
    #    if i < len(innerPoints):
    #        amountInnerPoints = len(innerPoints[i])
    #    else:
    #        amountInnerPoints = 0
#
    #    if borderPoints[i] != []:
    #        if amountInnerPoints/len(borderPoints[i]) < ratio:
    #            if amountInnerPoints != 0:    
    #                for point in innerPoints[i]:
    #                    img[point[1]][point[0]] = 0
#
    #            for point in borderPoints[i]:
    #                img[point[1]][point[0]] = 0


def filterComponentByMass(img: Image, components:dict, mass:float):
    filteredComponents = {}
    #filteredComponents = []
    shape = img.shape

    for c in components:
        component = components[c]
    #for component in components:
        #if len(component)/(shape[0]*shape[1])>mass:
        if len(component)/(shape[0]*shape[1])>mass:
            #filteredComponents.append(component)
            filteredComponents[c] = component
        else:
            for point in component:
                img[point[1]][point[0]] = np.uint(0)
            
    return (img, filteredComponents)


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


def dilate4(img):

    shape = img.shape
    dilatationImg = img.copy()

    for x in range(shape[1]):
        for y in range(shape[0]):
            for i in [-1,1]:
                for j in [-1,1]:
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        if img[y+j][x+i]!=0:
                             dilatationImg[y][x] = img[y+j][x+i]   
    
    return dilatationImg


def dilateAndFill8(img):
    shape = img.shape
    scale = shape[0]*shape[1]
    numberOfNeighbours = 0
    dilatedImg = img.copy()
    
    print("         process: 0.00%")
    for x in range(shape[1]):
        for y in range(shape[0]):
            numberOfNeighbours = 0

            for i in range(-1,2):
                for j in range(-1,2):
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        if img[y+j][x+i]!=0:
                            numberOfNeighbours += 1
                            foundNeighbour = True
                            
                            if numberOfNeighbours > 4:
                                break
                if numberOfNeighbours > 4:
                    break
            
            if numberOfNeighbours > 4:
                img[y][x] = np.uint(255)   
        
        status = round(((x+1)*(y+1))/scale*100,2) 
        print(f"\033[A        process: {status}%            ")
    return img


def populateHole(img, shape, label, component, ratio, n, x, y):
    n += 1

    if n > len(component[0]) * ratio: return -1

    img[y][x] = -1
    circle = [
    (-1, -1), ( 0, -1), ( 1, -1),
    ( 1,  0), ( 1,  1), 
    ( 0,  1), (-1,  1), 
    (-1,  0)]

    for (i,j) in circle:
        if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
            if img[y+j][x+i]==0:
                n = populateHole(img, shape, label, component, ratio, n, x+i, y+j)

                if n == -1:
                    img[y][x] = 0
                    return n
                    
    component[0].append([x,y])
    img[y][x] = label
    return n


def fillHoles(img, components):
    shape = img.shape
    cImg = img.copy()
    borderPoints = []
    circle = [
    (-1, -1), ( 0, -1), ( 1, -1),
    ( 1,  0), ( 1,  1), 
    ( 0,  1), (-1,  1), 
    (-1,  0)]
    #circle = [
    #( 0, -1), 
    #( 1,  0), 
    #( 0,  1), 
    #(-1,  0)]
    
    #for c in components:
    #    component = components[c]
    #    borderPoints += component[1]
    for x in range(shape[1]):
        for y in range(shape[0]):
            if img[y][x] == 0:
                foundNoBorderPixel = False
                for (i,j) in circle: 
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        label = img[y+j][x+i]
                        foundBorderPixel = label!=0 and (x+i,y+j) in components[label][1]
                        
                        if foundBorderPixel:
                            break
                
                if not foundBorderPixel and label != 0:            
                    component = components[label]
                    if component[1]!=[]:
                        component[0].append((x,y))
                        components[label] = component
                        img[y][x] = label

def fillHoles_old(img, components):
    circle = [
    (-1, -1), ( 0, -1), ( 1, -1),
    ( 1,  0), ( 1,  1), 
    ( 0,  1), (-1,  1), 
    (-1,  0)]
    shape = img.shape
    
    toDelete = []
    
    n = 0
    
    for c in components:
        component = components[c]
        outerBorder = component[1]
        innerBorders = component[2]
        
        for border in innerBorders:
            if len(outerBorder)==0: break
            for point in border:
                [x,y] = point

                for (i,j) in circle:
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:    
                        if img[y+j][x+i]==0:
                            n = populateHole(img, shape, c, component, 1, 0, x+i, y+j)
                if n==-1:
                    break
            if n==-1:
                toDelete.append(c)
                break
            
    for c in toDelete:
        component = components[c]
        for point in component[0]:
            [x,y] = point
            img[y][x] = 0
        components.pop(c)
    
    #components[c] = component
    return img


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
    circle = [
    (-1, -1), ( 0, -1), ( 1, -1),
    ( 1,  0), ( 1,  1), 
    ( 0,  1), (-1,  1), 
    (-1,  0)]
    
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
        for k in range(start - 7, start):
            (i,j) = circle[k]
            border = collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole)
            if border != []: break 
        else:
            result = [(0,0) for i in range(n+1)]    
            result[n] = (x,y)
            return result

    return border


def collectOrderedBorders(img):
    cImg = img.copy()
    shape = img.shape
    borders = {}

    for x in range(shape[1]):
        for y in range(shape[0]):
            label = cImg[y][x]
            if label != 0 and label != -1:
                isHole = label in borders
                border = collectBorder(cImg, shape, x, y, 0, 0, x, y, label, 0, isHole)
                
                if label in borders:
                    border = borders[label]    
            
                borders[label] = border

    return borders


def matchBorders(labeledImage, components):
    erodedImage = erode(labeledImage)
    borders = labeledImage - erodedImage
    borderComponents = collectOrderedBorders(borders)
    matchedComponents = {}

    for c in components:
        component = components[c]
        
        if c in borderComponents:
            border = borderComponents[c]
        else:
             border = []
        if border!=[]:
            matchedComponents[c] = (component, border)
    
    return matchedComponents


def filterComponents(img, components):
    componentsToDelete = []

    for c in components:
        component = components[c]

        if component[1]==[]: componentsToDelete.append(c)
        elif not component[1][0][0]-component[1][-1][0] in [-1,1] and not component[1][0][1]-component[1][-1][1] in [-1,1]: componentsToDelete.append(c)
    
    for c in componentsToDelete:
        component = components[c]

        for (x,y) in component[0]:
            img[y][x] = 0
        components.pop(c)

def updateImage(labeledBinImage):
    img = np.where(np.uint64(labeledBinImage)==np.uint64(0), labeledBinImage, np.uint8(255))
    
    return img

# Bundled functions 

def collectRelevantComponentsAndBorders(img, areaPerimeterRatio, massRatio):
    print("    > start sequencing component labels")
    labeledBinImage = sequenceComponentLabeling(img)
    
    print("    > filtering by inner area to perimeter ratio")
    erodedBinImage = erode(labeledBinImage)
    borderBinImage = labeledBinImage.copy() - erodedBinImage
    borderPoints = collectComponents(borderBinImage)
    innerPoints = collectComponents(erodedBinImage)

    filterComponentsByAreaPerimeterRatio(labeledBinImage, areaPerimeterRatio, borderPoints, innerPoints)
    
    #img = dilateAndFill8(img)
    #labeledBinImage = sequenceComponentLabeling(img)
    components = collectComponents(labeledBinImage)

    print("    > filtering by total mass")
    (labeledBinImage, components) = filterComponentByMass(labeledBinImage, components, massRatio)
    
    #filteredImage = updateImage(labeledBinImage)
    #labeledBinImage = sequenceComponentLabeling(filteredImage)

    print("    > collecting borders")
    components = matchBorders(labeledBinImage, components)
    filterComponents(labeledBinImage, components)

    print("    > filling holes")
    fillHoles(labeledBinImage, components)
    filteredImage = updateImage(labeledBinImage) 
    
    return (filteredImage, components)
    

