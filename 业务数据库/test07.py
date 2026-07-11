i=1
def a():
    global i
    if i>=4:
        return
    print(i)
    i+=1
    a()

a()