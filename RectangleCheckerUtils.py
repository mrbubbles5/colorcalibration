#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep  7 09:48:37 2024

@author: Justus Eggert
"""

import math 
import numpy as np
import cv2 as cv

class Trapezoid:
    def __init__(self, points, is_start, area, color, neighbours):
        self.points = points
        self.is_start = is_start
        self.is_center_member = False
        self.area = area
        self.color = color
        self.neighbours = neighbours        
        self.bounding_box = None
        self.member_set = None
        self.neighbour_value = 0
        self.center = math.floor(0.25 * (points[0]+points[1]+points[2]+points[3])) 
  

class Member_Set:
    def __init__(self):
        self.edges = []
        self.center_members = []
        self.amount = 0
        self.members = []
        
    def add_member(self,member):
        self.members.append(member)
        self.amount += 1
    
    def add_edge(self,member):
        self.edges.append(member)
    
    def categorize_members(self):
        for member in self.members:
            if member in self.edges:
                continue

            neighbour_count = len(member.neighbours) 
            if neighbour_count > 5:
                self.center_members.append(member)
                member.color = (255,255,255)
                continue

            neighbour_value = 0
            for neighbour in member.neighbours:
                neighbour_value += len(neighbour.neighbours)    
            
            member.neighbour_value = neighbour_value

            if 34 < member.neighbour_value <56:
                member.color = (255,255,255)
                member.is_center_memeber = True
                self.center_members.append(member)

            elif member.neighbour_value <= 34:
                member.color = (0,255,0)
                self.edges.append(member)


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
    
    if pointax < 0:
        pointax=0
    if pointay < 0:
        pointay=0

    return [[math.floor(pointax),math.floor(pointay)]]


def calculate_oversized_boundingbox(rectangle):
    a = calc_point(rectangle[0], rectangle[3], rectangle[1], 1.25)
    b = calc_point(rectangle[1], rectangle[0], rectangle[2], 1.25)
    c = calc_point(rectangle[2], rectangle[1], rectangle[3], 1.25)
    d = calc_point(rectangle[3], rectangle[2], rectangle[0], 1.25)    
    area = calc_area(rectangle)
    
    # return [[np.array(a),False,area,(0,0,0)],
    #         [np.array(b),False,area,(0,0,0)],
    #         [np.array(c),False,area,(0,0,0)],
    #         [np.array(d),False,area,(0,0,0)]]
    return Trapezoid(np.array([a,b,c,d]),False,area,(0,0,0),[])


def collect_neighbours(center, candidates, color):
    bounding_box = calculate_oversized_boundingbox(center.points)
    center.bounding_box = bounding_box 

    if not center.is_start:
        center.is_start=True
        center.color=color
        
        for neighbour in candidates:

            if neighbour == center:
                continue
            is_intersecting = intersetcs(bounding_box, neighbour)

            if is_intersecting and neighbour.area!=0 and 0.95 <= center.area/neighbour.area <= 1.05:
                
                if not (neighbour in center.neighbours):
                    center.neighbours.append(neighbour)
                if not (center in neighbour.neighbours):
                    neighbour.neighbours.append(center)
                if not (neighbour in center.member_set.members):
                    center.member_set.add_member(neighbour)
                    neighbour.member_set = center.member_set 
                collect_neighbours(neighbour, candidates, color)
                
    return bounding_box


def organize_neighbours(rectangle):
    # TODO: Errormessage if rectangle.neighbours >8

    center = rectangle.points[0]
    coordl = rectangle.points[-1]
    coordr = rectangle.points[1]    
    deltal = (abs(coordl[0][0]-center[0][0]),
              abs(coordl[0][1]-center[0][1]))
    deltar = (abs(coordr[0][0]-center[0][0]),
              abs(coordr[0][1]-center[0][1]))
    
    x_delta_r = 1.25 * get_delta(center[0][0], coordr[0][0], deltar[0])
    x_delta_l = 1.25 * get_delta(center[0][0], coordl[0][0], deltal[0])
    y_delta_r = 1.25 * get_delta(center[0][1], coordr[0][1], deltar[1])
    y_delta_l = 1.25 * get_delta(center[0][1], coordl[0][1], deltal[1])        
    
    organized_neighbours = [
    None, None, None,
    None,       None,
    None, None, None]

    return organized_neighbours

def propagate_trapezoid(center, direction):
	x_size = math.abs(center.points[0][0]-center.points[1][0])
	y_size = math.abs(center.points[0][1]-center.points[-1][1])
	edge_sizes = (x_size,y_size)
    
    #if len(center.neighbours)!=8:
    #    for i in range(0,9):
    #        for member in center.env.members:

        


