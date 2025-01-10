import json
import os

import cv2 as cv
import numpy as np

import DirNav as DN
import ReturningValues as RV


def evalResults(iou:float) -> (list[str],list[str],list[str],list[str]): 
    amountLabels = 0
    resultDirectory = "../result"
    resultPaths = DN.getFileList(resultDirectory, "json")
    annotationDirectory = "../annotation"
    
    truePositive = []
    trueNegative = []
    falsePositive = []
    falseNegative = []
    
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

        #amountBoundingBoxes = resultDic.get("amountBoundingBoxes",0)
        results = [RV.Result(**result) for result in resultDict.get("results",[])]
        amountLabels += len(labels)

        for result in results:
            for label in labels:
                intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
                labelArea = cv.contourArea(label)
                resultBBArea = cv.contourArea(np.array(result.resultBB))
                unionArea = labelArea + resultBBArea - intersectionArea
                
                if iou <= intersectionArea / unionArea:
                    truePositive.append((relResPath, label, result.resultBB))
                    break
                elif 0 < intersectionArea / unionArea < iou:
                    falseNegative.append((relResPath, label, result.resultBB))
                    break
            else:
                falsePositive.append((relResPath, [], result.resultBB))                 

    return (truePositive, trueNegative, falsePositive, falseNegative)


for iou in [0.2,0.5,0.75,0.9,0.95]:
    print(f"IOU - {iou}")
    truePositive, trueNegative, falsePositive, falseNegative = evalResults(iou)
    print(f"TP: {len(truePositive)}")
    print(f"FP: {len(falsePositive)}")
    print(f"FN: {len(falseNegative)}")
    precision = len(truePositive)/(len(truePositive)+len(trueNegative)+len(falsePositive))
    print(f"Precision: {precision}")
    recall = len(truePositive)/(len(truePositive)+len(falsePositive))
    print(f"Recall: {recall}")
    f1 = 2/(1/precision+1/recall)
    print(f"F1: {f1}")


