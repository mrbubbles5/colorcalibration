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
        hittedResult = []

        for result in results:
            intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
            labelArea = cv.contourArea(label)
            resultBBArea = cv.contourArea(np.array(result.resultBB))
            unionArea = labelArea + resultBBArea - intersectionArea
            
            if intersectionArea>0:
                hittedResult.append((intersectionArea/unionArea, (relResPath, label, result.resultBB)))
#            if iou <= intersectionArea / unionArea:
#                if isHit:
#                    print("Ground truth already hit")
#
#                truePositive.append((relResPath, label, result.resultBB))
#                isHit = True
#            elif 0 < intersectionArea / unionArea < iou:
#                if isHit:
#                    print("Ground truth already hit")
#                
#                falsePositive.append((relResPath, label, result.resultBB))            
#                isHit = True
        if len(hittedResult)>1:
            print(f"Ground truth hitted {len(hittedResult)} times")

        if len(hittedResult)>0:
            maxIOU = -1
            maxResult = None

            for (resIou, result) in hittedResult:
                if resIou>maxIOU:
                    maxIOU = resIou
                    maxResult = result
            
            if iou <= maxIOU:
                truePositive.append(maxResult)
            elif 0 < maxIOU < iou:
                falsePositive.append(maxResult)
        else:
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


def evalResultDir(collection: dir ,resultDir:str, thresholds:list[int]):
    lView = {}
    rView = {}
    tps = []
    fps = []
    fns = []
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
        tps.append(len(truePositivePrecision))
        fps.append(len(falsePositivePrecision))
        fns.append(len(falseNegativePrecision))

    collection["TP"]=tps
    collection["FP"]=fps
    collection["FN"]=fns

    return (precisions, recalls)


# Function to evaluate results and compute F1-score
def evaluate_results(thresholds, param_list, param_name, filename):
    precisions = []
    recalls = []
    results = {}

    # Loop through each parameter and get precision-recall values
    for value in param_list:
        result = {}
        result['IOU'] = thresholds 
        result_dir = f"../result{param_name}{value}"
        precision, recall = evalResultDir(result, result_dir, thresholds)
        #precisions.append(precision)
        #recalls.append(recall)

        # Compute F1-score for each threshold
        f1 = [2 * (p * r) / (p + r) if (p + r) > 0 else 0 for p, r in zip(precision, recall)]
        #f1_scores.append(f1)
        
        result['P'] = precision 
        result['R'] = recall 
        result['F1'] = f1

        results[value] = result

    return results

def visualizeResults(results:dir, param_name, file_name):
    # Create subplots for Precision, Recall and F1
    fig, ax = plt.subplots(1, 2, figsize=(12, 6))
    fig_f1, ax_f1 = plt.subplots(figsize=(7, 6))

    # Plot Precision
    for i, value in enumerate(results):
        thresholds = results['IOU']
        precisions = results['P']
        recalls = results['R']
        f1_scores = results['F1']
        ax[0].plot(thresholds, precisions, marker='o', linestyle='-', label=f"{param_name}={value}")
        ax[1].plot(thresholds, recalls, marker='s', linestyle='--', label=f"{param_name}={value}")
        ax_f1.plot(thresholds, f1_scores, marker='D', linestyle='-', label=f"{param_name}={value}")
    ax[0].set_xlabel("IOU")
    ax[0].set_ylabel("Precision")
    ax[0].set_title(f"Precision over IOU ({param_name})")
    ax[0].legend(loc="lower left")
    ax[0].grid(True)
    ax[1].set_xlabel("IOU")
    ax[1].set_ylabel("Recall")
    ax[1].set_title(f"Recall over IOU ({param_name})")
    ax[1].legend(loc="lower left")
    ax[1].grid(True)

    # Save figure
    plt.tight_layout()
    plt.savefig(f"{filename}.png", dpi=300)
    plt.show()

    # F1-Score Figure
    ax_f1.set_xlabel("IOU")
    ax_f1.set_ylabel("F1 Score")
    ax_f1.set_title(f"F1 Score over IOU ({param_name})")
    ax_f1.legend(loc="lower left")
    ax_f1.grid(True)

    # Save F1-score figure
    plt.savefig(f"{filename}_F1.png", dpi=300)
    plt.show()


