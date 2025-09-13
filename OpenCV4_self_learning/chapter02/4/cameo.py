import cv2
import filters
from managers import WindowManager, CaptureManager

class Cameo(object):

    def __init__(self):
        # 初始化窗口管理器和捕获管理器
        self._windowManager = WindowManager('Cameo',self.onKeypress)
        self._captureManager = CaptureManager(cv2.VideoCapture(0), self._windowManager, True)
        self._curveFilter = filters.BlurFilter()
# run 应用进入的主函数
    def run(self):
        """Run the main loop."""
        self._windowManager.createWindow() # 创建主窗口
        while self._windowManager.isWindowCreated: # 主循环
            self._captureManager.enterFrame() # 开始捕获帧
            frame = self._captureManager.frame  # 获取当前帧

            if frame is not None:
                filters.strokeEdges(frame,frame)
                self._curveFilter.apply(frame,frame)

            self._captureManager.exitFrame()    # 处理帧的显示保存
            self._windowManager.processEvents() # 处理用户的输入

    def onKeypress(self, keycode): # 作为回调函数传递给WindowManager
        """Handle a keypress.  键盘事件处理

        space  -> Take a screenshot. 空格 截图保存
        tab    -> Start/stop recording a screencast. 开始/停止视频录制
        escape -> Quit. 退出程序

        """
        if keycode == 32: # space
            self._captureManager.writeImage('screenshot.png')
        elif keycode == 9: # tab
            if not self._captureManager.isWritingVideo:
                self._captureManager.startWritingVideo(
                    'screencast.avi')
            else:
                self._captureManager.stopWritingVideo()
        elif keycode == 27: # escape
            self._windowManager.destroyWindow()

if __name__=="__main__":
    Cameo().run()
