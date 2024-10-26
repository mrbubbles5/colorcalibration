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
    components = np.zeros(shape, dtype=int)
    
    print("    > first iteration over the image starting")
    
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
    
    #captureMisses(equivalenceList)
    print("    > labeling of graphs starting")

    labelConnectingComponents(equivalenceList)
    lastLabel = 0
    lastTranslation = 0
    scale = shape[0]*shape[1]
    
    print("    > second iteration over the image starting")
    print("      process: 0.00%")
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
    componentList = [[] for i in range(np.max(img))]
    shape = img.shape
    latestComponent = None
    
    print("    > start collecting components")

    for x in range(shape[1]):
        for y in range(shape[0]):
            if img[y][x]!=0:
                componentList[img[y][x]-1].append([x,y])
    
    print("    > collected components")

    return componentList


def filterComponentsByAreaPerimeterRatio(img, ratio, borderPoints, innerPoints):
    for i in range(len(borderPoints)):
        if i < len(innerPoints):
            amountInnerPoints = len(innerPoints[i])
        else:
            amountInnerPoints = 0

        if borderPoints[i] != []:
            if amountInnerPoints/len(borderPoints[i]) < ratio:
                if amountInnerPoints != 0:    
                    for point in innerPoints[i]:
                        img[point[1]][point[0]] = 0

                for point in borderPoints[i]:
                    img[point[1]][point[0]] = 0


def filterComponentByMass(img: Image, components:list, mass:float):
    filteredComponents = []
    shape = img.shape
    filteredImg = np.zeros(shape)

    for component in components:
        if len(component)/(shape[0]*shape[1])>mass:
            filteredComponents.append(component)
        else:
            for point in component:
                img[point[1]][point[0]] = 0
            
    return (img, filteredComponents)


def erode(img):
    # 4 neighbourhood 
    erotionImg = img.copy()
    shape = img.shape
    
    for x in range(shape[1]):
        for y in range(shape[0]):
            for i in [-1,1]:
                for j in [-1,1]:
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        if img[y][x]!=img[y+j][x+i]:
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


def dilate8(img, fillHoles):

    shape = img.shape
    dilatationImg = img.copy()
    color = 0

    for x in range(shape[1]):
        for y in range(shape[0]):
            nNeighbours = 0

            for i in range(-1,2):
                for j in range(-1,2):
                    if 0<=x+i<shape[1] and 0<=y+j<shape[0]:
                        if img[y+j][x+i]!=0:
                             nNeighbours += 1
                             color = img[y+j][x+i]   
            
            if not fillHoles:
                if nNeighbours > 0:
                    dilatationImg[y][x] = color   
            else:
                if nNeighbours > 3:  
                    img[y][x] = color
                    dilatationImg[y][x] = color   
    return dilatationImg
