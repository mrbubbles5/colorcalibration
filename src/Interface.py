def processArgs(args):    
    destination = "../result"
    source = "../annotation"
    sigmaSpace = 50
    sigmaColor = 5
    blockSize = 11
    atConstant = 1
    
    truncatedArgs = args[1:]

    for i in range(len(truncatedArgs)):
        print(truncatedArgs[i])
        if truncatedArgs[i]=='-h':
            print("""Here are the possible arguments to provide.\n
If there is no argument or some are missing there are fallback values.\n
-d : Set the destination path.\n
-s : Set the source path.\n
-S : Set space size for bilateral filter.\n
-C : Set color size for bilateral filter.\n
-B : Set block size for adaptive filter.\n
-T : Set constant for adaptive filter.\n
            """)
            return None
        elif truncatedArgs[i]=="-d":
            if isValid(truncatedArgs,i):
                destination = truncatedArgs[i+1]
        elif truncatedArgs[i]=="-s":
            if isValid(truncatedArgs,i):
                source = truncatedArgs[i+1]
        elif truncatedArgs[i]=="-S":
            if isValid(truncatedArgs,i):
                sigmaSpace = int(truncatedArgs[i+1])
        elif truncatedArgs[i]=="-C":
            if isValid(truncatedArgs,i):
                sigmaColor = int(truncatedArgs[i+1])
        elif truncatedArgs[i]=="-B":
            if isValid(truncatedArgs,i):
                blocksize = int(truncatedArgs[i+1])
        elif truncatedArgs[i]=="-T":
            if isValid(truncatedArgs,i):
                atConstant = int(truncatedArgs[i+1])
        else:
            print("Please provide valid arguments. Call -h for help. Falling back to default values")
            break    
        i += 1
    return (destination, source, sigmaSpace, sigmaColor, blockSize, atConstant)


def isValid(args,i):
    if i+1 <len(args):
        if "-" != args[i+1][0]:
            return True
        else:
            print("Please provide correct arguments!")    
    else:        
        print("Please provide correct arguments!") 
    
    return False