# Define thresholds
thresholds = [0.2, 0.5, 0.75, 0.9, 0.95]

# Define parameter sets
block_sizes = [3, 7, 11, 15, 17, 21, 25, 29]
threshold_constants = [1, 2, 3, 5, 6, 7, 8, 10]
sigma_colors = [10, 30, 50, 70, 100, 120, 140, 160]
sigma_spaces = [10, 30, 50, 70, 100, 120, 140, 160]

# Run evaluations for all parameter types
resultsBlockSize = evaluate_results(thresholds, block_sizes, "BlockSize", "BlockSizeComparison")
resultsTConstant = evaluate_results(thresholds, threshold_constants, "ThresholdConstant", "ThresholdConstantComparison")
resultsSigmaColor = evaluate_results(thresholds, sigma_colors, "SigmaColor", "SigmaColorComparison")
resultsSigmaSpace = evaluate_results(thresholds, sigma_spaces, "SigmaSpace", "SigmaSpaceComparison")

jsonBlockSize = json.dumps(resultsBlockSize,indent=4)
jsonTConstant = json.dumps(resultsTConstant,indent=4)
jsonSigmaSpace = json.dumps(resultsSigmaSpace,indent=4)
jsonSigmaColor = json.dumps(resultsSigmaColor,indent=4)
fileBlockSize = open("../BlockSize.json","w") 
fileTConstant = open("../TConstant.json","w") 
fileSigmaSpace = open("../SigmaSpace.json","w")
fileSigmaColor = open("../SigmaColor.json","w")
fileBlockSize.write(jsonBlockSize) 
fileTConstant.write(jsonTConstant)
fileSigmaSpace.write(jsonSigmaSpace)
fileSigmaColor.write(jsonSigmaColor)

visualizeResults(resultsBlockSize, "BlockSize", "BlockSizeComparison")
visualizeResults(resultsTConstant, "ThresholdConstant", "ThresholdConstantComparison")
visualizeResults(resultsSigmaColor, "SigmaColor", "SigmaColorComparison")
visualizeResults(resultsSigmaSpace, "SigmaSpace", "SigmaSpaceComparison")

