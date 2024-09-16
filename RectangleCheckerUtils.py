#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep  7 09:48:37 2024

@author: Justus Eggert
"""

import math 
import numpy as np
import cv2 as cv

class Trapzezoid:
    def __init__(self, points, is_center, area, color):
        self.points = points
        self.is_center = is_center
        self.area = area
        self.color = color
        


def is_within(rectangle, point):
    
    
    
    
    if (rectangle[0][0][0] <= point[0][0] and
        rectangle[1][0][0] <= point[0][0] and
        rectangle[2][0][0] <= point[0][0] and
        rectangle[3][0][0] <= point[0][0] 
        ):
        return True
    return False


def calc_length(point):
    return math.sqrt(pow(point[0],2)+pow(point[1],2))


def intersetcs(current, candidate):
    # An Algorithm for Judging Points Inside or Outside A Polygon
    # Ye, Guangrui, Shiqi

    points_len = len(current.points)
    
    for point in candidate.points:
        f = 0
        
        for i,curr_point in enumerate(current.points):
            if i == points_len-1:
                border1 = 0
            else:
                border1 = i+1
                
            if i == 0:
                border2 = -1
            else:
                border2 = i-1
                
            if (curr_point[0][0] < point[0][0] 
                and current.points[border1][0][0]>=point[0][0]):
                val = ((point[0][1]-curr_point[0][1])*(current.points[border1][0][0]-curr_point[0][0])
                        -(current.points[border1][0][1]-curr_point[0][1])*(point[0][0]-curr_point[0][0]))
                
                if val>0:
                    f+=1
            
            elif (curr_point[0][0] < point[0][0]
                and current.points[border2][0][0]>=point[0][0]):                
                val = ((point[0][1]-curr_point[0][1])*(current.points[border2][0][0]-curr_point[0][0])
                       -(current.points[border2][0][1]-curr_point[0][1])*(point[0][0]-curr_point[0][0]))
                    
                if val>0:
                    f+=1
        
        if f%2==1:
            return True
    
    return False

    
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
 

def calc_point(center, coordl, coordr,scale):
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
    
    return [[pointax,pointay]]


def calculate_oversized_boundingbox(rectangle):
    a = calc_point(rectangle[0], rectangle[3], rectangle[1], 1)
    b = calc_point(rectangle[1], rectangle[0], rectangle[2], 1)
    c = calc_point(rectangle[2], rectangle[1], rectangle[3], 1)
    d = calc_point(rectangle[3], rectangle[2], rectangle[0], 1)    
    area = calc_area(rectangle)
    
    # return [[np.array(a),False,area,(0,0,0)],
    #         [np.array(b),False,area,(0,0,0)],
    #         [np.array(c),False,area,(0,0,0)],
    #         [np.array(d),False,area,(0,0,0)]]
    return Trapzezoid(np.array([a,b,c,d]),False,area,(0,0,0))


def collect_neighbours(center, candidates, color):
    bounding_box = calculate_oversized_boundingbox(center.points)
    
    if not center.is_center:
        center.is_center=True
        center.color=color
        
        for neighbour in candidates:
            is_intersecting = intersetcs(bounding_box, neighbour)
            
            if is_intersecting and neighbour.area!=0 and 0.95 <= center.area/neighbour.area <= 1.05:
                collect_neighbours(neighbour, candidates, color)
                
    return bounding_box
