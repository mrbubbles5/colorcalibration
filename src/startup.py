#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

from datetime import date
#from matplotlib import pyplot as plt
#from matplotlib import image as mpimg

import resource
import sys
import time
import os
import math
from  random import *
import cv2 as cv

from TrapezoidChecker import *
from Component import *



tar_dir = "../tests/target/"
res_dir = "./result/"

date = str(date.today())
fformat = ".png"

pictures = os.listdir(tar_dir)

for picturename in pictures:
    picturelist = picturename.split('.')
    picturename = picturelist[0]
    extension = picturelist[1]
    print("INFO: started processing " + tar_dir + picturename + "." + extension)    
    filename = tar_dir + picturename + '.' + extension

    picturename = picturename.split('.')[0]

    # Read the input image
    inputImage = cv.imread(filename)
    originalImage = inputImage.copy()

    # Split color room   
    #hsv = cv.cvtColor(inputImage,cv.COLOR_RGB2HSV)
    #splitted = cv.split(hsv)
    grayScale = cv.cvtColor(inputImage,cv.COLOR_RGB2GRAY) 

    #cv.imwrite("./result/bin/" +picturename+"_hue"+fformat, splitted[0])
    #cv.imwrite("./result/bin/" +picturename+"_saturation"+fformat, splitted[1])
    #cv.imwrite("./result/bin/" +picturename+"_value"+fformat, splitted[2])

    
    
    start = time.time() 
    
    shape = inputImage.shape
    # Kerner support 8MB storage per default. this causes segfault. See here:
    #https://unix.stackexchange.com/questions/145557/how-does-stack-allocation-work-in-linux/239323#239323
    #https://stackoverflow.com/questions/3323001/what-is-the-maximum-recursion-depth-and-how-to-increase-it
    sys.setrecursionlimit(shape[0]*shape[1]//2)
    resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,resource.RLIM_INFINITY])
    #resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,4*1024*1024*1024])

    #adaptiveThresholdImg = cv.adaptiveThreshold(splitted[2],255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,21,0)
    adaptiveThresholdImg = cv.adaptiveThreshold(grayScale,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,1)
    
    cv.imwrite("./result/bin/" +picturename+fformat, adaptiveThresholdImg)
    
    shapes = collectRelevantComponentsAndBorders(adaptiveThresholdImg, 0.4)   
    
    print("    > collected all relevant components")
    cv.imwrite("./result/bin/" + "reduced_" +picturename+fformat, adaptiveThresholdImg)
    
    approximations = {}
    chosenShapes = {} 
    trapezoids = []
    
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

            #for p in shape.contour:
            #    originalImage[p[1]][p[0]] = (np.uint8(255),np.uint8(0),np.uint8(0))
            #for p in approx:
            #    originalImage[p[0][1]][p[0][0]] = (0,0,255)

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
    chosenShapes, filteredImage = fillHoles(np.zeros(adaptiveThresholdImg.shape, dtype=np.uint8), chosenShapes)
    
    for s in chosenShapes:
        shape = chosenShapes[s]
        perimeter = len(shape.contour)#cv.arcLength(transformedContour, True)
        approx = cv.approxPolyDP(shape.contour, 0.1*perimeter, True)
        candidate = TrapezoidComponent(shape.component, shape.contour, approx)
        trapezoids.append(candidate)
    
    cv.imwrite("./result/bin/" + "filtered_" +picturename+fformat, filteredImage)  
    
    for candidate in trapezoids:
        if not candidate.isStart and not candidate.isRegistered:
            env = Environment()
            candidate.isStart = True
            env.color = (randint(0,256),randint(0,256),randint(0,256))
            env.measure = candidate.measure
            
            findNeighboursTC(originalImage, env, (len(env.cell_construct[0])-1)//2, (len(env.cell_construct)-1)//2, candidate, trapezoids)
            
            if env.found_trapezoids>=1:
                sets.append(env)

    for env in sets:
        for i in range(len(env.cell_construct)):
            for j in range(len(env.cell_construct[i])):
                member = env.cell_construct[i][j]
                
                if isinstance(member,Trapezoid):
                    if member.isStart:
                        cv.drawContours(originalImage, [member.points], -1, (0,255,0), 1)
                    else:
                        cv.drawContours(originalImage, [member.points], -1, member.color, 1)
                elif isinstance(member,TrapezoidComponent):                    
                    if member.isStart:
                        cv.drawContours(originalImage, np.array([member.contour]), -1, (0,255,0), 1)
                    else:
                        cv.drawContours(originalImage, np.array([member.contour]), -1, env.color, 1)
                elif isinstance(member, Maybe):
                    if member.pointing_neighbours>=4:
                        member = interpolate_trapezoid(env, i, j)
                        #find_neighbours(env, i, j, member, candidates)
                        
                        cv.drawContours(originalImage, [member.points], -1, member.color, 2)
                        
    
    stop = time.time()
    
    cv.imwrite("./result/" + date + "--" + picturename+fformat, originalImage)
    print("    > processed " + tar_dir + picturename + '.' + extension)
    print(f"     -> in {stop - start} s")
    
