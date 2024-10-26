#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

from datetime import date
#from matplotlib import pyplot as plt
#from matplotlib import image as mpimg

import sys
import time
import os
import math
from  random import *
import cv2 as cv

#import RectangleCheckerUtils as rcu
#from RectangleCheckerUtils import *
from TrapezoidChecker import *
from Component import *
# plt.title("Test Image")
# plt.xlabel("X pixel scaling")
# plt.ylabel("Y pixels scaling")

# TODO: Add automated file reading and naming of results

#filename = "../2024_07_05_Fotolabor/IMG_6610_rotated.JPG" 
#filename2 = "../Pad-S9-Plus/20240902_113614.jpg"
# image = mpimg.imread(filename)
# image2 = mpimg.imread(filename2)

# plt.imshow(image)
# plt.show()

# plt.imshow(image2)
# plt.show()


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
    
    
    #Bilateral Filter
    #input_image = cv.bilateralFilter(input_image,1,75,75)
    
    hsv = cv.cvtColor(input_image,cv.COLOR_RGB2HSV)
    splitted = cv.split(hsv)
    
    
    # for i in range(0,len(splitted)):
    #     #hsv_image = hsv[i]
    #     name= "./splitted_hsv_{0}.jpg".format(i) 
    #     cv.imwrite(name, splitted[i])
    
    start = time.time() 
    
    shape = input_image.shape
    sys.setrecursionlimit(shape[0]*shape[1]//2)
    
    adaptive_threshold_image = cv.adaptiveThreshold(splitted[2],255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)
    
    cv.imwrite("./result/bin/" +picturename+fformat, adaptive_threshold_image)
    
    #components = collectComponents(adaptive_threshold_image)    
    #(adaptive_threshold_image, filteredComponents) = filterComponentByMass(adaptive_threshold_image, components, .00001)

    print("    > start sequencing component labels") 
    labeledBinImage = sequenceComponentLabeling(adaptive_threshold_image)
    print("    > filtering by area to perimeter ratio starting")
    erodedBinImage = erode(labeledBinImage)
    borderBinImage = labeledBinImage - erodedBinImage
    borderPoints = collectComponents(borderBinImage)
    innerPoints = collectComponents(erodedBinImage)
    
    filterComponentsByAreaPerimeterRatio(adaptive_threshold_image, .5, borderPoints, innerPoints)
    print("    > filling holes")
    dilate8(adaptive_threshold_image, True)
    erode(adaptive_threshold_image)
    components = collectComponents(adaptive_threshold_image)    
    (adaptive_threshold_image, filteredComponents) = filterComponentByMass(adaptive_threshold_image, components, .00001)    


    for component in filteredComponents:
        color = (randint(0,256),randint(0,256),randint(0,256))
         
        for point in component:
            original_image[point[1]][point[0]] = color

    #print("    > filling holes")
    #adaptive_threshold_image = dilatation(adaptive_threshold_image)
    #cv.imwrite("./result/bin/" + "dilatation_" +picturename+fformat, adaptive_threshold_image)
    #adaptive_threshold_image = erode(adaptive_threshold_image, true)
    #adaptive_threshold_image = dilatation(adaptive_threshold_image)
    #adaptive_threshold_image = erode(adaptive_threshold_image)
    
    print("    > collected all components")
    cv.imwrite("./result/bin/" + "reduced_" +picturename+fformat, adaptive_threshold_image)
        
    # Find all the contours
    all_contours, hierarchy = cv.findContours(
        adaptive_threshold_image, cv.RETR_LIST, cv.CHAIN_APPROX_NONE
    )
    
    
    #cv.imwrite("./bin.jpg", binary_image)
    
    width = len(input_image)
    height = len(input_image[0])
    candidates = []
    candidates_area = 0
    rect_trapezoids = 0
    
    print(f"    > found {len(all_contours)} contours")

    # Loop through individual contours
    for contour in all_contours:      
        if len(contour)>4:
            
            # Approximate length of contour
            perimeter = cv.arcLength(contour, True)
            
            #Calculates defining points of 
            #https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm
            approx = cv.approxPolyDP(contour, 0.05 * perimeter, True)
            #approx = cv.approxPolyDP(approx, 0.2 * perimeter, True)
            
            #if len(approx) == 5 or len(approx)<4:
            #if len(approx)!=4:
            #    cv.drawContours(original_image,contour,-1,(0,255,0),1)
            #    for p in approx:
            #        original_image[p[0][1]][p[0][0]]=(255,0,0) 

            #cv.drawContours(original_image,contour,-1,(0,255,0),1)
            #for p in approx:
            #    original_image[p[0][1]][p[0][0]]=(255,0,0) 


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
                #0.70<=a_length/d_length<=1.3 and
                #0.70<=b_length/c_length<=1.3 and
                0.90<=b_length/d_length<=1.1):
                #0.70<=c_length/d_length<=1.3):
                    #cv.drawContours(original_image,contour,-1,(0,0,255),1)
                    candidate = Trapezoid(approx,False,(randint(0,256),randint(0,256),randint(0,256)))
                    rect_trapezoids += 1  
                    candidates_area += candidate.area
                    
                    if candidate.area != 0.0:
                        candidates.append(candidate)
    
    if rect_trapezoids != 0:
        mean_area = candidates_area/rect_trapezoids
    else:
        mean_area = 0
    trapezoids = []

    for candidate in candidates:
        if candidate.area>=mean_area:
            trapezoids.append(candidate)
                       
    

    sets = []
    process = 0
    number_trapezoids = len(trapezoids)

    print(f"    > processing {len(trapezoids)} trapezoid candidates")
    print("      process: 0.00\t%")
    
    for candidate in trapezoids:
        if not candidate.is_start and not candidate.is_registered:
            env = Environment()
            candidate.is_start = True
            env.color = candidate.color
            env.measure = candidate.measure
            
            find_neighbours(original_image, env, (len(env.cell_construct[0])-1)//2, (len(env.cell_construct)-1)//2, candidate, trapezoids)
            
            process += env.found_trapezoids

            if env.found_trapezoids>=1:
                sets.append(env)
            status = round(process/number_trapezoids*100,2)    
            print(f"\033[A      process: {status}%  ") 
    for env in sets:
        
        #print(env.to_string())      
        
        for i in range(len(env.cell_construct)):
            for j in range(len(env.cell_construct[i])):
                member = env.cell_construct[i][j]
                
                if isinstance(member,Trapezoid):
                    if member.is_start:
                        cv.drawContours(original_image, [member.points], -1, (0,255,0), 1)
                    else:
                        cv.drawContours(original_image, [member.points], -1, member.color, 1)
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
    
