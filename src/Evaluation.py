import json
import os

import cv2 as cv
import numpy as np

import DirNav as DN
import ReturningValues as RV



def evalPrecision(relResPath, iou:float, truePositive:list, falsePositive:list, labels:list, results:list): 
    for label in labels:
        for result in results:
            intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
            labelArea = cv.contourArea(label)
            resultBBArea = cv.contourArea(np.array(result.resultBB))
            unionArea = labelArea + resultBBArea - intersectionArea
            
            if iou <= intersectionArea / unionArea:
                truePositive.append((relResPath, label, result.resultBB))
            elif 0 < intersectionArea / unionArea < iou:
                falsePositive.append((relResPath, label, result.resultBB))            


def evalRecall(relResPath, iou:float, truePositive:list, falseNegative:list, labels:list, results:list):
    for result in results:
        for label in labels:
            intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
            labelArea = cv.contourArea(label)
            resultBBArea = cv.contourArea(np.array(result.resultBB))
            unionArea = labelArea + resultBBArea - intersectionArea
            
            if iou <= intersectionArea / unionArea:
                truePositive.append((relResPath, label, result.resultBB))
                break
        else: 
            falseNegative.append((relResPath, label, result.resultBB))


def evalResults(iou:float) -> (list[str],list[str],list[str],list[str]): 
    amountLabels = 0
    resultDirectory = "../result"
    resultPaths = DN.getFileList(resultDirectory, "json")
    annotationDirectory = "../annotation"
    
    truePositivePrecision = []
    falsePositivePrecision = []
    truePositiveRecall = []
    falseNegativeRecall = []
    
    for resultPath, resultName in resultPaths:
        relResPath = os.path.join(resultDirectory, resultPath, resultName)
        resultJsonString = open(relResPath)
        resultDict = json.load(resultJsonString)
        
        if DN.fileExists(os.path.join(annotationDirectory, resultPath), resultName):
            relAnnPath = os.path.join(annotationDirectory, resultPath, resultName)
            annotationJsonString = open(relAnnPath)
            annotationDict = json.load(annotationJsonString)
            shapes = annotationDict.get("shapes", [])
            labels = np.array([[[int(x),int(y)] for x,y in shape.get("points",[])] for shape in shapes])
        else:
            labels = []

        results = [RV.Result(**result) for result in resultDict.get("results",[])]
        amountOldTPP = len(truePositivePrecision)
        amountOldFPP = len(falsePositivePrecision)

        
        evalPrecision(relResPath, iou, truePositivePrecision, falsePositivePrecision, labels, results)
        evalRecall(relResPath, iou, truePositiveRecall, falseNegativeRecall, labels, results)
        
        amountOldTPP = len(truePositivePrecision) - amountOldTPP
        amountOldFPP = len(falsePositivePrecision) - amountOldFPP
        
        if len(labels)< amountOldTPP + amountOldFPP:
            print(f"Precision: Found more TP and FP that labels in {resultJsonString}")

    return (truePositivePrecision, falsePositivePrecision, truePositiveRecall, falseNegativeRecall)


for iou in [0.2,0.5,0.75,0.9,0.95]:
    print(f"IOU - {iou}")
    truePositivePrecision, falsePositivePrecision, truePositiveRecall, falseNegativeRecall = evalResults(iou)
    precision = len(truePositivePrecision) / (len(truePositivePrecision) + len(falsePositivePrecision))
    print(f"Precision: {precision}")
    recall = len(truePositiveRecall) / (len(truePositiveRecall) + len(falseNegativeRecall))
    print(f"Recall: {recall}")
    




#    truePositive, _, falsePositive, falseNegative = evalResults(iou)
#    print(f"TP: {len(truePositive)}")
#    print(f"FP: {len(falsePositive)}")
#    print(f"FN: {len(falseNegative)}")
#    precision = len(truePositive)/(len(truePositive)+len(falseNegative)+len(falsePositive))
#    print(f"Precision: {precision}")
#    recall = len(truePositive)/(len(truePositive)+len(falsePositive))
#    print(f"Recall: {recall}")
#    f1 = 2/(1/precision+1/recall)
#    print(f"F1: {f1}")


