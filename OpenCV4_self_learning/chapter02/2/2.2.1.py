# 通过简单地创建一个二维NumPy数组，可以从头开始创建一幅3×3的黑色正方形图像：
import cv2
import sys

import numpy

img = numpy.zeros((3,3),dtype=numpy.uint8)
print(img)
# dtype=numpy.uint8 指定了数组的取值范围 恰好是uint8 即uint8 = Unsigned Integer 8 （8位无符号整型） 符合图像的0-256数值要求
img = cv2.cvtColor(img,cv2.COLOR_GRAY2BGR)
print(img)

# 通过查看shape属性，你可以查看图像的结构，shape属性返回行、列和通道数（如果有多个通道的话）。

img = numpy.zeros((5,3),dtype=numpy.uint8)
print(img.shape)
img = cv2.cvtColor(img,cv2.COLOR_GRAY2BGR)
print(img.shape)
# 先读取PNG加载为一个灰度图像 在此过程中会丢失原来图像的所有颜色信息
# 然后我们再将其保存为一个灰度PNG图像
"""
默认情况下，imread返回BGR格式的图像，即使该文件使用的是灰度格式。BGR表示与红–绿–蓝（Red-Green-Blue，RGB）相同的颜色
模型，只是字节顺序相反。
"""

grayImage = cv2.imread('MyPic.png', cv2.IMREAD_GRAYSCALE)
cv2.imwrite('MyPicGray.png', grayImage)

"""
·cv2.IMREAD_COLOR：该模式是默认选项，提供3通道的BGR图像，每个通道一个8位值（0～255）。
·cv2.IMREAD_GRAYSCALE：该模式提供8位灰度图像。
"""