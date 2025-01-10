import os


def getFileList(annotationsPath, fileEnding):
    fileList = []
    cwd = os.getcwd()
    os.chdir(annotationsPath)

    for path, directories, files in os.walk("./"):
        for file in files:
            if file.split(".")[-1]==fileEnding:
                fileList.append((path,file))
                
    os.chdir(cwd)            
    return fileList


def fileExists(targetPath, filePath):
    if os.path.exists(os.path.join(targetPath, filePath)):
        return True

    return False

