# 在窗口中显示摄像头帧

"""
OpenCV允许使用namedWindow、imshow和destroyWindow函数来创建、重新绘制和注销指定的窗口。
此外，任何窗口都可以通过waitKey函数捕获键盘输入，通过setMouseCallback函数捕获鼠标输入。
我们来看一个例子，展示从实时摄像头获取的帧：
"""
import cv2

clicked = False # 新建一个布尔变量 用于记录鼠标点击状态
def onMouse(event, x, y, flags, param):
    global clicked # 将clicked变量标记为全局变量
    if event == cv2.EVENT_LBUTTONUP: # 当检测到鼠标左键释放事件的时候
        clicked = True # 设置全局标记为True

# 初始化摄像头捕获对象（0代表默认摄像头）
cameraCapture = cv2.VideoCapture(0)

# 创建一个名为'MyWindow'的显示窗口
cv2.namedWindow('MyWindow')

# 为窗口设置鼠标事件回调函数
cv2.setMouseCallback('MyWindow', onMouse)

print('Showing camera feed. Click window or press any key to stop.')
success, frame = cameraCapture.read()

"""
退出循环的三个条件
success：成功读取到新的视频帧
cv2.waitKey(1) == -1：在1ms等待时间内没有按键事件 waitKey(1) 本质是一个最小1ms的线程暂停
not clicked：鼠标尚未被点击
"""
while success and cv2.waitKey(1) == -1 and not clicked:
    cv2.imshow('MyWindow', frame)
    success, frame = cameraCapture.read()

cv2.destroyWindow('MyWindow')
cameraCapture.release()

"""
1. 阻塞事件处理
 waitKey() 会暂停程序执行，处理窗口的所有事件（键盘、鼠标等）
 参数值 1 表示"最长等待1毫秒后继续执行"
 即使没有事件，它也会至少阻塞1毫秒（毫秒级的线程休眠）
"""

"""
success, frame = cameraCapture.read()函数的作用
在OpenCV中 cameraCapture.read()是用于摄像头或视频文件读取下一帧的关键操作
其返回值是两个参数：
（1）success 布尔值 用于表示视频读取是否成功 
这是你必须检查的值。在继续处理图像 (frame) 之前，你应该总是检查 success是否为 True。
如果为 False，通常意味着你的循环应该结束（对于视频文件）或者你需要处理错误（对于摄像头）。

（2）frame 其是一个多维数组 NumPy 
如果摄像头成功读取 即success为真 那么这个frame包含的就是实际读取到的图像数据 通常是三维 代表图像像素的BGR颜色值
frame就是我们处理的核心 是我们要处理、分析、显示以及保存的实际图象数据

"""