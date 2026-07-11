import queue
import time
import multiprocessing
from selenium import webdriver
import pymysql
# 创建数据库连接对象
db = pymysql.connect(user='root', password='1234', database='test05')

pag_url = queue.Queue()
data = queue.Queue()


lit01 = []
def get_page(i):
    # 打开浏览器
    chrome_path = r'D:\selenium\chromedriver_win32\chromedriver.exe'
    driver = webdriver.Chrome(executable_path=chrome_path)
    
    # 隐式等待
    driver.implicitly_wait(10)
    # 获取网页
    driver.get(f'https://search.51job.com/list/040000,000000,0000,00,9,99,python,2,{i}.html?lang=c&postchannel=0000&workyear=99&cotype=99&degreefrom=99&jobterm=99&companysize=99&ord_field=0&dibiaoid=0&line=&welfare=')
    # pag = driver.find_elements_by_xpath('/html/body/div[2]/div[3]/div/div[2]/div[4]/div[2]/div/div/div/ul/li')[1:-2]
    # 获取职位连接
    objs = driver.find_elements_by_xpath('/html/body/div[2]/div[3]/div/div[2]/div[4]/div[1]/div/a')
    for obj in objs:
        # 点击职位连接进入详细页面
        driver.execute_script("arguments[0].click();", obj)
        # 调用获取数据方法
        get_data(driver)

    # print(objs)
    # for obj in objs:
    #     # 1,打开新的tab页
    #     # obj.click()
    # try:
    #     for obj in objs:
    #         driver.execute_script("arguments[0].click();", obj)
    #         get_data()
    # except Exception:
    #     objs = driver.find_elements_by_xpath('/html/body/div[2]/div[3]/div/div[2]/div[4]/div[1]/div/a')
    #     for obj in objs:
    #         driver.execute_script("arguments[0].click();", obj)
    #         get_data()


# 获取数据方法
def get_data(driver):
    # 2,切换到新的tab页
    driver.switch_to.window(driver.window_handles[1])
    # 判断是否是广告，如果是广告则关闭页面
    try:
        # 3,定位到第二个tab页后，就可以获取源码的内容
        title = driver.find_element_by_xpath('/html/body/div[3]/div[2]/div[2]/div/div[1]/h1').text
        comapy_name = driver.find_elements_by_xpath('/html/body/div[3]/div[2]/div[2]/div/div[1]/p[1]/a[1]')[0].text
        addresses = driver.find_elements_by_xpath('/html/body/div[3]/div[2]/div[2]/div/div[1]/p[2]')[0].text.split('|')[0].strip()
        experience = driver.find_elements_by_xpath('/html/body/div[3]/div[2]/div[2]/div/div[1]/p[2]')[0].text.split('|')[1].strip()
        job_info = driver.find_elements_by_xpath('/html/body/div[3]/div[2]/div[3]/div[1]')[0].text

        # lit01.append({
        #     'job_name': title,
        #     'comapy_name':comapy_name,
        #     'addresses':addresses,
        #     'experience':experience,
        #     'job_info':job_info,
        # })

        # 调用保存数据方法。
        save_data(title,comapy_name,addresses,experience,job_info)
        # 4,关闭页面
        driver.close()
        # 5,切换回第一个页面
        driver.switch_to.window(driver.window_handles[0])
    except Exception:
        driver.close()
        driver.switch_to.window(driver.window_handles[0])

# 保存数据的方法
def save_data(title,comapy_name,addresses,experience,job_info):
    try:
        with db.cursor() as cursor:
            # sql语句
            sql = f'insert into job values("{title}","{comapy_name}","{addresses}","{experience}","{job_info}")'
            # 执行sql语句
            cursor.execute(sql)
            # 提交数据
            db.commit()
            print('操作成功')
    except Exception:
        print('操作失败')
        # 操作失败进行回滚
        db.rollback()



if __name__ == '__main__':
    list02 = []
    # 创建5个进程获取页面
    for j in range(1,6):
        m = multiprocessing.Process(target=get_page,args=(j,))
        # 启动进程
        m.start()
        list02.append(m)
    for i in list02:
        i.join()
    for i in lit01:
        print(i)
