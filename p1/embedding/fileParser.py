
import ast

def fileParse(filename:str):
    p = ast.parse(source=open(filename).read(), mode='exec')
    chunks = []
    for i, node in enumerate(p.body, start=1):
        if hasattr(node, 'body') :
            print(node.body[0])
        unparsed_node = ast.unparse(node)
        chunks.append(unparsed_node)
    return chunks


import os
from collections import deque

def dirlist(targetDir:str):
    listfiles = []
    dir = deque()
    dir.append(targetDir)
    
    while len(dir) > 0:
        tempdir = dir.pop()
        if tempdir.endswith('.git') or tempdir.endswith('__pycache__') or tempdir.endswith('.venv'):
            continue
        for files in os.listdir(tempdir):
            filePath = os.path.join(tempdir, files)
            if os.path.isfile(filePath):
                listfiles.append(filePath)
                print(filePath)
            elif os.path.isdir(filePath):
                dir.append(filePath)
        
    return listfiles
