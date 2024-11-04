import numpy as np
from Component import *

img = np.array([
[ np.uint8(0),      np.uint8(0),    np.uint8(0),    np.uint8(255),  np.uint8(0),    np.uint8(0),    np.uint8(0)],
[ np.uint8(0),      np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(0)],
[ np.uint8(0),      np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(0)],
[ np.uint8(255),    np.uint8(255),  np.uint8(255),  np.uint8(0),    np.uint8(255),  np.uint8(255),  np.uint8(255)],
[ np.uint8(0),      np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(0)],
[ np.uint8(0),      np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(255),  np.uint8(0)],
[ np.uint8(0),      np.uint8(0),    np.uint8(0),    np.uint8(255),  np.uint8(0),    np.uint8(0),    np.uint8(0)]
])

lbi = sequenceComponentLabeling(img)
components = collectComponents(lbi)
components = matchBorders(lbi, components)
fillHoles(lbi, components)
filteredImage = updateImage(lbi)

