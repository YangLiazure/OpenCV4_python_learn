import cv2
import numpy
import os

# Make an array of 120,000 random bytes.
randomByteArray = bytearray(os.urandom(120000))
flatNumpyArray = numpy.array(randomByteArray)

# Convert the array to make a 400x300 grayscale image.
grayImage = flatNumpyArray.reshape(300, 400)
cv2.imwrite('RandomGray.png', grayImage)

# Convert the array to make a 400x100 color image.
bgrImage = flatNumpyArray.reshape(100, 400, 3)
cv2.imwrite('RandomColor.png', bgrImage)

# 该行代码会报错np.random.randint()默认返回int64类型，但OpenCV图像需要uint8类型
# reshape()保持原数据类型，导致保存图像时类型不匹配警告
bgrImage2 = numpy.random.randint(0,256,120000).reshape(200,200,3)
cv2.imwrite('RandomColor2.png', bgrImage2)

# 正确做法是之间生成对应维度大小的随机数组 并指定元素类型
grayImage2 = numpy.random.randint(0, 256, (200, 600), dtype=numpy.uint8)
cv2.imwrite('RandomGray2.png', grayImage2)