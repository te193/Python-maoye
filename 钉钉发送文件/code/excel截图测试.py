from PIL import ImageGrab
import xlwings as xw
import pythoncom
import os
import time
import warnings
warnings.filterwarnings('ignore')
os.system('taskkill /IM EXCEL.exe /F')
# 使用xlwings的app启动
app = xw.App(visible=False, add_book=False, )
file_path='./8月周年庆活动数据汇总.xlsx'
# sheetname='78折秒杀详细(包含退款)'
sheetname='销售情况'
# 打开文件
file_path = os.path.abspath(file_path)
wb = app.books.open(file_path)
# 选定sheet
sheet = wb.sheets(sheetname)
# 获取有内容的区域
all = sheet.used_range
# 复制图片区域
all.api.CopyPicture()
# 粘贴
sheet.api.Paste()
# 当前图片
pic = sheet.pictures[-1]
# 复制图片
pic.api.Copy()
print(type(pic))
time.sleep(3)# 延迟一下操作，不然获取不到图片
# 获取剪贴板的图片数据
img = ImageGrab.grabclipboard()
# 保存图片
img.save('./test01.png')
# 删除sheet上的图片
pic.delete()
# 不保存，直接关闭
wb.close()
# 退出xlwings的app启动
app.quit()
