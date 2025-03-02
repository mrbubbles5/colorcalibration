import json
import os

import cv2 as cv
import matplotlib.pyplot as plt
import numpy as np

import DirNav as DN
import ReturningValues as RV



def evalPrecision(relResPath, iou:float, truePositive:list, falsePositive:list, falseNegative:list, labels:list, results:list): 
    """
    Evaluate TP, FP and FN

    Args:
        relResPath (str): Path of the result file
        iou (float): current iou threshold
        truePositive (list): list of true positives
        falsePositive (list): list of false positives
        falseNegative (list): list of false negatives
    """

    for label in labels:
        isHit = False
        hittedResult = []

        for result in results:
            intersectionArea, intersectionPoints = cv.intersectConvexConvex(label, np.array(result.resultBB))
            labelArea = cv.contourArea(label)
            resultBBArea = cv.contourArea(np.array(result.resultBB))
            unionArea = labelArea + resultBBArea - intersectionArea
            
            if intersectionArea>0:
                hittedResult.append((intersectionArea/unionArea, (relResPath, label, result.resultBB, result.amountInnerBoxes)))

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


def evalResults(iou:float, resultDirectory:str) -> (list[str],list[str],list[str],list[str]): 
    """
    Evaluate all results

    Args:
        iou (float): current iou threshold
        resultsDirectory (str): result directory
    Returns:
        A tuple of lists of TP,FP,FN
    """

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
        
        amountOldTPP = len(truePositivePrecision) - amountOldTPP
        amountOldFPP = len(falsePositivePrecision) - amountOldFPP
        
        if len(labels)< amountOldTPP + amountOldFPP:
            print(f"Precision: Found more TP and FP that labels in {resultJsonString}")

    return (truePositivePrecision, falsePositivePrecision, falseNegativePrecision)#, truePositiveRecall, falseNegativeRecall)


def evalResultDir(collection: dir ,resultDir:str, thresholds:list[int]):
    """
    Evals TP, FP, FN for every given iou

    Args:
        collection (dir): Dictionary for the evaluation result
        resultDir (str): result directory
        thresholds (list[float]): iou thresholds
    """

    lView = {}
    rView = {}
    tps = []
    fps = []
    fns = []
    tps_hist = []
    fps_hist = []
    fns_hist = []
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
        tps_hist.append([result[3] for result in truePositivePrecision])
        fps.append(len(falsePositivePrecision))
        fps_hist.append([result[3] for result in falsePositivePrecision])
        fns.append(len(falseNegativePrecision))

    collection["TP"]=tps
    collection["TPH"]=tps_hist
    collection["FP"]=fps
    collection["FPH"]=fps_hist
    collection["FN"]=fns

    return (precisions, recalls)


# Function to evaluate results and compute F1-score
def evaluate_results(thresholds, param_list, param_name, filename):
    """
    Evaluates P, R, F1

    Args:
        thresholds (list[float]): iou thresholds
        param_list (list[int]): list of parameter values
        param_name (str): name of the parameter
        filename (str):

    Returns:
        A dictionary of results  
    """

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

def visualizeResults(results:dir, param_name, filename):
    """
    Visualization of given results

    Args:
        results (dic): A dictionary, that contains all the results
        para_name (str): name of the parameter
        filename (str): name of the file that is to be saved 
    """
    

    # Create subplots for Precision, Recall and F1
    fig, ax = plt.subplots(1, 2, figsize=(12, 6))

    # Plot Precision
    for key in results:
        result = results[key]
        thresholds = result['IOU']
        precisions = result['P']
        recalls = result['R']
        ax[0].plot(thresholds, precisions, marker='o', linestyle='-', label=f"{param_name}={key}")
        ax[1].plot(thresholds, recalls, marker='s', linestyle='--', label=f"{param_name}={key}")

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
    fig.savefig(f"{filename}.png", dpi=300)
    plt.show()
    
    fig_f1, ax_f1 = plt.subplots(figsize=(7, 6))

    for key in results:
        result = results[key]
        f1_scores = result['F1']
        ax_f1.plot(thresholds, f1_scores, marker='D', linestyle='-', label=f"{param_name}={key}")

    # F1-Score Figure
    ax_f1.set_xlabel("IOU")
    ax_f1.set_ylabel("F1 Score")
    ax_f1.set_title(f"F1 Score over IOU ({param_name})")
    ax_f1.legend(loc="lower left")
    ax_f1.grid(True)

    # Save F1-score figure
    fig_f1.savefig(f"{filename}_F1.png", dpi=300)
    plt.show()


# Define thresholds
thresholds = [0.2, 0.5, 0.75, 0.9, 0.95]
#thresholds = [0.95]

# Define parameter sets
block_sizes = [3, 7, 11, 15, 17, 21, 25, 29]
threshold_constants = [1, 2, 3, 5, 6, 7, 8, 10]
sigma_colors = [10, 30, 50, 70, 100, 120, 140, 160]
sigma_spaces = [10, 30, 50, 70, 100, 120, 140, 160]

# Run evaluations for all parameter types
resultsBlockSize = evaluate_results(thresholds, block_sizes, "BlockSize", "BlockSizeComparison")
jsonBlockSize = json.dumps(resultsBlockSize,indent=4)
fileBlockSize = open("../BlockSize.json","w") 

fileBlockSize.write(jsonBlockSize) 

resultsTConstant = evaluate_results(thresholds, threshold_constants, "ThresholdConstant", "ThresholdConstantComparison")
jsonTConstant = json.dumps(resultsTConstant,indent=4)
fileTConstant = open("../TConstant.json","w") 

fileTConstant.write(jsonTConstant)

resultsSigmaColor = evaluate_results(thresholds, sigma_colors, "SigmaColor", "SigmaColorComparison")
jsonSigmaColor = json.dumps(resultsSigmaColor,indent=4)
fileSigmaColor = open("../SigmaColor.json","w")

fileSigmaColor.write(jsonSigmaColor)

resultsSigmaSpace = evaluate_results(thresholds, sigma_spaces, "SigmaSpace", "SigmaSpaceComparison")
jsonSigmaSpace = json.dumps(resultsSigmaSpace,indent=4)
fileSigmaSpace = open("../SigmaSpace.json","w")

fileSigmaSpace.write(jsonSigmaSpace)


visualizeResults(resultsBlockSize, "BlockSize", "BlockSizeComparison")
visualizeResults(resultsTConstant, "ThresholdConstant", "ThresholdConstantComparison")
visualizeResults(resultsSigmaColor, "SigmaColor", "SigmaColorComparison")
visualizeResults(resultsSigmaSpace, "SigmaSpace", "SigmaSpaceComparison")


