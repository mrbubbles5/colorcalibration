import numpy as np
import sys

Image = arraylist=(int,int,int)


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
                provideLabel(tTable,visitedNodes, tPointedByList, target)
                return target
                    
            for i in tPointToList:
                label = collectAndProvideLabel(tTable, visitedNodes, i, label)
                tTable[target] = (label, tPointToList, tPointedByList)
            
    else:
        return tLabel


#    provideLabel(tTable, visitedNodes, tPointedByList, label)    
    
    return label


def provideLabel(tTable, visitedNodes, pointedByList, gLabel):
    #(label, pointToList, pointedByList) = tTable[key]

    for i in pointedByList:
        if visitedNodes[i-1] == -1:
            #(tLabel, tPointToList, tPointedByList) = tTable[i]
            collectAndProvideLabel(tTable,visitedNodes,i,gLabel)
            #tTable[i] = (gLabel, tPointToList, tPointedByList) 


def labelConnectingComponents(tTable):
    visitedNodes = [-1 for i in range(len(tTable))]

    for key, value in tTable.items():
        (label, pointToList, pointedByList) = value
        foundLabel = collectAndProvideLabel(tTable, visitedNodes, key, label) 
        provideLabel = (tTable, visitedNodes, key, foundLabel)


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
                        aNeighbour = components[y][x-1]
                    else:
                        aNeighbour = 0
                    
                    if y!=0:
                        lNeighbour = components[y-1][x]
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
    latestComponent = None
    
    print("    > start collecting components")

    for x in range(shape[1]):
        for y in range(shape[0]):
            label = img[y][x]
            if label != 0:
                if label in componentList:
                    pixels = componentList[label]
                    pixels.append([x,y])
                    componentList[label] = pixels
                else:
                    componentList[label] = [[x,y]]
                #componentList[img[y][x]-1].append([x,y])
    
    print("    > collected components")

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
    
    print("      process: 0.00%")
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
        print(f"\033[A      process: {status}%  ")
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
                else:
                    component[0].append([x,y])
    
    img[y][x] = label
    return n


def fillHoles(img, components):
    circle = [
    (-1, -1), ( 0, -1), ( 1, -1),
    ( 1,  0), ( 1,  1), 
    ( 0,  1), (-1,  1), 
    (-1,  0)]
    shape = img.shape
    
    for c in components:
        component = components[c]
        outerBorder = component[1]
        innerBorders = component[2]
        
        for border in innerBorders:
            if len(outerBorder)==0: break
            if len(border)/len(outerBorder) <= 0.5:
                for point in border:
                    [x,y] = point
    
                    for (i,j) in circle:
                        if 0<=x+i<shape[1] and 0<=y+j<shape[0]:    
                            if img[y+j][x+i]==0:
                                populateHole(img, shape, c, component, 0.5, 0, x+i, y+j)
    
        components[c] = component
    return img


def collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole):
    if 0 <= x+i < shape[1] and 0 <= y+j < shape[0]:
        ref = img[y+j][x+i]
        
        if ref==-1 and startX == x+i and startY == y+j:        
            result = [[0,0] for i in range(n+1)]    
            result[n] = [x,y]
            return result
        
        if ref == label:
            border = collectBorder(img, shape, startX, startY, -i, -j, x+i, y+j, label, n+1, isHole)
            if border != []: border[n] = [x,y]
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
        for k in range(start-1, start - 9, -1):
            (i,j) = circle[k]
            border = collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole)
            if border != []: break
        else:
            result = [[0,0] for i in range(n+1)]    
            result[n] = [x,y]
            return result
    else:
        for k in range(start - 7, start):
            (i,j) = circle[k]
            border = collectNeighbour(img, shape, startX, startY, i, j, x, y, label, n, isHole)
            if border != []: break 
        else:
            result = [[0,0] for i in range(n+1)]    
            result[n] = [x,y]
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
                    t = borders[label]    
                    
                    if  border != [] and (   border[0][0]-border[-1][0] in [-1,1] and 
                            border[0][1]-border[-1][1] in [-1,1]):
                        t[1].append(border)
                    border = t[0]
                    innerborder = t[1]
                else:
                    innerborder = []
            
                borders[label] = (border, innerborder)

    return borders


def matchBorders(labeledImage, components):
    erodedImage = erode(labeledImage)
    borders = labeledImage - erodedImage
    borderComponents = collectOrderedBorders(borders)
    matchedComponents = {}

    for c in components:
        component = components[c]
        
        if c in borderComponents:
            border = borderComponents[c][0]
            holes = borderComponents[c][1]
        else:
            border = []
            holes = []

        matchedComponents[c] = (component, border, holes)
    
    return matchedComponents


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
    
    print("    > collecting borders")
    components = matchBorders(labeledBinImage, components)
    
    print("    > filling holes")
    labeledBinImage = fillHoles(labeledBinImage, components)
    components = matchBorders(labeledBinImage, components)
    labeledBinImage = fillHoles(labeledBinImage, components)
    filteredImage = updateImage(labeledBinImage) 
    
    return (filteredImage, components)
    

