#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep  7 09:48:37 2024

@author: Justus Eggert
"""

import numpy as np
import cv2 as cv


def is_within(rectangle, point):
    
    
    
    
    if (rectangle[0][0][0] <= point[0][0] and
        rectangle[1][0][0] <= point[0][0] and
        rectangle[2][0][0] <= point[0][0] and
        rectangle[3][0][0] <= point[0][0] 
        ):
        return True
    return False


def intersetcs(current, candidate):
    
    return False
    
    # current_pixels = get_pixels(current)
    # candidate_pixels = get_pixels(candidate)
    
    # intersects = False
    # intersect = current_pixels[np.in1d(current_pixels,candidate_pixels, assume_unique=True)]
    
    # if intersect==[]:
    #     return False
    
    # return True
    
    
    # for pixel in current_pixels:
    #     for check_pixel in candidate_pixels:
    #         if pixel == check_pixel:
    #             intersects = True
    #             break
            
    #     if intersects:
    #         break
    
    
    # # x1 = max(current[0][0][0][0], candidate[0][0][0][0])
    # # y1 = max(current[0][0][0][1], candidate[0][0][0][1])
    # # x2 = min(current[0][2][0][0], candidate[0][2][0][0])
    # # y2 = min(current[0][2][0][1], candidate[0][2][0][1])
    # # area = abs((x2-x1)*(y2-y1))
    
    # return intersects
    
def calc_area(rectangle):
    return abs(0.5 * (
        (rectangle[0][0][0]*rectangle[1][0][1]-rectangle[0][0][1]*rectangle[1][0][0])
        +(rectangle[1][0][0]*rectangle[2][0][1]-rectangle[1][0][1]*rectangle[2][0][0])
        +(rectangle[2][0][0]*rectangle[3][0][1]-rectangle[2][0][1]*rectangle[3][0][0])
        +(rectangle[3][0][0]*rectangle[0][0][1]-rectangle[3][0][1]*rectangle[0][0][0])))
  

def get_delta(c1,c2,delta):
    if c1 < c2:
        return -delta

    return delta   
 

def calc_bounding_rectangles(center, coordl, coordr,scale):
    # calculates corner and the box with coordr
    
    deltal = (abs(coordl[0][0]-center[0][0]),
              abs(coordl[0][1]-center[0][1]))
    deltar = (abs(coordr[0][0]-center[0][0]),
              abs(coordr[0][1]-center[0][1]))
    
    x_delta_r = scale * get_delta(center[0][0], coordr[0][0], deltar[0])
    x_delta_l = scale * get_delta(center[0][0], coordl[0][0], deltal[0])
    
    y_delta_r = scale * get_delta(center[0][1], coordr[0][1], deltar[1])
    y_delta_l = scale * get_delta(center[0][1], coordl[0][1], deltal[1])
    
    
    pointax = center[0][0]
    pointay = center[0][1]
    
    pointax += x_delta_r + x_delta_l
    pointay += y_delta_r + y_delta_l
        
    pointbx = center[0][0]
    pointby = center[0][1]
    
    pointby += y_delta_r + y_delta_l 
    
    pointcx = center[0][0]
    pointcy = center[0][1]
    
    pointcx += x_delta_r + x_delta_l
    
    pointdx = coordr[0][0]
    pointdy = coordr[0][1]
    
    return [[[pointax,pointay], [pointbx, pointby], center[0], [pointcx, pointcy]],
            [[pointbx, pointby], [pointdx, pointdy], coordr[0], center[0]]]


def calculate_oversized_boundingbox(rectangle):
    a = calc_bounding_rectangles(rectangle[0], rectangle[3], rectangle[1], 1)
    b = calc_bounding_rectangles(rectangle[1], rectangle[0], rectangle[2], 1)
    c = calc_bounding_rectangles(rectangle[2], rectangle[1], rectangle[3], 1)
    d = calc_bounding_rectangles(rectangle[3], rectangle[2], rectangle[0], 1)    
    area = calc_area(rectangle)
    
    return [np.array([a,b,c,d]),False,area,(0,0,0)]


def collect_neighbours(center, candidates, color):
    bounding_box = calculate_oversized_boundingbox(center[0])
    
    if not center[1]:
        center[1]=True
        center[3]=color
        
        for neighbour in candidates:
            is_intersecting = intersetcs(bounding_box, neighbour)
            
            if is_intersecting and 0.95 <= center[2]/neighbour[2] <= 1.05:
                collect_neighbours(neighbour, candidates, color)
                
    return bounding_box
