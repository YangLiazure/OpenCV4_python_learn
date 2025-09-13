"""
我们已经知道在OpenCV中加载图像最简单（也是最常见）的方法是使用imread函数。
我们还知道这将返回一幅图像，它实际上是一个数组（是二维还是三维取决于传递给imread的参数）。

numpy.array类对数组操作进行极大的优化，它允许某些类型的批量操作，而这些操作在普通Python列表中是不可用的。
这些类型的numpy.array都是OpenCV中特定于数组类型的操作，对于图像操作来说很方便。
但是，我们还是从一个基本的例子开始，逐步探讨图像操作。
假设你想操作BGR图像的（0,0）坐标处的像素，并将其转换成白色像素：
"""
import cv2

img = cv2.imread('MyPic.png')
img[0,0] = [255,255,255]
cv2.imwrite('MyPic2.png', img)

"""
我们利用numpy.array的功能在数组上执行变换的速度比普通的Python列表要快得多。
"""
print(img.item(150,120,0))
img[150,120,0]=255
print(img.item(150,120,0))
# img 读取后为一个三维数组 对图像的操作 改变值其实均是对数组的操作 关键是理解对数组的语法操作
img = cv2.imread('MyPic.png')
img[:,:,1]=0
cv2.imwrite('MyPic3.png', img)

img = cv2.imread('MyPic.png')
'''
·shape：描述数组形状的一个元组。对于图像，它（依次）包括高度、宽度、通道数（如果是彩色图像的话）。
shape元组的长度是确定图像是灰度的还是彩色的一种有用方法。
对于灰度图像，len(shape)==2，对于彩色图像，len(shape)==3。
'''
print(img.shape)
print(img.size)
print(img.dtype)
my_roi = img[0:50,0:50]
img[100:150,200:250] = my_roi
cv2.imwrite('MyPic4.png', img)