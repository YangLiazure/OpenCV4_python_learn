import cv2
import numpy as np
img = cv2.imread('MyPic.png')
cv2.imshow('my image',img)
cv2.waitKey()
cv2.destroyAllWindows() #destroyAllWindows函数会注销由OpenCV创建的所有窗口
"""
在OpenCV中，只有当调用另一个函数waitKey时，才会绘制（或者重新绘制）窗口。
"""