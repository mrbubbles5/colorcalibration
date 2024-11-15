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
    input_image = cv.imread(filename)
    original_image = input_image.copy()

    # Split color room   
    hsv = cv.cvtColor(input_image,cv.COLOR_RGB2HSV)
    splitted = cv.split(hsv)
       
    #cv.imwrite("./result/bin/" +picturename+"_hue"+fformat, splitted[0])
    #cv.imwrite("./result/bin/" +picturename+"_saturation"+fformat, splitted[1])
    #cv.imwrite("./result/bin/" +picturename+"_value"+fformat, splitted[2])

    
    
    start = time.time() 
    
    shape = input_image.shape
    # Kerner support 8MB storage per default. this causes segfault. See here:
    #https://unix.stackexchange.com/questions/145557/how-does-stack-allocation-work-in-linux/239323#239323
    #https://stackoverflow.com/questions/3323001/what-is-the-maximum-recursion-depth-and-how-to-increase-it
    sys.setrecursionlimit(shape[0]*shape[1]//2)
    resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,resource.RLIM_INFINITY])
    #resource.setrlimit(resource.RLIMIT_STACK, [1024*1024*1024,4*1024*1024*1024])

    adaptive_threshold_image = cv.adaptiveThreshold(splitted[2],255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)
    
    cv.imwrite("./result/bin/" +picturename+fformat, adaptive_threshold_image)
    
    #components = collectComponents(adaptive_threshold_image)    
    #(adaptive_threshold_image, filteredComponents) = filterComponentByMass(adaptive_threshold_image, components, .00001)

    #print("    > start sequencing component labels") 
    #labeledBinImage = sequenceComponentLabeling(adaptive_threshold_image)
    #print("    > filtering by inner area to perimeter ratio")
    #erodedBinImage = erode(labeledBinImage)
    #borderBinImage = labeledBinImage - erodedBinImage
    #borderPoints = collectComponents(borderBinImage)
    #innerPoints = collectComponents(erodedBinImage)
    
    #filterComponentsByAreaPerimeterRatio(adaptive_threshold_image, .5, borderPoints, innerPoints)
    #print("    > filling holes")
    #adaptive_threshold_image = dilateAndFill8(adaptive_threshold_image)
    ##erode(adaptive_threshold_image)
    #labeledBinImage = sequenceComponentLabeling(adaptive_threshold_image)
    #components = collectComponents(labeledBinImage)    
    
    #print("    > filtering by total mass")
    #(adaptive_threshold_image, components) = filterComponentByMass(adaptive_threshold_image, components, .00001)    

    #print("    > filling holes")
    #adaptive_threshold_image = dilatation(adaptive_threshold_image)
    #cv.imwrite("./result/bin/" + "dilatation_" +picturename+fformat, adaptive_threshold_image)
    #adaptive_threshold_image = erode(adaptive_threshold_image, true)
    #adaptive_threshold_image = dilatation(adaptive_threshold_image)
    #adaptive_threshold_image = erode(adaptive_threshold_image)
    (adaptive_threshold_image, components) = collectRelevantComponentsAndBorders(adaptive_threshold_image, 0.4, .00001)   
    
    print("    > collected all relevant components")
    cv.imwrite("./result/bin/" + "reduced_" +picturename+fformat, adaptive_threshold_image)
    #cv.imwrite("./result/bin/" + "prefilled_reduced_" +picturename+fformat, pf)
    borders = np.zeros(shape)
    #for c in components:
    #    color = (np.uint8(randint(0,256)),np.uint8(randint(0,256)),np.uint8(randint(0,256)))
    #    component = components[c]
    #    
    #    for point in component[1]:
    #        borders[point[1]][point[0]] = (np.uint8(255),np.uint8(255),np.uint8(255))
        
        #for iBorder in component[2]:
        #    for point in iBorder:
        #        original_image[point[1]][point[0]] = (np.uint8(255),np.uint8(255),np.uint8(255))
    

    #erodeImage = erode(adaptive_threshold_image)
    #borders = adaptive_threshold_image - erodeImage
    cv.imwrite("./result/bin/borders" + picturename  + ".jpg", borders)    
    # Find all the contours
    #all_contours, hierarchy = cv.findContours(
    #    adaptive_threshold_image, cv.RETR_LIST, cv.CHAIN_APPROX_NONE
    #)
    
    
    #cv.imwrite("./bin.jpg", binary_image)
    
    width = len(input_image)
    height = len(input_image[0])
    candidates = []
    candidates_area = 0
    rect_trapezoids = 0
    
    candidatesImage = np.zeros(shape)

    print(f"    > found {len(components)} contours")

    # Loop through individual contours
    for c in components:
        (component, contour) = components[c]
    #for contour in all_contours:
        #TODO: Loop through all components and calculate border for that

        if len(contour)>4:
            
            # Approximate length of contour
            perimeter = len(contour)#cv.arcLength(transformedContour, True)

            #Calculates defining points of 
            #https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm
            approx = cv.approxPolyDP(np.array([contour]), 0.1*perimeter, True)

            for p in contour:
                original_image[p[1]][p[0]] = (np.uint8(255),np.uint8(0),np.uint8(0))
            for p in approx:
                original_image[p[0][1]][p[0][0]] = (0,0,255)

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
                
                #if (0.70<=a_length/b_length<=1.3 and
                #0.70<=a_length/c_length<=1.3 and
                #0.70<=a_length/d_length<=1.3 and
                #0.70<=b_length/c_length<=1.3 and
                #0.70<=b_length/d_length<=1.3 and
                #0.70<=c_length/d_length<=1.3):
                    
                if (
                0.90<=a_length/c_length<=1.1 and
                0.90<=b_length/d_length<=1.1):
                    #foundComponent = False
                    #candidate = None
                    #for component in components: 
                    #    c = [(p[0],p[1]) for p in component]

                    #    for point in approx:
                    #        if (point[0][0],point[0][1]) in c:
                    #            foundComponent = True
                    #            candidate = TrapezoidComponent(component,approx)
                    #            break
                    #        if foundComponent:
                    #            break
                    #    if foundComponent:
                    #        break                              
                    
                    candidate = TrapezoidComponent(component, contour, approx)
                    #candidate = Trapezoid(approx,False,yi((randint(0,256),randint(0,256),randint(0,256)))
                    rect_trapezoids += 1  
                    candidates_area += candidate.area
                    
                    if candidate.area != 0.0:
                        print("Filling Holes")
                        fillHoles(adaptive_threshold_image,candidate.pixels, candidate.contour)
                        print("Update Image")    
                        updateImage(candidatesImage, shape, candidate.pixels)
                        candidates.append(candidate)
    
    trapezoids = []
    for candidate in candidates:
            trapezoids.append(candidate)
                       
    cv.imwrite("./result/bin/" + "reduced_filled_" +picturename+fformat, adaptive_threshold_image)
    

    sets = []
    process = 0
    number_trapezoids = len(trapezoids)

    print(f"    > processing {len(trapezoids)} trapezoid candidates")
    print("      process: 0.00\t%")
    
    for candidate in trapezoids:
        if not candidate.isStart and not candidate.isRegistered:
            env = Environment()
            candidate.isStart = True
            #env.color = candidate.color
            env.color = (randint(0,256),randint(0,256),randint(0,256))
            env.measure = candidate.measure
            
            findNeighboursTC(original_image, env, (len(env.cell_construct[0])-1)//2, (len(env.cell_construct)-1)//2, candidate, trapezoids)
            
            process += env.found_trapezoids

            if env.found_trapezoids>=1:
                sets.append(env)
            status = round(process/number_trapezoids*100,2)    
            print(f"\033[A      process: {status}%  ")

    for env in sets:
        for i in range(len(env.cell_construct)):
            for j in range(len(env.cell_construct[i])):
                member = env.cell_construct[i][j]
                
                if isinstance(member,Trapezoid):
                    if member.isStart:
                        cv.drawContours(original_image, [member.points], -1, (0,255,0), 1)
                    else:
                        cv.drawContours(original_image, [member.points], -1, member.color, 1)
                elif isinstance(member,TrapezoidComponent):                    
                    if member.isStart:
                        cv.drawContours(original_image, np.array([member.contour]), -1, (0,255,0), 1)
                    else:
                        cv.drawContours(original_image, np.array([member.contour]), -1, env.color, 1)
                elif isinstance(member, Maybe):
                    if member.pointing_neighbours>=4:
                        member = interpolate_trapezoid(env, i, j)
                        #find_neighbours(env, i, j, member, candidates)
                        
                        cv.drawContours(original_image, [member.points], -1, member.color, 2)
        #print(env.to_string())
                        
    
    stop = time.time()
    
    # Display the result
    #cv.imshow("Detected Rectangles", original_image)
    #cv.waitKey(0)
    #cv.destroyAllWindows()
    
    cv.imwrite("./result/" + date + "--" + picturename+fformat, original_image)
    print("    > processed " + tar_dir + picturename + '.' + extension)
    print(f"     -> in {stop - start} s")
    