#thresholds = [0.2,0.5,0.75,0.9,0.95]
#
#resultBlockSize3 = "../resultBlockSize3"
#resultBlockSize7 = "../resultBlockSize7"
#resultBlockSize11 = "../resultBlockSize11"
#resultBlockSize15 = "../resultBlockSize15"
#resultBlockSize17 = "../resultBlockSize17"
#resultBlockSize21 = "../resultBlockSize21"
#resultBlockSize25 = "../resultBlockSize25"
#resultBlockSize29 = "../resultBlockSize29"
#
#rBS3_Precisions, rBS3_Recalls = evalResultDir(resultBlockSize3, thresholds)
#rBS7_Precisions, rBS7_Recalls = evalResultDir(resultBlockSize7, thresholds)
#rBS11_Precisions, rBS11_Recalls = evalResultDir(resultBlockSize11, thresholds)
#rBS15_Precisions, rBS15_Recalls = evalResultDir(resultBlockSize15, thresholds)
#rBS17_Precisions, rBS17_Recalls = evalResultDir(resultBlockSize17, thresholds)
#rBS21_Precisions, rBS21_Recalls = evalResultDir(resultBlockSize21, thresholds)
#rBS25_Precisions, rBS25_Recalls = evalResultDir(resultBlockSize25, thresholds)
#rBS29_Precisions, rBS29_Recalls = evalResultDir(resultBlockSize29, thresholds)
#
#
#figBS, axBS = plt.subplots(figsize=(6,6))
#axBS.plot(thresholds,rBS3_Precisions, '-o', label="Blocksize=3")
#axBS.plot(thresholds,rBS7_Precisions, '-o', label="Blocksize=7")
#axBS.plot(thresholds,rBS11_Precisions, '-o', label="Blocksize=11")
#axBS.plot(thresholds,rBS15_Precisions, '-o', label="Blocksize=15")
#axBS.plot(thresholds,rBS17_Precisions, '-o', label="Blocksize=17")
#axBS.plot(thresholds,rBS21_Precisions, '-o', label="Blocksize=21")
#axBS.plot(thresholds,rBS25_Precisions, '-o', label="Blocksize=25")
#axBS.plot(thresholds,rBS29_Precisions, '-o', label="Blocksize=29")
#
#figBS.savefig("BlockSizeComparison.png")
#
#
#resultThresholdConstant1 = "../resultThresholdConstant1"
#resultThresholdConstant2 = "../resultThresholdConstant2"
#resultThresholdConstant3 = "../resultThresholdConstant3"
#resultThresholdConstant5 = "../resultThresholdConstant5"
#resultThresholdConstant6 = "../resultThresholdConstant6"
#resultThresholdConstant7 = "../resultThresholdConstant7"
#resultThresholdConstant8 = "../resultThresholdConstant8"
#resultThresholdConstant10 = "../resultThresholdConstant10"
#
#rTC1_Precisions, rTC1_Recalls = evalResultDir(resultThresholdConstant1, thresholds)
#rTC2_Precisions, rTC2_Recalls = evalResultDir(resultThresholdConstant2, thresholds)
#rTC3_Precisions, rTC3_Recalls = evalResultDir(resultThresholdConstant3, thresholds)
#rTC5_Precisions, rTC5_Recalls = evalResultDir(resultThresholdConstant5, thresholds)
#rTC6_Precisions, rTC6_Recalls = evalResultDir(resultThresholdConstant6, thresholds)
#rTC7_Precisions, rTC7_Recalls = evalResultDir(resultThresholdConstant7, thresholds)
#rTC8_Precisions, rTC8_Recalls = evalResultDir(resultThresholdConstant8, thresholds)
#rTC10_Precisions, rTC10_Recalls = evalResultDir(resultThresholdConstant10, thresholds)
#
#figTC, axTC = plt.subplots(figsize=(6,6))
#axTC.plot(thresholds,rTC1_Precisions, '-o', label="ThresholdConstant=1")
#axTC.plot(thresholds,rTC2_Precisions, '-o', label="ThresholdConstant=2")
#axTC.plot(thresholds,rTC3_Precisions, '-o', label="ThresholdConstant=3")
#axTC.plot(thresholds,rTC5_Precisions, '-o', label="ThresholdConstant=5")
#axTC.plot(thresholds,rTC6_Precisions, '-o', label="ThresholdConstant=6")
#axTC.plot(thresholds,rTC7_Precisions, '-o', label="ThresholdConstant=7")
#axTC.plot(thresholds,rTC8_Precisions, '-o', label="ThresholdConstant=8")
#axTC.plot(thresholds,rTC10_Precisions, '-o', label="ThresholdConstant=10")
#
#figSC.savefig("ThresholdConstantComparison.png")
#
#
#resultSigmaColor10 = "../resultSigmaColor10"
#resultSigmaColor30 = "../resultSigmaColor30"
#resultSigmaColor50 = "../resultSigmaColor50"
#resultSigmaColor70 = "../resultSigmaColor70"
#resultSigmaColor100 = "../resultSigmaColor100"
#resultSigmaColor120 = "../resultSigmaColor120"
#resultSigmaColor140 = "../resultSigmaColor140"
#resultSigmaColor160 = "../resultSigmaColor160"
#
#rSC10_Precisions, rSC10_Recalls = evalResultDir(resultSigmaColor10, thresholds)
#rSC30_Precisions, rSC30_Recalls = evalResultDir(resultSigmaColor30, thresholds)
#rSC50_Precisions, rSC50_Recalls = evalResultDir(resultSigmaColor50, thresholds)
#rSC70_Precisions, rSC70_Recalls = evalResultDir(resultSigmaColor70, thresholds)
#rSC100_Precisions, rSC100_Recalls = evalResultDir(resultSigmaColor100, thresholds)
#rSC120_Precisions, rSC120_Recalls = evalResultDir(resultSigmaColor120, thresholds)
#rSC140_Precisions, rSC140_Recalls = evalResultDir(resultSigmaColor140, thresholds)
#rSC160_Precisions, rSC160_Recalls = evalResultDir(resultSigmaColor160, thresholds)
#
#figSC, axSC = plt.subplots(figsize=(6,6))
#axSC.plot(thresholds,rSC10_Precisions, '-o', label="SigmaColor=10")
#axSC.plot(thresholds,rSC30_Precisions, '-o', label="SigmaColor=30")
#axSC.plot(thresholds,rSC50_Precisions, '-o', label="SigmaColor=50")
#axSC.plot(thresholds,rSC70_Precisions, '-o', label="SigmaColor=70")
#axSC.plot(thresholds,rSC100_Precisions, '-o', label="SigmaColor=100")
#axSC.plot(thresholds,rSC120_Precisions, '-o', label="SigmaColor=120")
#axSC.plot(thresholds,rSC140_Precisions, '-o', label="SigmaColor=140")
#axSC.plot(thresholds,rSC160_Precisions, '-o', label="SigmaColor=160")
#
#figSC.savefig("SigmaColorComparison.png")
#
#
#resultSigmaSpace10 = "../resultSigmaSpace10"
#resultSigmaSpace30 = "../resultSigmaSpace30"
#resultSigmaSpace50 = "../resultSigmaSpace50"
#resultSigmaSpace70 = "../resultSigmaSpace70"
#resultSigmaSpace100 = "../resultSigmaSpace100"
#resultSigmaSpace120 = "../resultSigmaSpace120"
#resultSigmaSpace140 = "../resultSigmaSpace140"
#resultSigmaSpace160 = "../resultSigmaSpace160"
#
#rSS10_Precisions, rSS10_Recalls = evalResultDir(resultSigmaSpace10, thresholds)
#rSS30_Precisions, rSS30_Recalls = evalResultDir(resultSigmaSpace30, thresholds)
#rSS50_Precisions, rSS50_Recalls = evalResultDir(resultSigmaSpace50, thresholds)
#rSS70_Precisions, rSS70_Recalls = evalResultDir(resultSigmaSpace70, thresholds)
#rSS100_Precisions, rSS100_Recalls = evalResultDir(resultSigmaSpace100, thresholds)
#rSS120_Precisions, rSS120_Recalls = evalResultDir(resultSigmaSpace120, thresholds)
#rSS140_Precisions, rSS140_Recalls = evalResultDir(resultSigmaSpace140, thresholds)
#rSS160_Precisions, rSS160_Recalls = evalResultDir(resultSigmaSpace160, thresholds)
#
#figSS, axSS = plt.subplots(figsize=(6,6))
#axSS.plot(thresholds,rSS10_Precisions, '-o', label="SigmaSpace=10")
#axSS.plot(thresholds,rSS30_Precisions, '-o', label="SigmaSpace=30")
#axSS.plot(thresholds,rSS50_Precisions, '-o', label="SigmaSpace=50")
#axSS.plot(thresholds,rSS70_Precisions, '-o', label="SigmaSpace=70")
#axSS.plot(thresholds,rSS100_Precisions, '-o', label="SigmaSpace=100")
#axSS.plot(thresholds,rSS120_Precisions, '-o', label="SigmaSpace=120")
#axSS.plot(thresholds,rSS140_Precisions, '-o', label="SigmaSpace=140")
#axSS.plot(thresholds,rSS160_Precisions, '-o', label="SigmaSpace=160")
#
#figSS.savefig("SigmaSpaceComparison.png")
#
#
#
#
#
#
#
#
#
#
#
#
#
#
##    truePositive, _, falsePositive, falseNegative = evalResults(iou)
##    print(f"TP: {len(truePositive)}")
##    print(f"FP: {len(falsePositive)}")
##    print(f"FN: {len(falseNegative)}")
##    precision = len(truePositive)/(len(truePositive)+len(falseNegative)+len(falsePositive))
##    print(f"Precision: {precision}")
##    recall = len(truePositive)/(len(truePositive)+len(falsePositive))
##    print(f"Recall: {recall}")
##    f1 = 2/(1/precision+1/recall)
##    print(f"F1: {f1}")
#
#
