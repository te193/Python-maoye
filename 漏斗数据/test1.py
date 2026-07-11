import re
s='index,activity,activity,goods_detail,activity,goods_detail,activity,activity,index,activity'

t=re.search('index,(activity,)+goods_detail',s)
print(t)

def sum(list1):
    if len(list1)==0:
        return 0
    list1.pop()
    s=1
    return s+sum(list1)

print(sum([1,2,3]))