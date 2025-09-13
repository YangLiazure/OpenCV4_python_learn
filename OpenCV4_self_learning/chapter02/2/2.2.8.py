import cv2

# 创建 VideoCapture 对象 (0 通常代表默认摄像头)
cameraCapture = cv2.VideoCapture(0)

# 检查摄像头是否成功打开
if not cameraCapture.isOpened():
    print("无法打开摄像头")
    exit()

while True:
    # 读取一帧
    success, frame = cameraCapture.read()

    # 检查是否成功读取
    if not success:
        print("无法读取帧 (流结束？)。正在退出...")
        break

    # 在这里处理成功读取的帧 (frame)
    # 例如：显示图像
    cv2.imshow('Camera Feed', frame)

    # 按 'q' 键退出循环
    if cv2.waitKey(1) == ord('q'):
        break

# 释放摄像头并关闭所有窗口
cameraCapture.release()
cv2.destroyAllWindows()