import os


def getFileList(annotationsPath):
    # this needs an absolute path
    fileList = []
    cwd = os.getcwd()
    print(f"current working dir {cwd}")
    os.chdir(annotationsPath)

    for path, directories, files in os.walk("./"):
        for file in files:
            if file.split(".")[-1]=="json":
                fileList.append((path,file))
                
    os.chdir(cwd)            
    return fileList


def fileExists(targetPath, filePath):
    if os.path.exists(os.path.join(targetPath, filePath)):
        return True

    return False

