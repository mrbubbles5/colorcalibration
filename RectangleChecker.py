#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

from matplotlib import pyplot as plt
from matplotlib import image as mpimg

import sys
import os
import math
from  random import *
import cv2 as cv

#import RectangleCheckerUtils as rcu
#from RectangleCheckerUtils import *
from TrapezoidChecker import *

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

pictures = os.listdir(tar_dir)

for picturename in pictures:
    filename = tar_dir + picturename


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
    
    
    
    
    
    
    # Convert image to grayscale
    #grayscale_image = cv.cvtColor(input_image, cv.COLOR_BGR2GRAY)
    #canny_image = cv.Canny(grayscale_image, 10, 50, None, 3)
    
    #adaptive_threshold_image = cv.adaptiveThreshold(grayscale_image,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)
    adaptive_threshold_image = cv.adaptiveThreshold(splitted[2],255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)
    
    #cv.imwrite("./canny_20240902_113330.jpg", canny_image)
    cv.imwrite("./result/bin/" +picturename, adaptive_threshold_image)
    
    #cv.imshow("GrayScaleImage", grayscale_image)
    
    # Convert to binary image
    #_, binary_image = cv.threshold(canny_image, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU) #calc otsu value
    #_, binary_image2 = cv.threshold(adaptive_threshold_image, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU) #calc otsu value
    #binary_image = cv.adaptiveThreshold(input_image,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)
    #cv.imshow("BinaryImage",binary_image)
    #cv.imwrite("./bin2_20240902_113330.jpg", binary_image2)
    
    # Find all the contours
    all_contours, hierarchy = cv.findContours(
        adaptive_threshold_image, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE
    )
    
    
    #cv.imwrite("./bin.jpg", binary_image)
    
    width = len(input_image)
    height = len(input_image[0])
    candidates = []
    
    # Loop through individual contours
    for contour in all_contours:
        
        if len(contour)>4:
            
            cv.drawContours(original_image,contour,-1,(0,255,0),1)
    
            # Approximate contour to a polygon
            perimeter = cv.arcLength(contour, True)
            
            #https://en.wikipedia.org/wiki/Ramer%E2%80%93Douglas%E2%80%93Peucker_algorithm
            approx = cv.approxPolyDP(contour, 0.01 * perimeter, True)
            
    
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
                
                if (0.90<=a_length/b_length<=1.1 and
                0.90<=a_length/c_length<=1.1 and
                0.90<=a_length/d_length<=1.1 and
                0.90<=b_length/c_length<=1.1 and
                0.90<=b_length/d_length<=1.1 and
                0.90<=c_length/d_length<=1.1):
                    #area = calc_area(approx)
                    
                    candidate = Trapezoid(approx,False,(randint(0,256),randint(0,256),randint(0,256)))
                
                    if candidate.area != 0.0:
                        candidates.append(candidate)
                       
    
    cv.imwrite(picturename, original_image)    
    sets = []
    for candidate in candidates:
        if not candidate.is_start and not candidate.is_registered:
            env = Environment()
            candidate.is_start = True
            env.color = candidate.color
            env.measure = candidate.measure
            
            find_neighbours(env, (len(env.cell_construct[0])-1)//2, (len(env.cell_construct)-1)//2, candidate, candidates)
            
            if env.found_trapezoids>=1:
                sets.append(env)
    
    for env in sets:
        
        print(env.to_string())      
        
        for i in range(len(env.cell_construct)):
            for j in range(len(env.cell_construct[i])):
                member = env.cell_construct[i][j]
                
                if isinstance(member,Trapezoid):
                    if member.is_start:
                        cv.drawContours(original_image, [member.points], -1, (0,255,0), 2)
                    else:
                        cv.drawContours(original_image, [member.points], -1, member.color, 2)
                elif isinstance(member, Maybe):
                    if member.pointing_neighbours>=4:
                        member = interpolate_trapezoid(env, i, j)
                        #find_neighbours(env, i, j, member, candidates)
                        
                        cv.drawContours(original_image, [member.points], -1, member.color, 2)
        print(env.to_string())
                        
    
    # Display the result
    #cv.imshow("Detected Rectangles", original_image)
    #cv.waitKey(0)
    #cv.destroyAllWindows()
    
    cv.imwrite("./result/" + picturename, original_image)


    
