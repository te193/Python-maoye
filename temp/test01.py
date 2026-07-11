import random
import numpy as np
# print(np.random.randint(1,10,135))
q=834
w=580
# zong=random.randint(680,720)
#
# a,b,c,d,e,f=1,1,1,1,1,1
#
for a in range(1,100):
    for b in range(1,100):
        for c in range(1,100):
            for d in range(1,100):
                for e in range(1,100):
                    for f in range(1,100):
                        if 680<=q*a+q*b+q*c+w*d+w*e+w*f/(a+b+c+d+e+f)<=720:
                            print(a,b,c,d,e,f)
                            exit()

