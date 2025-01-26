#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

import json
import math
import os
import random
import sys
import time


import cv2 as cv
import numpy as np

import Component as C
import DirNav as DN 
import ReturningValues as RV
import TrapezoidChecker as TC
    

class Encoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.int64):
            return int(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, (TC.Rejected, TC.Maybe, TC.Empty)):
            return {}
        if isinstance(obj, (TC.Environment, TC.TrapezoidComponent, TC.ProjectedTrapezoidComponent, TC.ColorInf, TC.Measure, RV.ReturnType, RV.Result, RV.RTrapezoid)):
            return obj.__dict__

        return super().default(obj)

#logFile = open("output.log","w")
#sys.stdout = logFile

relAnnotationPath = "../annotation/"
relResDir = "../result/" 
tarDir = relAnnotationPath
annotations = DN.getFileList(relAnnotationPath, "jpg")

for (path, annotationName) in annotations:
    anNSplit = annotationName.split(".")[:-1]
    pictureAName = ".".join(anNSplit)
    jpgPictureName = pictureAName + ".jpg"
    picturename = os.path.join(relAnnotationPath,path,jpgPictureName)
    resultPath = os.path.join(relResDir,path)
    
    if not DN.fileExists(resultPath, ""): 
        os.makedirs(resultPath)

    if DN.fileExists(resultPath, pictureAName + ".json"):
        print(f"INFO: file already processed: {jpgPictureName}")
        continue

    filename = picturename

    print(f"INFO: started processing {filename}")

    picturename = picturename.split('.')[0]
    inputImage = cv.imread(filename)
    originalImage = inputImage.copy()
    bilateralFiltered = cv.bilateralFilter(originalImage, 5, 50, 5)
    hsv = cv.cvtColor(bilateralFiltered,cv.COLOR_BGR2HSV)
    grayScale = cv.cvtColor(bilateralFiltered,cv.COLOR_BGR2GRAY)    
    
    start = time.time() 
    
    shape = inputImage.shape
    adaptiveThresholdImg = cv.adaptiveThreshold(grayScale,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,1)    
    shapes, componentImg = C.collectRelevantComponentsAndBorders(adaptiveThresholdImg, 0.4)   
    
    print("    > collected all relevant components")
    
    approximations = {}
    chosenShapes = {} 
    trapezoids = []
    boxResults = []
    
    print(f"    > found {len(shapes)} contours")

    for s in shapes:
        shape = shapes[s]
        
        if len(shape.contour)>4:
            perimeter = len(shape.contour)
            approx = cv.approxPolyDP(shape.contour, 0.1*perimeter, True)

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

    
    for candidate in trapezoids:
        if not candidate.isStart and not candidate.isRegistered:
            env = TC.Environment()
            candidate.isStart = True
            env.color = (random.randint(0,256),random.randint(0,256),random.randint(0,256))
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
                
                if ((env.deltaLeft + 1 + env.deltaRight)<=3 or (env.deltaUp + 1 + env.deltaDown)<=3) and (env.deltaLeft + 1 + env.deltaRight)*(env.deltaUp + 1 + env.deltaDown)<=6:
                    continue
                if isinstance(env.homography, np.ndarray):
                    sets.append(env)



    for env in sets:
        if not env.homography is None:
            for i in range(len(env.cellConstruct)):
                for j in range(len(env.cellConstruct[i])):
                    ele = env.cellConstruct[i][j]

                    if isinstance(ele, TC.TrapezoidComponent):
                        pA = np.matmul(env.homography,np.array([100*i+10,100*j+10,1]))
                        pA = (pA[:2]/pA[2]).reshape((1,2))
                        pB = np.matmul(env.homography,np.array([100*i-10 + 80,100*j+10,1]))
                        pB = (pB[:2]/pB[2]).reshape((1,2))
                        pC = np.matmul(env.homography,np.array([100*i-10+ 80,100*j-10 + 80,1]))
                        pC = (pC[:2]/pC[2]).reshape((1,2))
                        pD = np.matmul(env.homography,np.array([100*i+10,100*j-10 + 80,1]))
                        pD = (pD[:2]/pD[2]).reshape((1,2))
                        corners = np.array([pA,pB,pC,pD]).reshape((4,2)).astype(np.int64)
    
                        cv.drawContours(originalImage, [corners], -1, (0,0,0), 1)
                        cv.drawContours(originalImage, [ele.corners], -1, (0,255,255), 1)
                    else:
                        pA = np.matmul(env.homography,np.array([100*i+10,100*j+10,1]))
                        pA = (pA[:2]/pA[2]).reshape((1,2))
                        pB = np.matmul(env.homography,np.array([100*i-10 + 80,100*j+10,1]))
                        pB = (pB[:2]/pB[2]).reshape((1,2))
                        pC = np.matmul(env.homography,np.array([100*i-10+ 80,100*j-10 + 80,1]))
                        pC = (pC[:2]/pC[2]).reshape((1,2))
                        pD = np.matmul(env.homography,np.array([100*i+10,100*j-10 + 80,1]))
                        pD = (pD[:2]/pD[2]).reshape((1,2))
                        corners = np.array([pA,pB,pC,pD]).reshape((4,2)).astype(np.int64)
    
                        cv.drawContours(originalImage, [corners], -1, (0,255,0), 1)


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
        
        innerBoxes = env.getAllTrapezoids() 
        boxResults.append(RV.Result(env.boundingBox, innerBoxes, len(innerBoxes)))
         
    jsonEnvs = json.dumps(RV.ReturnType(boxResults), cls=Encoder, indent=4) 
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

