"""
我们回顾一下第二章开始创建的Cameo项目。我们可以修改Cameo使其能够应用滤波器实时抓取图像。在CaptureManager和
WindowManger类中的情况一样，滤波器在Cameo之外应该也可以重用。因此我们可以单独为滤波器创建py文件，让其放到自己的python文件中
我们将在filters.py 中添加滤波器函数和类，而更通用的数学函数将放在utils.py中
"""

import cv2
import numpy
import utils

def strokeEdges(src, dst, blurKsize = 7, edgeKsize = 5):
    if blurKsize >= 3:
        #  OpenCV 的中值模糊函数
        """
        对图像进行中值滤波。该滤波器用核区域内像素值的中值替换中心像素的值。它非常擅长去除椒盐噪声，同时能在一定程度上保留边缘，
        比高斯模糊在边缘保持上通常更好。这一步的目的是减少原始图像中的噪声和小细节，避免它们在后续的边缘检测步骤中被误认为是主要边缘，
        从而使最终的描边效果更清晰、更集中于主要轮廓。
        """
        blurredSrc = cv2.medianBlur(src, blurKsize) # 中值滤波
        graySrc = cv2.cvtColor(blurredSrc, cv2.COLOR_BGR2GRAY) # 将图像转换为灰度图像
    else:
        # 如果blurKsize小于 3（通常是 1，表示不模糊），则直接将原始彩色图像 src转换为灰度图像 graySrc。这意味着没有进行噪声抑制，后续检测到的边缘可能包含更多细节和噪声。
        # OpenCV 的颜色空间转换函数 将彩色图像转换为单通道灰度图像。边缘检测通常在灰度图像上进行。

        graySrc = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)

    # OpenCV 的拉普拉斯算子函数 用于计算图像的二阶导数，从而检测边缘（图像强度快速变化的区域）。
    cv2.Laplacian(graySrc,cv2.CV_8U,graySrc,ksize=edgeKsize)
    """
    计算灰度图像 graySrc的拉普拉斯变换。结果存储在 graySrc中（覆盖了原来的灰度值）。在拉普拉斯结果图像中：
    边缘区域:像素值会比较大（正或负，但取绝对值后较大）。由于我们指定了 ddepth=cv2.CV_8U，OpenCV 会自动处理符号，输出的实际是梯度的近似绝对值（范围 0-255）。边缘处值接近 255（白色）。
    """
    normalizedInverseAlpha = (1.0/255) * (255-graySrc) # 将图像进行翻转和归一化 相当于一个权重矩阵 权重代表的是非边缘区域的保留强度
    channels = cv2.split(src) # 将各个通道分开处理
    for channel in channels:
        channel[:] = channel * normalizedInverseAlpha
        # 图像主体保留色彩，但轮廓被黑色线条勾勒，呈现类似素描或卡通画的效果。
    cv2.merge(channels, dst)
"""
该函数的主要目的是对输入的彩色图像进行处理，使其产生一种类似于用深色笔触勾勒出图像边缘的效果，而非边缘区域则保留原始颜色（但会变暗）。
src(输入参数):源图像。这是一个 OpenCV 图像对象，通常是彩色图像（BGR 格式）。
dst(输出参数):目标图像。函数处理后的结果将存储在这个变量中。它应该是一个预先分配好的、与 src大小和类型兼容的图像对象。
"""

class VConvolutionFilter(object):
    """滤波器"""
    def __init__(self,kernel):
        self.kernel = kernel
    def apply(self,src,dst):
        """将一个滤波器作用于一个图像"""
        cv2.filter2D(src,-1,self.kernel,dst)
# 锐化滤波器 用于加强边缘 其作为类VConvolutionFilter的一个继承子类
class SharpenFilter(VConvolutionFilter): # (VConvolutionFilter)：表示此类继承自 VConvolutionFilter基类 继承后自动获得基类的所有方法和属性
    def __init__(self):
        kernel = numpy.array([[-1, -1, -1],
                              [-1, 9, -1],
                              [-1, -1, -1]])
        """
        权值总和是1。这应该是我们想要保持图像整体亮度不变的情况。如果稍微修改一个锐化核，使其权值之和是0，就会得到一个
边缘检测核，使边缘变为白色，非边缘变为黑色。
        """
        VConvolutionFilter.__init__(self,kernel)

# 边缘检测滤波器
class FindEdgesFilter(VConvolutionFilter):
    def __init__(self):
        kernel = numpy.array([[-1, -1, -1],
                              [-1, 8, -1],
                              [-1, -1, -1]])
        VConvolutionFilter.__init__(self, kernel)

# 模糊滤波器通常，对于模糊效果，权值的总和应该是1，而且整个邻域像素的权值都应该是正的。例如，我们可以简单地对邻域像素求平均，如下所示：

class BlurFilter(VConvolutionFilter):
    """A blur filter with a 2-pixel radius."""
    def __init__(self):
        kernel = numpy.array([[0.04, 0.04, 0.04, 0.04, 0.04],
                              [0.04, 0.04, 0.04, 0.04, 0.04],
                              [0.04, 0.04, 0.04, 0.04, 0.04],
                              [0.04, 0.04, 0.04, 0.04, 0.04],
                              [0.04, 0.04, 0.04, 0.04, 0.04]])
        VConvolutionFilter.__init__(self, kernel)

"""
锐化、边缘检测和模糊滤波器都使用高度对称的核。然而，有时不是很对称的核会产生有趣的效果。
我们来考虑这样一个核：使一边模糊（正权值），另一边锐化（负权值）。它会产生脊状或者浮雕的效果。
"""


class EmbossFilter(VConvolutionFilter):
    """An emboss filter with a 1-pixel radius."""
    def __init__(self):
        kernel = numpy.array([[-2, -1, 0],
                              [-1,  1, 1],
                              [ 0,  1, 2]])
        VConvolutionFilter.__init__(self, kernel)