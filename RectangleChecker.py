#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Sep  4 15:54:35 2024

@author: Justus Eggert
"""

from matplotlib import pyplot as plt
from matplotlib import image as mpimg

import sys
import math
import random
import cv2 as cv

import RectangleCheckerUtils as rcu
from RectangleCheckerUtils import *


plt.title("Test Image")
plt.xlabel("X pixel scaling")
plt.ylabel("Y pixels scaling")

# TODO: Add automated file reading and naming of results

filename = "../2024_07_05_Fotolabor/IMG_6610_rotated.JPG" 
filename2 = "../Pad-S9-Plus/20240902_113614.jpg"
image = mpimg.imread(filename)
image2 = mpimg.imread(filename2)

plt.imshow(image)
plt.show()

plt.imshow(image2)
plt.show()


# Read the input image
input_image = cv.imread(filename2)
original_image = input_image.copy()

#Bilateral Filter
input_image = cv.bilateralFilter(input_image,1,75,75)

# Convert image to grayscale
grayscale_image = cv.cvtColor(input_image, cv.COLOR_BGR2GRAY)
#canny_image = cv.Canny(grayscale_image, 10, 50, None, 3)

adaptive_threshold_image = cv.adaptiveThreshold(grayscale_image,255,cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY,11,2)

#cv.imwrite("./canny_20240902_113330.jpg", canny_image)
cv.imwrite("./at_20240902_113330.jpg", adaptive_threshold_image)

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

        # Approximate contour to a polygon
        perimeter = cv.arcLength(contour, True)
        approx = cv.approxPolyDP(contour, 0.02 * perimeter, True)
        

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
                area = rcu.calc_area(approx)
                
                if area != 0.0:
                    candidates.append(Trapezoid(approx,False,area,(255,255,0),[]))
                   
    
sets = []
for candidate in candidates:
    if not candidate.is_start:
        memberset = Member_Set()
        memberset.add_member(candidate)
        memberset.add_edge(candidate)
        candidate.member_set = memberset
        color = (
            random.randrange(0,255,1),
            random.randrange(0,255,1),
            random.randrange(0,255,1))
        rcu.collect_neighbours(candidate, candidates,color)
        
        # for box in bb:
        #     cv.drawContours(original_image, box.points, -1, (255,255,255), 2)
        memberset.categorize_members()
        
        if len(memberset.members)>1:
            sets.append(memberset)    

        cv.drawContours(original_image, [candidate.bounding_box.points], -1, (0,255,0), 2)

for memberset in sets:
    if len(memberset.members)>0:

            
        for member in memberset.members:
            cv.drawContours(original_image, [member.points], -1, member.color, 2)


#for candidate in candidates:
#    if len(candidate.neighbours)!=0:
#        #print(str(candidate.neighbours))
#        cv.drawContours(original_image, [candidate.points], -1, candidate.color, 2)

# Display the result
#cv.imshow("Detected Rectangles", original_image)
#cv.waitKey(0)
#cv.destroyAllWindows()

cv.imwrite("./20240916_113330.jpg", original_image)


    
