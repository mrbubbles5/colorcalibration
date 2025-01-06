#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

import json
import math
import os
import resource
import sys
import time

import cv2 as cv
import numpy as np

import Component as C
import DirNav as DN 
import TrapezoidChecker as TC

from datetime import date
from random import *


#if __name__ == "__main__":
#    tarDir = str(sys.arg[1])


class Result:
    correspondingBB = list[int]
    resultBB = list[int]
    rInnerBoxes = list[int]
    rAmountInnerBoxes = int
    intersectionArea = float
    unionArea = float
    intersectionOverUnion = float
    
    
    def __init__(self, correspondingBB, resultBB, intersectionArea, unionArea, innerBoxes):
        self.correspondingBB = correspondingBB
        self.resultBB = resultBB
        self.intersectionArea = intersectionArea
        self.unionArea = unionArea
        self.intersectionOverUnion = self.intersectionArea/self.unionArea
        self.rInnerBoxes = innerBoxes
        self.amountInnerBoxes = len(innerBoxes)


class ReturnType:
    amountBoundingBoxes = int
    results = list[float]

    def __init__(self, amountBoundingBoxes):
        self.amountBoundingBoxes = amountBoundingBoxes
        self.results = []
    

class Encoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.int64):
            return int(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, (TC.Rejected, TC.Maybe, TC.Empty)):
            return {}
        if isinstance(obj, (TC.Environment, TC.TrapezoidComponent, TC.ProjectedTrapezoidComponent, TC.ColorInf, TC.Measure, ReturnType, Result)):
            return obj.__dict__

        return super().default(obj)

#logFile = open("output.log","w")
#sys.stdout = logFile

tarDir = "../tests/target/"

resDir = "./result/"

date = str(date.today())
fformat = ".png"

absAnnotationPath = "/home/justus/Documents/projects/BA_Informatik/annotation/"
absResDir = "/home/justus/Documents/projects/BA_Informatik/result/" 
tarDir = absAnnotationPath

annotations = DN.getFileList(absAnnotationPath)

#pictures = os.listdir(tarDir)

