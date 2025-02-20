import json
import os

import cv2 as cv
import matplotlib.pyplot as plt
import numpy as np

import DirNav as DN
import ReturningValues as RV



def evalPrecision(relResPath, iou:float, truePositive:list, falsePositive:list, falseNegative:list, labels:list, results:list): 
    for label in labels:
        isHit = False

        for result in results:
            intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
            labelArea = cv.contourArea(label)
            resultBBArea = cv.contourArea(np.array(result.resultBB))
            unionArea = labelArea + resultBBArea - intersectionArea
            
            if iou <= intersectionArea / unionArea:
                if isHit:
                    print("Ground truth already hit")

                truePositive.append((relResPath, label, result.resultBB))
                isHit = True
            elif 0 < intersectionArea / unionArea < iou:
                if isHit:
                    print("Ground truth already hit")
                
                falsePositive.append((relResPath, label, result.resultBB))            
                isHit = True

        if not isHit:
            falseNegative.append((relResPath, label, np.array([])))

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


def evalResults(iou:float, resultDirectory:str) -> (list[str],list[str],list[str],list[str]): 
    amountLabels = 0
    resultPaths = DN.getFileList(resultDirectory, "json")
    annotationDirectory = "../annotation"
    
    truePositivePrecision = []
    falsePositivePrecision = []
    falseNegativePrecision = []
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

        
        evalPrecision(relResPath, iou, truePositivePrecision, falsePositivePrecision, falseNegativePrecision, labels, results)
        #evalRecall(relResPath, iou, truePositiveRecall, falseNegativeRecall, labels, results)
        
        amountOldTPP = len(truePositivePrecision) - amountOldTPP
        amountOldFPP = len(falsePositivePrecision) - amountOldFPP
        
        if len(labels)< amountOldTPP + amountOldFPP:
            print(f"Precision: Found more TP and FP that labels in {resultJsonString}")

    return (truePositivePrecision, falsePositivePrecision, falseNegativePrecision)#, truePositiveRecall, falseNegativeRecall)


def evalResultDir(resultDir:str, thresholds:list[int]):
    lView = {}
    rView = {}
    precisions = []
    recalls = []

    for iou in thresholds:
        print(f"IOU - {iou}")
        #truePositivePrecision, falsePositivePrecision, falseNegativePrecision, truePositiveRecall, falseNegativeRecall = evalResults(iou, resultDir)
        truePositivePrecision, falsePositivePrecision, falseNegativePrecision = evalResults(iou, resultDir)
        
        lView[iou] = [truePositivePrecision, falsePositivePrecision, falseNegativePrecision]
        #rView[iou] = [truePositiveRecall, falseNegativeRecall]
    
        precision = len(truePositivePrecision) / (len(truePositivePrecision) + len(falsePositivePrecision))
        print(f"Precision: {precision}")
        recall = len(truePositivePrecision) / (len(truePositivePrecision) + len(falseNegativePrecision))
        print(f"Recall: {recall}")
        precisions.append(precision)
        recalls.append(recall)

    return (precisions, recalls)
        #recall = len(truePositiveRecall) / (len(truePositiveRecall) + len(falseNegativeRecall))
        #print(f"Recall result view: {recall}")
        

thresholds = [0.2,0.5,0.75,0.9,0.95]

resultBlockSize3 = "../resultBlockSize3"
resultBlockSize7 = "../resultBlockSize7"
resultBlockSize11 = "../resultBlockSize11"
resultBlockSize15 = "../resultBlockSize15"
resultBlockSize17 = "../resultBlockSize17"
resultBlockSize21 = "../resultBlockSize21"
resultBlockSize25 = "../resultBlockSize25"
resultBlockSize29 = "../resultBlockSize29"

rBS3_Precisions, rBS3_Recalls = evalResultDir(resultBlockSize3, thresholds)
rBS7_Precisions, rBS7_Recalls = evalResultDir(resultBlockSize7, thresholds)
rBS11_Precisions, rBS11_Recalls = evalResultDir(resultBlockSize11, thresholds)
rBS15_Precisions, rBS15_Recalls = evalResultDir(resultBlockSize15, thresholds)
rBS17_Precisions, rBS17_Recalls = evalResultDir(resultBlockSize17, thresholds)
rBS21_Precisions, rBS21_Recalls = evalResultDir(resultBlockSize21, thresholds)
rBS25_Precisions, rBS25_Recalls = evalResultDir(resultBlockSize25, thresholds)
rBS29_Precisions, rBS29_Recalls = evalResultDir(resultBlockSize29, thresholds)


fig, ax = plt.subplots(figsize=(6,6))
ax.plot(thresholds,rBS3_Precisions, '-o', label="Blocksize=3")
ax.plot(thresholds,rBS7_Precisions, '-o', label="Blocksize=7")
ax.plot(thresholds,rBS11_Precisions, '-o', label="Blocksize=11")
ax.plot(thresholds,rBS15_Precisions, '-o', label="Blocksize=15")
ax.plot(thresholds,rBS17_Precisions, '-o', label="Blocksize=17")
ax.plot(thresholds,rBS21_Precisions, '-o', label="Blocksize=21")
ax.plot(thresholds,rBS25_Precisions, '-o', label="Blocksize=25")
ax.plot(thresholds,rBS29_Precisions, '-o', label="Blocksize=29")

plt.savefig("BlockSizeComparison.png")



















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


