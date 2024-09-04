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
import numpy as np
import cv2 as cv


plt.title("Test Image")
plt.xlabel("X pixel scaling")
plt.ylabel("Y pixels scaling")

filename = "../2024_07_05_Fotolabor/IMG_6610_rotated.JPG" 
filename2 = "../Pad-S9-Plus/20240902_113330.jpg"
image = mpimg.imread(filename)
image2 = mpimg.imread(filename2)

plt.imshow(image)
plt.show()

plt.imshow(image2)
plt.show()


# Read the input image
# source: https://www.delftstack.com/howto/python/opencv-detect-rectangle/
input_image = cv.imread(filename)
original_image = input_image.copy()

#ksize = 5
#sigma = 0.3*((ksize-1)*0.5 - 1) + 0.8
#kernel = cv.getGaussianKernel(ksize, sigma)
#blured = cv.GaussianBlur(original_image, (5,5), 3)
#blured = cv.bilateralFilter(original_image,9,75,75) # does not seem to fit

# Convert image to grayscale
grayscale_image = cv.cvtColor(input_image, cv.COLOR_BGR2GRAY)
#grayscale_image = cv.cvtColor(blured, cv.COLOR_BGR2GRAY)
canny_image = cv.Canny(grayscale_image, 50, 200, None, 3)

#cv.imshow("GrayScaleImage", grayscale_image)

# Convert to binary image
_, binary_image = cv.threshold(canny_image, 0, 255, cv.THRESH_BINARY + cv.THRESH_OTSU) #calc otsu value
cv.imshow("BinaryImage",binary_image)

# Find all the contours
all_contours, hierarchy = cv.findContours(
    binary_image, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE
)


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
            
            if (0.75<=a_length/b_length<=1.25 and
            0.75<=a_length/c_length<=1.25 and
            0.75<=a_length/d_length<=1.25 and
            0.75<=b_length/c_length<=1.25 and
            0.75<=b_length/d_length<=1.25 and
            0.75<=c_length/d_length<=1.25):
                area = abs(0.5 * (
                    (approx[0][0][0]*approx[1][0][1]-approx[0][0][1]*approx[1][0][0])
                    +(approx[1][0][0]*approx[2][0][1]-approx[1][0][1]*approx[2][0][0])
                    +(approx[2][0][0]*approx[3][0][1]-approx[2][0][1]*approx[3][0][0])
                    +(approx[3][0][0]*approx[0][0][1]-approx[3][0][1]*approx[0][0][0])))
                
                candidates.append([approx,False,area])
            
for candidate in candidates:
    x, y, w, h = cv.boundingRect(candidate[0])
    cv.drawContours(original_image, [candidate], -1, (0, 255, 0), 1)

# Display the result
#cv.imshow("Detected Rectangles", original_image)
cv.waitKey(0)
cv.destroyAllWindows()