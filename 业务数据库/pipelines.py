# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import pymysql

class LianjiaPipeline:
    def open_spider(self,spider):
        self.db = pymysql.connect(user='root',password='1234',database='test05',host='127.0.0.1',port=3306)
        self.cursor = self.db.cursor()
    def process_item(self, item, spider):
        sql = 'insert into zufang values(%s,%s,%s,%s,%s)'
        values = (None,item['title'],item['address'],item['unit_type'],item['area'])
        self.cursor.execute(sql,values)
        self.db.commit()
        # print(item)
        return item

    def close_spider(self,spider):
        self.cursor.close()
        self.db.close()