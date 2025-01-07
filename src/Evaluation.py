import json
import os

import DirNav as DN

class Result:
    def __init__(self, correspondingBB, resultBB, intersectionArea, unionArea, intersectionOverUnion, rInnerBoxes, amountInnerBoxes):
        self.correspondingBB = correspondingBB
        self.resultBB = resultBB
        self.intersectionArea = intersectionArea
        self.unionArea = unionArea
        self.intersectionOverUnion = intersectionOverUnion
        self.rInnerBoxes = rInnerBoxes
        self.amountInnerBoxes = amountInnerBoxes


class ReturnType:
    def __init__(self, amountBoundingBoxes):
        self.amountBoundingBoxes = amountBoundingBoxes
        self.results = []


resultDirectory = "../result"
resultPaths = DN.getFileList(resultDirectory)

truePositive = []
trueNegative = []
falsePositive = []
falseNegative = []

for resultPath, resultName in resultPaths:
    relPath = os.path.join(resultDirectory, resultPath, resultName)
    jsonString = open(relPath)
    resultDic = json.load(jsonString)
    
    amountBoundingBoxes = resultDic.get("amountBoundingBoxes",0)
    results = [Result(**result) for result in resultDic.get("results",[])]
    
    if amountBoundingBoxes == 0 and len(results) == 0:
        trueNegative.append(os.path.join(resultPath, resultName))
    elif amountBoundingBoxes == 0 and len(results) != 0:
        falsePositive.append(os.path.join(resultPath, resultName))
    elif amountBoundingBoxes != 0 and len(results) == 0:
        falseNegative.append(os.path.join(resultPath, resultName))    
    elif amountBoundingBoxes != 0 and len(results) != 0:
        if amountBoundingBoxes != len(results):
            falsePositive.append(os.path.join(resultPath, resultName))
        else:
            isPositive = True

            for result in results:
                if result.intersectionOverUnion == 0:
                    isPositive = False

            if isPositive:
                truePositive.append(os.path.join(resultPath, resultName))
            else:
                falsePositive.append(os.path.join(resultPath, resultName))

print(f"TP: {len(truePositive)}")
print(f"FP: {len(falsePositive)}")
print(f"TN: {len(trueNegative)}")
print(f"FN: {len(falseNegative)}")







