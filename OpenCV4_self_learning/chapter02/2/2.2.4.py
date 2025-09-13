import cv2

videoCapture = cv2.VideoCapture('MyInputVid.avi')
fps = videoCapture.get(cv2.CAP_PROP_FPS) # 获取视频文件的帧率
size = (int(videoCapture.get(cv2.CAP_PROP_FRAME_WIDTH)), # 获取视频文件每一帧图像的宽度以及高度
        int(videoCapture.get(cv2.CAP_PROP_FRAME_HEIGHT)))
videoWriter = cv2.VideoWriter(
    'MyOutputVid.avi', cv2.VideoWriter_fourcc('I', '4', '2', '0'), fps, size)

"""
cv2.VideoWriter_fourcc('I','4','2','0'),  # 视频编码（I420 - 未压缩YUV格式）
打开输出视频文件 
"""
success, frame = videoCapture.read()
while success: # Loop until there are no more frames.
    videoWriter.write(frame)
    success, frame = videoCapture.read()
"""
逐帧写入
"""

# VideoCapture 对象可以依次查询新的帧 直到视频文件的末尾 每一帧都是一幅BGR格式的图像
# 图像可以传递给VideoWriter类的write方法，该方法将图像添加到VideoWriter的文件中。