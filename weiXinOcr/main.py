import logging
import os

import wx
from view import MyFrame

log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.log")
logging.basicConfig(level=logging.DEBUG, filename=log_file, filemode='a',
                    format='%(asctime)s - %(levelname)s - %(message)s')

app = wx.App()
frame = MyFrame(None, title="微信OCR_V1.0.0")
frame.Show()
app.MainLoop()
