import pymysql
from pymysql.cursors import DictCursor


class SqlMoudle:
    # 连接数据库
    def __init__(self,
                 host='localhost',
                 port=3306,
                 user='root',
                 password='',
                 database='',
                 charset='utf8'):
        self.db = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset=charset,
            autocommit=True)

    def __del__(self):
        self.db.close()

    def creat(self,sql):
        return self.__edit(sql)
    # 插入方法：
    def add(self,sql):
        return self.__edit(sql)
    # 删除方法：

    def delete(self, sql):
        return self.__edit(sql)
    # 修改方法：

    def update(self, sql):
        return self.__edit(sql)


    # 封装修改的方法
    def __edit(self,sql):
        try:
            with self.db.cursor() as cursor:
                cursor.execute(sql)
            print('操作成功')
        except Exception as e:
            print(f'操作失败:{e}')
            self.db.rollback()

    # 查询方法：
    def search(self,sql):
        try:
            with self.db.cursor(DictCursor) as cursor:
                cursor.execute(sql)
                return cursor.fetchall()
        except Exception as e:
            print(f'出错了。。。。{e}')

  # 分页查询
    def search_by_page(self, tablename, page=1, per_page=5):
        try:
            with self.db.cursor(DictCursor) as cursor:
                cursor.execute(
                    f'select * from {tablename} limit {(page-1)*page},{per_page}')
                return cursor.fetchall()
        except Exception as e:
            print(f'查询失败{e}')