#for picturename in pictures:
#print(annotations)
for (path, annotationName) in annotations:
    anNSplit = annotationName.split(".")[:-1]
    pictureAName = ".".join(anNSplit)
    jpgPictureName = pictureAName + ".jpg"
    picturename = os.path.join(absAnnotationPath,path,jpgPictureName)
    resultPath = os.path.join(absResDir,path)
    #print(resultPath)
    
    if not DN.fileExists(resultPath, ""): 
        os.makedirs(resultPath)

    if DN.fileExists(resultPath, pictureAName + ".json"):
        print(f"INFO: file already processed: {jpgPictureName}")
        continue

    if DN.fileExists(absAnnotationPath, os.path.join(path,pictureAName + ".json")):
        jsonFile = open(os.path.join(absAnnotationPath, path,pictureAName + ".json"), 'r')
        data = json.load(jsonFile)
        shapes = data.get("shapes",[])
        boundingBoxes = np.array([[[int(x),int(y)] for x,y in shape.get("points",[])] for shape in shapes])
    else:
        boundingBoxes = np.array([])

    rt = ReturnType(len(boundingBoxes))

    #print(resDir + tarDir.replace("/","--").replace("..","")+picturename+".json")

    #picturelist = picturename.split('.')
    #picturename = picturelist[0]
    #extension = picturelist[1]
    filename = picturename
    print(f"INFO: started processing {filename}")# + tarDir + picturename + "." + extension)    


    picturename = picturename.split('.')[0]

    # Read the input image
    inputImage = cv.imread(filename)
    originalImage = inputImage.copy()
    bilateralFiltered = cv.bilateralFilter(originalImage, 5, 50, 5)
    
    # Split color room   
    hsv = cv.cvtColor(inputImage,cv.COLOR_RGB2HSV)
    #splitted = cv.split(hsv)
    #grayScale = cv.cvtColor(inputImage,cv.COLOR_RGB2GRAY) 
    grayScale = cv.cvtColor(bilateralFiltered,cv.COLOR_RGB2GRAY) 

    #cv.imwrite("./result/bin/" +picturename+"_hue"+fformat, splitted[0])
    #cv.imwrite("./result/bin/" +picturename+"_saturation"+fformat, splitted[1])
    #cv.imwrite("./result/bin/" +picturename+"_value"+fformat, splitted[2])

    
    
    start = time.time() 
    
    shape = inputImage.shape
    # Kerner support 8MB storage per default. this causes segfault. See here:
    #https://unix.stackexchange.com/questions/145557/how-does-stack-allocation-work-in-linux/239323#239323
    #https://stackoverflow.com/questions/3323001/what-is-the-maximum-recursion-depth-and-how-to-increase-it
    #sys.setrecursionlimit(shape[0]*shape[1]//2)
    #resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,resource.RLIM_INFINITY])
    #resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,4*1024*1024*1024])

    #adaptiveThresholdImg = cv.adaptiveThreshold(splitted[2],255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,21,0)
    adaptiveThresholdImg = cv.adaptiveThreshold(grayScale,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,1)
    
    #cv.imwrite("./result/bin/gray_" +picturename+fformat, grayScale)
    #cv.imwrite("./result/bin/" +picturename+fformat, adaptiveThresholdImg)
    
    shapes, componentImg = C.collectRelevantComponentsAndBorders(adaptiveThresholdImg, 0.4)   
    
    print("    > collected all relevant components")
    #cv.imwrite("./result/bin/" + "reduced_" +picturename+fformat, adaptiveThresholdImg)
    
    approximations = {}
    chosenShapes = {} 
    trapezoids = []
    boxResults = []
    
    print(f"    > found {len(shapes)} contours")

    for s in shapes:
        shape = shapes[s]
        
        if len(shape.contour)>4:
            # Approximate length of contour
            perimeter = len(shape.contour)#cv.arcLength(transformedContour, True)

            #Calculates defining points of 
            #https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm
            #approx = cv.approxPolyDP(np.array([shape.contour]), 0.1*perimeter, True)
            approx = cv.approxPolyDP(shape.contour, 0.1*perimeter, True)

            # Calculate aspect ratio and bounding box        
            if len(approx) == 4:
                a = [approx[0][0][0]-approx[1][0][0],approx[0][0][1]-approx[1][0][1]]
                a_length = math.sqrt(pow(a[0],2)+pow(a[1],2))
                b = [approx[1][0][0]-approx[2][0][0],approx[1][0][1]-approx[2][0][1]]
                b_length = math.sqrt(pow(b[0],2)+pow(b[1],2))
                c = [approx[2][0][0]-approx[3][0][0],approx[2][0][1]-approx[3][0][1]]
                c_length = math.sqrt(pow(c[0],2)+pow(c[1],2))
                d = [approx[3][0][0]-approx[0][0][0],approx[3][0][1]-approx[0][0][1]]
                d_length = math.sqrt(pow(d[0],2)+pow(d[1],2))
                    
                if (
                0.90<=a_length/c_length<=1.1 and
                0.90<=b_length/d_length<=1.1):         
                    if len(shape.component.pixels) != 0.0:
                        chosenShapes[s] = shape
      
    print(f"    > processing {len(chosenShapes)} trapezoid candidates")
    
    sets = []
    process = 0
    number_trapezoids = len(trapezoids)
    chosenShapes, filteredImage = C.fillHoles(np.zeros(adaptiveThresholdImg.shape, dtype=np.uint8), componentImg, chosenShapes)

    for s in chosenShapes:
        shape = chosenShapes[s]
        perimeter = len(shape.contour)
        approx = cv.approxPolyDP(shape.contour, 0.1*perimeter, True)
        candidate = TC.TrapezoidComponent(shape.component.pixels, shape.contour, approx)
        colors = TC.collectColors(inputImage, candidate.pixels)
        colorsHSV = TC.collectColors(hsv, candidate.pixels)
        colorInfo = TC.ColorInf(colors, colorsHSV)
        
        candidate.measure.setColorNormThreshold(colors)
        candidate.setColorInfo(colorInfo)
        trapezoids.append(candidate)
    
    #cv.imwrite("./result/bin/" + "filtered_" +picturename+fformat, filteredImage)  
    
    for candidate in trapezoids:
        if not candidate.isStart and not candidate.isRegistered:
            env = TC.Environment()
            candidate.isStart = True
            env.color = (randint(0,256),randint(0,256),randint(0,256))
            env.measure = candidate.measure
            
            TC.findNeighboursTC(originalImage, env, (len(env.cellConstruct[0])-1)//2, (len(env.cellConstruct)-1)//2, candidate, trapezoids)
            
            if env.foundTrapezoids>=4:
                env.setColorThreshold()
                env.setRegionSizeThresholds()
                env.setMeanStandardDeviation()
                env.setMaxStandardDeviation()
                env.setMinStandardDeviation()
                env.setMeanStandardDeviationHSV()
                env.truncateCellConstruct()
                print(f"    |> Environment {env}")
                print("    |-----")
                print(env.toStr())
                print("    |> Statistics")
                print("    |   Trapezoids:")
                print("    |   x\ty\tmean\t\t\t\t\tvariance\t\t\t\t\tstandard deviation")
                for x,row in enumerate(env.cellConstruct):
                    for y,ele in enumerate(row):
                        if isinstance(ele, TC.TrapezoidComponent):
                            #print(f"    |   {x}\t{y}\t{ele.colorInfo.mean}\t{ele.colorInfo.var}\t{ele.colorInfo.stdDeviation}")
                            print(f"    |   {x}\t{y}\t{ele.colorInfo.meanHSV}\t{ele.colorInfo.varHSV}\t{ele.colorInfo.stdDeviationHSV}")
                
                print("    |")
                print("    |   Mean standard deviation")
                print(f"    |   {env.meanStandardDeviationHSV}")
                print("    |")
                print("    |")
                print("    |   Max standard deviation")
                print(f"    |   {env.maxStandardDeviation}")
                print("    |")
                print("    |")
                print("    |   Min standard deviation")
                print(f"    |   {env.minStandardDeviation}")
                print("    |")

                env.evaluateMaybeCells(bilateralFiltered, hsv)
                env.setBoundingBox()

                print("    |> Environment bounding box")
                boundingBox = str(env.boundingBox).replace('\n','')
                print(f"    |   {boundingBox}") 
                print("    |-----")

                if isinstance(env.homographies, np.ndarray):
                    sets.append(env)



    for env in sets:
#        print(f"    |> Environment {env}")
#        print("    |-----")
#        print("    |> Environment bounding box")
#        print(f"    |   {env.boundingBox}") 
#        print("    |> Statistics")
#        print("    |   Trapezoids:")
#        print("    |   x\ty\tmean\t\t\t\t\tvariance\t\t\t\t\tstandard deviation")
#        for x,row in enumerate(env.cellConstruct):
#            for y,ele in enumerate(row):
#                if isinstance(ele, TC.TrapezoidComponent):
#                    print(f"    |   {x}\t{y}\t{ele.colorInfo.mean}\t{ele.colorInfo.var}\t{ele.colorInfo.stdDeviation}")
#        
#        print("    |")
#        print("    |   Mean standard deviation")
#        print(f"    |   {env.meanStandardDeviation}")
#        print("    |")
#        print("    |")
#        print("    |   Max standard deviation")
#        print(f"    |   {env.maxStandardDeviation}")
#        print("    |")
#        print("    |")
#        print("    |   Min standard deviation")
#        print(f"    |   {env.minStandardDeviation}")
#        print("    |")
#        
#
#        cv.drawContours(originalImage, [env.boundingBox], -1, (0,0,255), 1)

#        (homography_center, homography_deltaToA, homography_deltaToB, homography_deltaToC, homography_deltaToD) = env.homographies
                
#        if homography_center.shape != (1,1):
#            shape = inputImage.shape
#            for i in range(len(env.cellConstruct)):
#                for j in range(len(env.cellConstruct[i])):
#                    member = env.cellConstruct[i][j]
#                    
#                    
#                    if isinstance(member,TC.ProjectedTrapezoidComponent):    
#                        newCenter = np.matmul(homography_center,np.array([i,j,1]))
#                        #cv.drawContours(originalImage, np.array([member.center]), -1, (255,255,255), 1)
#                        #cv.drawContours(originalImage, np.array([[(newCenter[:2]/newCenter[2]).astype(np.int64)]]), -1, (0,0,0), 1)
#                        if member.isMean:
#                            cv.drawContours(originalImage, [member.corners], -1, (200,200,200), 1)
#                        else:
#                            cv.drawContours(originalImage, [member.corners], -1, (100,100,100), 1)
#                    elif isinstance(member,TC.TrapezoidComponent):    
#                        newCenter = np.matmul(homography_center,np.array([i,j,1]))
#                        cv.drawContours(originalImage, np.array([member.center]), -1, (255,255,255), 1)
#                        cv.drawContours(originalImage, np.array([[(newCenter[:2]/newCenter[2]).astype(np.int64)]]), -1, (0,0,0), 1)
#                        
#                        if member.isStart:
#                            cv.drawContours(originalImage, [member.contour], -1, (0,255,0), 1)
#                        else:
#                            cv.drawContours(originalImage, [member.contour], -1, env.color, 1)
#                        cv.drawContours(originalImage, np.array([member.center+member.measure.deltaToA]), -1, (255,255,255), 1)
#                        cv.drawContours(originalImage, np.array([member.center+member.measure.deltaToD]), -1, (0,0,0), 1)
#                    elif isinstance(member, TC.Maybe):                            
#                        newCenter = np.matmul(homography_center,np.array([i,j,1]))
#                        newA = np.matmul(homography_deltaToA,np.array([i,j,1]))
#                        newB = np.matmul(homography_deltaToB,np.array([i,j,1]))
#                        newC = np.matmul(homography_deltaToC,np.array([i,j,1]))
#                        newD = np.matmul(homography_deltaToD,np.array([i,j,1]))
#                        corners = np.array([
#                            newA[:2]/newA[2],
#                            newB[:2]/newB[2],
#                            newC[:2]/newC[2],
#                            newD[:2]/newD[2]
#                        ]).reshape((4,2)).astype(np.int64)
#                        
#                        if not np.all((corners[:, 1] >= 0) & (corners[:, 1] < inputImage.shape[0]) &
#                                      (corners[:, 0] >= 0) & (corners[:, 0] < inputImage.shape[1])):
#                            continue
#
#                        cv.drawContours(originalImage, np.array([[(newCenter[:2]/newCenter[2]).astype(np.int64)]]), -1, (0,0,255), 1)
#                        cv.drawContours(originalImage, [corners], -1, (0,0,255), 1)
#                    elif isinstance(member, TC.Rejected):
#                        newCenter = np.matmul(homography_center,np.array([i,j,1]))
#                        newA = np.matmul(homography_deltaToA,np.array([i,j,1]))
#                        newB = np.matmul(homography_deltaToB,np.array([i,j,1]))
#                        newC = np.matmul(homography_deltaToC,np.array([i,j,1]))
#                        newD = np.matmul(homography_deltaToD,np.array([i,j,1]))
#                        corners = np.array([
#                            newA[:2]/newA[2],
#                            newB[:2]/newB[2],
#                            newC[:2]/newC[2],
#                            newD[:2]/newD[2]
#                        ]).reshape((4,2)).astype(np.int64)
#                        
#                        if not np.all((corners[:, 1] >= 0) & (corners[:, 1] < inputImage.shape[0]) &
#                                      (corners[:, 0] >= 0) & (corners[:, 0] < inputImage.shape[1])):
#                            continue
#
#                        cv.drawContours(originalImage, np.array([[(newCenter[:2]/newCenter[2]).astype(np.int64)]]), -1, (255,0,0), 1)
#                        cv.drawContours(originalImage, [corners], -1, (0,0,0), 1)
#                    else:
#                        newCenter = np.matmul(homography_center,np.array([i,j,1]))
#                        newA = np.matmul(homography_deltaToA,np.array([i,j,1]))
#                        newB = np.matmul(homography_deltaToB,np.array([i,j,1]))
#                        newC = np.matmul(homography_deltaToC,np.array([i,j,1]))
#                        newD = np.matmul(homography_deltaToD,np.array([i,j,1]))
#                        corners = np.array([
#                            newA[:2]/newA[2],
#                            newB[:2]/newB[2],
#                            newC[:2]/newC[2],
#                            newD[:2]/newD[2]
#                        ]).reshape((4,2)).astype(np.int64)
#                        
#                        if not np.all((corners[:, 1] >= 0) & (corners[:, 1] < inputImage.shape[0]) &
#                                      (corners[:, 0] >= 0) & (corners[:, 0] < inputImage.shape[1])):
#                            continue
#
#                        cv.drawContours(originalImage, np.array([[(newCenter[:2]/newCenter[2]).astype(np.int64)]]), -1, (255,0,0), 1)
#                        cv.drawContours(originalImage, [corners], -1, (255,0,0), 1)                        
#                        
#        print("    |-----")
        
        for box in boundingBoxes:
            ret, intersectionPoints = cv.intersectConvexConvex(box, env.boundingBox)
            if ret > 0:
                intersectionArea = cv.contourArea(intersectionPoints)
                boundingBoxArea = cv.contourArea(box)
                envBBoxArea = cv.contourArea(env.boundingBox)
                unionArea = boundingBoxArea + envBBoxArea - intersectionArea

                #boxResults.append((box, env.boundingBox, intersectionArea/unionArea))
                boxResults.append(Result(box, env.boundingBox, intersectionArea, unionArea, env.getAllTrapezoids()))
                
                cv.drawContours(originalImage, boxResults[-1].rInnerBoxes, -1, (0,0,0), 1)

                break
        else:
                boxResults.append(Result([],env.boundingBox,0,-1, env.getAllTrapezoids()))
         
    rt.results = boxResults
    jsonEnvs = json.dumps(rt, cls=Encoder, indent=4) 
    results = open(os.path.join(resultPath,pictureAName + ".json"),"w")
    results.write(jsonEnvs)
    results.close()
    stop = time.time()
      

    #cv.imwrite("./result/" + date + "__" + picturename+fformat, originalImage)
    cv.imwrite(os.path.join(resultPath,pictureAName + ".png"), originalImage)
    #cv.imwrite(os.path.join(resultPath,"component_filtering_" + pictureAName + ".png"), componentImg)
    #cv.imwrite("./result/" + date + "__" + "bilateral_" + picturename+fformat, bilateralFiltered)
    print(f"    > processed {os.path.join(tarDir,path,pictureAName+'.png')}")# + tarDir + picturename + '.jpg')
    print(f"     -> in {stop - start} s")
   
#sys.stdout = sys.__stdout__
#logFile.close()

