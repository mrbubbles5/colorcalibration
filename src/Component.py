import math
import numpy as np

import cv2 as cv

#from matplotlib import pyplot as plt

Image = arraylist=(int,int,int)

class Component:
    def __init__(self, 
        label : int, 
        pixels : list):
        self.label = label
        self.pixels = pixels


class Shape:
    def __init__(self, 
        component : Component,
        contour : list):
        self.component = component
        self.contour = contour


class Counter:
    i = 0
    

def collectComponents(labeledBinImage, componentImg, amountLabels, stats, minWeight):    
    """
    Collect components into a dicitonary

    Args:
        labeledBinImage: An labeled image
        componentImg: An image to collect components visualy
        amountLabels (int): Totel Amount of labels
        stats: Dictionary of all component information
        minWeight (int): minimum value of component size
    returns:
        Dict of components
    """

    componentList = {}
    componentPixelList = {}
    imgShape = labeledBinImage.shape
    
    for label in range(1, amountLabels):
        if stats[label][4]>minWeight:
            componentPixelList[label] = (Counter(),np.zeros((stats[label][4],2)).astype(int))
    
    for x in range(imgShape[1]):
        for y in range(imgShape[0]):
            label = labeledBinImage[y][x]
            if label in componentPixelList:
                (counter,pixelList) = componentPixelList[label]
                pixelList[counter.i] = [x,y]
                counter.i += 1
#                componentImg[y][x] = (255,0,0)
#            elif label!=0:
#                componentImg[y][x] = (0,255,0)
    
    for label in componentPixelList:
        componentList[label] = Component(label,componentPixelList[label][1])

    return componentList


def filterShapesByCircularity(componentImg, ratio:float, shapes:dict):
    """
    filter shapes by their circularity

    Args:
        componentImg: Image for visualization
        ratio (float): Value in [0,1] to fiulter by
        shapes: Dictionaory of shapes
    """


    toRemove = []

    for s in shapes:
        shape = shapes[s]
        if (math.pi*4)*len(shape.component.pixels)/math.pow(len(shape.contour),2) < ratio:
            toRemove.append(s)

    for s in toRemove:
        shape = shapes.pop(s)

        for (x,y) in shape.component.pixels:
            componentImg[y][x] = (0,0,255)

        
def contourIsOuterBorder(img, point):
    """
    Checks if a given point (of a border) is an 0-zhk border
    """

    [x,y] = point
    if img[y][x] == 0:
            return True
    return False


def fillHoles(img, componentImg, shapes):
    """
    Fills all holes of every shape

    Args:
        img: input image 
        componentImg: image for visualization
        shapes: dictionary of shapes
    Returns:
        dictionary of shapes and an image
    """ 

    print("    > filling holes")    
    cv.drawContours(img, [shapes[s].contour for s in shapes], -1, (255,), thickness=cv.FILLED)
    
    amountLabels, labeledBinImage, stats, centroid = cv.connectedComponentsWithStats(img,8)
    contours, hierarchy = cv.findContours(img, cv.RETR_CCOMP, cv.CHAIN_APPROX_NONE)
    contours = collectOuterContours(labeledBinImage, contours, hierarchy)
    components = collectComponents(labeledBinImage, componentImg, amountLabels, stats, 0)
    return generateShapes(components, contours, amountLabels), img
        

def collectOuterContours(img, contours, hierarchy):
    """
    Collect all outer Contours of an binary img

    Args:
        img: labeled image
        contours: list of contours
        hierarchy: list of contour hierarchy
    returns:
        All outer contours
    """
    outerContours = {}
    
    if hierarchy is None:
        return outerContours
    for i, h in enumerate(hierarchy[0]):
        [successor, predecessor, child, parent] = h
        if parent == -1:
            if not contourIsOuterBorder(img, contours[i][0][0]):
                [x,y] = contours[i][0][0]
                label = img[y][x]
                shape = contours[i].shape
                outerContours[label] = contours[i].reshape(shape[0],shape[-1])    

    return outerContours


def generateShapes(components: dict, contours: list, amountLabels: int):
    shapes = {}
    
    for label in components:
        shapes[label] = Shape(components[label], contours[label])

    return shapes


def collectRelevantComponentsAndBorders(img, areaPerimeterRatio):
    """
    Wrapper function to receive all relevant shapes of an image
    """
    
    componentImg = np.zeros((img.shape[0],img.shape[1],3))

    print("    > collecting contours")
    contours, hierarchy = cv.findContours(img, cv.RETR_CCOMP, cv.CHAIN_APPROX_NONE)

    print("    > start sequencing component labels")
    #Federico Bolelli, Stefano Allegretti, Lorenzo Baraldi, and Costantino Grana. Spaghetti Labeling: Directed Acyclic Graphs for Block-Based Connected Components Labeling. IEEE Transactions on Image Processing, 29(1):1999–2012, 2019.
    amountLabels, labeledBinImage, stats, centroid = cv.connectedComponentsWithStats(img,8)
    
    
    areas, counts = np.unique(stats[:,4], return_counts=True)

    print("    > Component size distribution")
    #print(f"     Areas     =\t {areas}")
    #print(f"     Counts    =\t {counts}")

    minWeightIndex = np.argmax(counts)
    minWeight = areas[minWeightIndex] if areas[minWeightIndex]>10 else 25

    print(f"      Peak Size =\t {minWeight}")
    #plt.plot(areas,counts,'o')
    #plt.show()
    
    print("    > collecting outer contours")
    contours = collectOuterContours(labeledBinImage, contours, hierarchy)
    
    print("    > collecting components")
    components = collectComponents(labeledBinImage, componentImg, amountLabels, stats, minWeight)
    
    print("    > match contours and shapes")
    shapes = generateShapes(components, contours, amountLabels)
   
    print("    > filtering by inner area to perimeter ratio")
    filterShapesByCircularity(componentImg, areaPerimeterRatio, shapes)
        
    return shapes, componentImg
    

