import os


def getFileList(annotationsPath, fileEnding):
    """
    Get the filelist in given path with file ending.

    Args:
        annotaitonsPath (str): path to check
        fileEnding (str): file ending to check
    Returns:
        list[str]: a list of all files with the file ending
    """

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

