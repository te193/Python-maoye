# 导入库
from removebg import RemoveBg
api_keys = "UFdvYFzDw5BCTgRdVhn8vbCx"
rmbg = RemoveBg(api_keys, "error.log")
rmbg.remove_background_from_img_file("./img/test01.jpg")







