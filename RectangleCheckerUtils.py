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
        self.center = [[
            math.floor(0.25 * (points[0][0][0]+points[1][0][0]+points[2][0][0]+points[3][0][0])), 
            math.floor(0.25 * (points[0][0][1]+points[1][0][1]+points[2][0][1]+points[3][0][1]))]] 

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


def includes_point(current, point):
    f = 0      
    points_len = len(current.points)
    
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

    
def calc_area(trapezoid):
    return abs(0.5 * (
        (trapezoid[0][0][0]*trapezoid[1][0][1]-trapezoid[0][0][1]*trapezoid[1][0][0])
        +(trapezoid[1][0][0]*trapezoid[2][0][1]-trapezoid[1][0][1]*trapezoid[2][0][0])
        +(trapezoid[2][0][0]*trapezoid[3][0][1]-trapezoid[2][0][1]*trapezoid[3][0][0])
        +(trapezoid[3][0][0]*trapezoid[0][0][1]-trapezoid[3][0][1]*trapezoid[0][0][0])))
  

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


def calculate_oversized_boundingbox(trapezoid):
    a = calc_point(trapezoid[0], trapezoid[3], trapezoid[1], 1.25)
    b = calc_point(trapezoid[1], trapezoid[0], trapezoid[2], 1.25)
    c = calc_point(trapezoid[2], trapezoid[1], trapezoid[3], 1.25)
    d = calc_point(trapezoid[3], trapezoid[2], trapezoid[0], 1.25)    
    area = calc_area(trapezoid)
    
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


def project_point (trapezoid_point, deltal, deltar, scale):
    point = [[0,0]]
    for i in range(0,2):
        point[0][i] += math.floor(trapezoid_point[0][i] + scale * deltal[i] + scale * deltar[i])

    return point


def project_trapezoid(trapezoid, scale):
    center = trapezoid.points[0]
    coordl = trapezoid.points[-1]
    coordr = trapezoid.points[1]    
    deltal = (abs(coordl[0][0]-center[0][0]),
              abs(coordl[0][1]-center[0][1]))
    deltar = (abs(coordr[0][0]-center[0][0]),
              abs(coordr[0][1]-center[0][1]))
    
    for i,neighbour in enumerate(trapezoid.neighbours):
        if neighbour==None:
            projection = []
            if i == 0:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    (-1*deltal[0],-1*deltal[1]),    (-1*deltar[0],-1*deltar[1]),    1.25))
            elif i == 1:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    (-1*deltal[0],-1*deltal[1]),    (0,0),         1.25))
            elif i == 2:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    (-1*deltal[0],-1*deltal[1]),    deltar,    1.25)
                        )
            elif i == 3:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    (0,0),         (-1*deltar[0],-1*deltar[1]),    1.25)
                        )
            elif i == 4:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    (0,0),         deltar,    1.25)
                        )
            elif i == 5:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    deltal,    (-1*deltar[0],-1*deltar[1]),    1.25)
                        )
            elif i == 6:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    deltal,    (0,0),          1.25)
                        )
            elif i == 7:
                for point in trapezoid.points:
                    projection.append(
                        project_point(point,    deltal,    deltar,    1.25)
                        )
                    
            new_member = Trapezoid(np.array(projection), False, 0, trapezoid.color, [])
            new_member.member_set = trapezoid.member_set
            trapezoid.member_set.add_member(new_member)
            trapezoid.neighbours[i]=new_member
        
    for member in trapezoid.member_set.members:
        if not(new_member==member):
            if intersetcs(new_member, member):
                new_member.neighbours.append(member)
                member.neighbours.append(new_member)

def organize_neighbours(trapezoid):
    # TODO: Errormessage if trapezoid.neighbours >8

    center = trapezoid.points[0]
    coordl = trapezoid.points[-1]
    coordr = trapezoid.points[1]    
    deltal = (abs(coordl[0][0]-center[0][0]),
              abs(coordl[0][1]-center[0][1]))
    deltar = (abs(coordr[0][0]-center[0][0]),
              abs(coordr[0][1]-center[0][1]))     
    organized_neighbours = [
    None, None, None,
    None,       None,
    None, None, None]

    for i in range(0,7):
        intersects = False
        current_neighbour = None

        if i == 0:
            point = project_point(trapezoid.center,    (-1*deltal[0],-1*deltal[1]),    (-1*deltar[0],-1*deltar[1]),    1.25)
        elif i == 1:
            point = project_point(trapezoid.center,    (-1*deltal[0],-1*deltal[1]),    (0,0),         1.25)
        elif i == 2:
            point = project_point(trapezoid.center,    (-1*deltal[0],-1*deltal[1]),    deltar,    1.25)
        elif i == 3:
            point = project_point(trapezoid.center,    (0,0),         (-1*deltar[0],-1*deltar[1]),    1.25)
        elif i == 4:
            point = project_point(trapezoid.center,    (0,0),         deltar,    1.25)
        elif i == 5:
            point = project_point(trapezoid.center,    deltal,    (-1*deltar[0],-1*deltar[1]),    1.25)
        elif i == 6:
            point = project_point(trapezoid.center,    deltal,    (0,0),          1.25)
        elif i == 7:
            point = project_point(trapezoid.center,    deltal,    deltar,    1.25)
        
#TODO: throw some error message
        for neighbour in trapezoid.neighbours:
            intersects = includes_point(neighbour,point)          
            current_neighbour = neighbour
            break

        if intersects:
            organized_neighbours[i] = current_neighbour
    return organized_neighbours





def propagate_trapezoid(center, direction):
	x_size = math.abs(center.points[0][0]-center.points[1][0])
	y_size = math.abs(center.points[0][1]-center.points[-1][1])
	edge_sizes = (x_size,y_size)
    
    #if len(center.neighbours)!=8:
    #    for i in range(0,9):
    #        for member in center.env.members:

        


