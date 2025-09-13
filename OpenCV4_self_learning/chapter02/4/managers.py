# 基于managers.CaptureManager提取视频流、
"""
OpenCV 可以获取、显示和记录来自视频文件或来自摄像头的图像流但是在每种情况下都会有一些特殊考虑的事项
CaptureManager类 提取了一些差异并提供了一个更高级的接口，将图像从获取流分发到一个或多个输出——静态图像文件、视频文件、或者窗口
"""
import cv2
import numpy
import time


# CaptureManager类 视频流管理核心 负责从源头（摄像头或文件）获取帧，管理帧的生命周期（抓取、处理、释放），处理截图和录像，估算帧率
class CaptureManager(object):

    def __init__(self, capture, previewWindowManager=None,
                 shouldMirrorPreview=False):
        # 初始化捕获参数
        self.previewWindowManager = previewWindowManager  # 窗口管理器示例 一个WindowManager对象（可选）用于显示帧
        self.shouldMirrorPreview = shouldMirrorPreview  # 是否镜像显示

        # 初始化内部状态变量
        self._capture = capture  # OpenCV视频捕获 VideoCapture对象 代表视频流
        self._channel = 0  # 视频通道 用于指定从视频源中获取哪个通道的视频帧。在大多数简单应用中，它通常保持默认值 0（第一个通道）
        self._enteredFrame = False  # 帧捕获标志 表示enterFrame()已被调用且对应的exitFrame()尚未调用。用于确保帧生命周期的正确性（意思是不同帧之间用该变量去标识）
        self._frame = None  # 当前帧数据 为None表示尚未解码
        self._imageFilename = None  # 截图文件名
        self._videoFilename = None  # 视频文件名
        self._videoEncoding = None  # 视频编码格式
        self._videoWriter = None  # OpenCV视频写入器
        # 帧率统计相关 用于计算和存储估算的帧率(FPS)。
        self._startTime = None  # 起始时间
        self._framesElapsed = 0 # 帧数
        self._fpsEstimate = None # 帧率估计值

    # 两个属性 channel和frame
    # channel 获取或者设置当前视频通道 改变通道会重置_frame（因为新通道的帧还没抓取）

    @property
    def channel(self):
        return self._channel

    @channel.setter
    def channel(self, value):
        if self._channel != value:
            self._channel = value
            self._frame = None

    # frame 最重要的属性之一
    @property
    def frame(self):
        if self._enteredFrame and self._frame is None:
            _, self._frame = self._capture.retrieve(self._frame, self.channel) # retrieve()方法返回一个元组 retval 标识操作是否成功 还有frame 解码后的图像帧
        return self._frame # 解码后的图像帧返回给frame属性

    #  _, self._frame = self._capture.retrieve(self._frame, self.channel)
    # 实际上是 (retval, image) = self._capture.retrieve(self._frame, self.channel)
    # 复用数组self._frame 作为参数 传入retrieve() 如果self/_frame不为空 则尝试复用现在的数组存储新帧 避免创建新数组

    """
    如果_enteredFrame为True（表示已调用enterFrame()）且_frame是None（表示帧数据还没实际获取），
    则调用capture.retrieve()从视频源解码并获取指定通道(self.channel)的帧数据，存入_frame。
    这个设计实现了按需解码（Lazy Retrieval）。
    enterFrame()只负责“抓取”(grab)，frame属性在需要时才真正“取回”(retrieve)图像数据。
    """

    @property
    def isWritingImage(self):
        return self._imageFilename is not None  # 是否有截图请求

    @property
    def isWritingVideo(self):
        return self._videoFilename is not None  # 是否有录像请求

    # 关键方法 尝试从视频中抓取grab下一帧 抓取是快速的 它只将帧数据放入缓冲区 并不立即解码图像内容。
    def enterFrame(self):
        """Capture the next frame, if any."""

        # But first, check that any previous frame was exited.
        assert not self._enteredFrame, \
            'previous enterFrame() had no matching exitFrame()'
        # assert语句确保前一个帧的生命周期已经结束（即前一个 enterFrame()对应的 exitFrame()已被调用）。
        # 这保证了帧处理的顺序性和资源管理的正确性。
        if self._capture is not None:
            self._enteredFrame = self._capture.grab()  # 从摄像头捕获数据 将帧数据放入缓冲区，并不解码图像内容（不解码成像素数组）。这一步通常非常快。

    # 处理当前帧：显示、保存图片、写入视频、释放资源、更新帧率统计。这是真正处理图像数据的地方。通常在 enterFrame()之后调用
    def exitFrame(self):
        """Draw to the window. Write to files. Release the frame."""

        # Check whether any grabbed frame is retrievable. 检查有效性
        # The getter may retrieve and cache the frame.
        if self.frame is None:
            self._enteredFrame = False
            return
        """
        关键所在：先访问self.frame属性 如果self.frame为None就说明  retrieve()失败或 grab()本身失败 
        此时 exitFrame()会提前结束（标记 _enteredFrame = False并返回）
        """
        # Update the FPS estimate and related variables.
        # 更新频率FPS估算
        if self._framesElapsed == 0: # 如果是第一帧
            self._startTime = time.perf_counter()  # Python高精度计时器（单位：秒）
        else:
            timeElapsed = time.perf_counter() - self._startTime
            self._fpsEstimate = self._framesElapsed / timeElapsed
        self._framesElapsed += 1

        # Draw to the window, if any. 显示帧并判断是否需要镜像
        if self.previewWindowManager is not None:
            if self.shouldMirrorPreview:
                mirroredFrame = numpy.fliplr(self._frame) #利用numpy数组中的fliplr实现数组（图片的）水平翻转（镜像）
                self.previewWindowManager.show(mirroredFrame)
            else:
                self.previewWindowManager.show(self._frame)

        # Write to the image file, if any. 写入文件
        if self.isWritingImage:
            cv2.imwrite(self._imageFilename, self._frame)
            self._imageFilename = None  # 重置为None 表示截图请求已完成

        # Write to the video file, if any. 写入视频帧
        self._writeVideoFrame()

        # Release the frame.
        self._frame = None  # 释放当前帧数据
        self._enteredFrame = False  # 表示当前帧的生命周期已经结束

    def writeImage(self, filename): # 写入文件filename
        """Write the next exited frame to an image file."""
        self._imageFilename = filename

    # 开始录像 后续每次调用exitFrame()都会尝试把当前帧写入视频文件
    def startWritingVideo(
            self, filename,
            encoding=cv2.VideoWriter_fourcc('M', 'J', 'P', 'G')):  # cv2.VideoWriter_fourcc('M','J','P','G')
        """Start writing exited frames to a video file."""
        self._videoFilename = filename
        self._videoEncoding = encoding

    def stopWritingVideo(self):
        """Stop writing exited frames to a video file."""
        self._videoFilename = None
        self._videoEncoding = None
        self._videoWriter = None

    def _writeVideoFrame(self):

        if not self.isWritingVideo:
            return

        if self._videoWriter is None:  # 如果是第一次写入
            fps = self._capture.get(cv2.CAP_PROP_FPS)  # 尝试从capture获取原始FPS (capture.get(cv2.CAP_PROP_FPS))
            if numpy.isnan(fps) or fps <= 0.0:
                # The capture's FPS is unknown so use an estimate.
                if self._framesElapsed < 20:
                    # Wait until more frames elapse so that the 如果已处理的帧数太少(<20)，暂时跳过写入（等待更多帧以获得更稳定的FPS估算）
                    # estimate is more stable.
                    return
                else:
                    fps = self._fpsEstimate  # 否则，使用之前估算的FPS (_fpsEstimate)。
            size = (int(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH)),int(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT)))
            self._videoWriter = cv2.VideoWriter(self._videoFilename, self._videoEncoding,fps, size)  # 用获取到的FPS、尺寸、编码格式和文件名创建VideoWriter对象(_videoWriter = cv2.VideoWriter(...)）。 写入视频文件
        self._videoWriter.write(self._frame)  # 写入帧：调用_videoWriter.write(self._frame)将当前帧写入视频文件。


