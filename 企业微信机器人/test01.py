from WorkWeixinRobot.work_weixin_robot import WWXRobot

key='f494dc02-2189-4f80-817a-d8d76d5ec92b'
wwxin_robot = WWXRobot(key=key)

wwxin_robot.send_text(content='Hello')