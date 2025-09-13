import cv2
import numpy as np
from scipy import ndimage

# 定义一个3x3的核
kernel_3x3 = np.array([[-1, -1, -1],
                       [-1,  8, -1],
                       [-1, -1, -1]])
# 同理 定义一个核
kernel_5x5 = np.array([[-1, -1, -1, -1, -1],
                       [-1,  1,  2,  1, -1],
                       [-1,  2,  4,  2, -1],
                       [-1,  1,  2,  1, -1],
                       [-1, -1, -1, -1, -1]])
# 加载灰度图像
img = cv2.imread("F:\Learning-OpenCV-4-Computer-Vision-with-Python-Third-Edition-master\images\statue_small.jpg",
                 cv2.IMREAD_GRAYSCALE)
# 进行卷积计算
k3 = ndimage.convolve(img, kernel_3x3) # ndimage中的convolve函数 其接受参数为多维数组 即img和核（多维数组）
k5 = ndimage.convolve(img, kernel_5x5)

# 进行高斯模糊 低通滤波器LPF 将会平滑像素 适用于去噪和模糊 衰减高频信号的强度
blurred = cv2.GaussianBlur(img, (17, 17), 0)
g_hpf = img - blurred # 原图包含高频分量和低频分量 这里原图减去高斯平滑后的图像 目的是去除图像中的低频分量 只保留高频分量

cv2.imshow("3x3", k3)
cv2.imshow("5x5", k5)
cv2.imshow("blurred", blurred)
cv2.imshow("g_hpf", g_hpf)
cv2.waitKey()
cv2.destroyAllWindows()