# 窗口管理类 封装OpenCV窗口的创建、显示、销毁和键盘事件处理。
class WindowManager(object):

    def __init__(self, windowName, keypressCallback=None):
        self.keypressCallback = keypressCallback  # 可选 回调函数 当有按键时会被调用(传入按键码)
        self._windowName = windowName  # 字符串 窗口的名称
        self._isWindowCreated = False  # 标志位 表示窗口是都已经存在

    # 属性 isWindowCreated 表示窗口是否存在
    @property
    def isWindowCreated(self):
        return self._isWindowCreated

    #  调用cv2.namedWindow创建窗口，并将_isWindowCreated设为True
    def createWindow(self):
        cv2.namedWindow(self._windowName)
        self._isWindowCreated = True

    # 调用cv2.imshow 在窗口显示传入的frame图像
    def show(self, frame):
        cv2.imshow(self._windowName, frame)

    def destroyWindow(self):
        cv2.destroyWindow(self._windowName)
        self._isWindowCreated = False

    # 调用cv2.waitKey(1)等待1毫秒并获取按键码(keycode)
    # 如果提供了keypressCallback回调函数且keycode不是-1（表示有按键按下），则调用该回调函数并传入keycode
    # 事件检测器 --processEvents
    def processEvents(self): #检测键盘输入 是WindowManager窗口管理类内常用的一个函数 关注是否有事件发生 并返回该事件
        keycode = cv2.waitKey(1) #OpenCV的事件检测函数 检测按键
        if self.keypressCallback is not None and keycode != -1:
            self.keypressCallback(keycode)
