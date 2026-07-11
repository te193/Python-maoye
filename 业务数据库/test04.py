import time
import datetime

dt=datetime.datetime.now().date()

date=dt+datetime.timedelta(-1)
print(str(date))
print(str(date.year)+'0'+str(date.month)+str(date.day))