import pymysql
from pymysql.cursors import DictCursor


class QfSql:
    # 连接mysql
    def __init__(
            self,
            host='localhost',
            port=3306,
            user='root',
            password='',
            database='',
            charset='utf8mb4'
            ):
        # db:连接数据库
        self.db = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset=charset,
            autocommit=True
            )

    def __del__(self):
        # 关闭连接
        self.db.close()

    # 新建数据表
    def creat(self,sql):
        return self.__edit(sql)
    # 增

    def insert(self, sql):
        return self.__edit(sql)
    # 删

    def delete(self, sql):
        return self.__edit(sql)
    # 修改

    def edit(self, sql):
        return self.__edit(sql)

    # 封装增删改
    def __edit(self, sql):
        try:
            with self.db.cursor() as cursor:
                cursor.execute(sql)
            # self.db.commit()
            print('操作成功！')
        except Exception as e:
            print(f'操作失败：{e}')
            self.db.rollback()
        else:
            return True
    # 查

    def search(self, sql):
        try:
            with self.db.cursor(DictCursor) as cursor:
                cursor.execute(sql)
                return cursor.fetchall()
        except Exception as e:
            print(f'查询失败{e}')
    # 分页查询

    def search_by_page(self, tablename, page=1, per_page=5):
        try:
            with self.db.cursor(DictCursor) as cursor:
                cursor.execute(
                    f'select * from {tablename} limit {(page-1)*page},{per_page}')
                return cursor.fetchall()
        except Exception as e:
            print(f'查询失败{e}')
