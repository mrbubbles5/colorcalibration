class RTrapezoid:
    def __init__(self, x:int, y:int, corners:list[int]):
        self.x = x
        self.y = y
        self.corners = corners


class Result:
    def __init__(self, resultBB:list[int], innerBoxes:list[RTrapezoid], amountInnerBoxes:int):
        self.resultBB = resultBB
        self.innerBoxes = innerBoxes
        self.amountInnerBoxes = amountInnerBoxes


class ReturnType:
    def __init__(self,results:list[Result]):
        self.results = results






