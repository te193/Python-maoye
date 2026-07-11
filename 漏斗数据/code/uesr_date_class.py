from public_class import GetData
# 用户路径类
class user_path():
    def __init__(self,data,data_font,data_payment):
        self.data=data
        self.data_font=data_font
        self.data_payment=data_payment



    # 首页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_refund(self):
        dic1={}
        dic2={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['首页']=index_num
        dic2['首页']=0
        df_index_goods_phone,index_goods_num=self.data.get_data_xpath(self.data_font,df_index_phone,path='(index,)+goods_detail')
        dic1['商品详情']=index_goods_num
        dic2['商品详情']=0
        df_index_goods_buy_phone,index_goods_buy_num=self.data.get_data_click1(self.data_font,df_index_goods_phone,page_name2='goods_detail',click_thing2='click_immediate_buy',path='(index,)+goods_detail')
        dic1['立即购买']=index_goods_buy_num
        dic2['立即购买']=0
        df_index_goods_order_phone,index_goods_order_num=self.data.get_data_confirm_order(self.data_font,df_index_goods_buy_phone,path='(index,)+(goods_detail,)+confirm_order')
        dic1['提交支付']=index_goods_order_num
        df_index_goods_order_order_num=self.data.get_data_order_num(self.data_font,df_index_goods_order_phone,self.data_payment,num=1)
        dic2['提交支付']=df_index_goods_order_order_num
        df_index_goods_order_pay_phone,index_goods_order_pay_phone=self.data.get_data_pay_refund(self.data_font,df_index_goods_order_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        dic1['支付完成']=index_goods_order_pay_phone
        df_index_goods_order_pay_order_num=self.data.get_data_order_num(self.data_font,df_index_goods_order_pay_phone,self.data_payment,num=2)
        dic2['支付完成']=df_index_goods_order_pay_order_num
        df_index_goods_order_refund_phone,index_goods_order_refund_phone=self.data.get_data_refund_1(self.data_font,df_index_goods_order_pay_phone,num=1)
        dic1['订单退款']=index_goods_order_refund_phone
        index_goods_order_refund_phone_num=self.data.get_data_refund_1(self.data_font,df_index_goods_order_pay_phone,num=2)
        dic2['订单退款']=index_goods_order_refund_phone_num
        dic3=self.data.save_data(dic1=dic1,sheet_name='首页-退款订单',dic2=dic2)
        return dic3

    # 首页弹窗--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_click_refund(self):
        dict1={}
        dict2={}
        df_index_click_phone,index_click_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_bounce_window')
        dict1['首页弹窗']=index_click_num
        dict2['首页弹窗']=0
        df_index_click_activity_phone,index_click_activity_num=self.data.get_data_xpath(self.data_font,df_index_click_phone,path='index,activity',page_name='activity')
        dict1['活动页']=index_click_activity_num
        dict2['活动页']=0
        df_index_click_activity_goods_phone,index_click_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_click_activity_phone,'index,(activity,)+goods_detail')
        dict1['商品详情']=index_click_activity_goods_num
        dict2['商品详情']=0
        df_index_goods_buy_phone,index_goods_buy_num=self.data.get_data_click(self.data_font,df_index_click_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dict1['立即购买']=index_goods_buy_num
        dict2['立即购买']=0
        df_index_goods_confirm_order,index_goods_confirm_order_num=self.data.get_data_xpath(self.data_font,df_index_goods_buy_phone,page_name='confirm_order',path='index,(activity,)+(goods_detail,)+confirm_order')
        dict1['提交支付']=index_goods_confirm_order_num
        dict2['提交支付']=self.data.get_data_order_num(self.data_font,df_index_goods_confirm_order,self.data_payment,num=1)
        df_index_goods_confirm_pay_order,index_goods_confirm_pay_order_num=self.data.get_data_pay_refund(self.data_font,df_index_goods_confirm_order,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
        dict1['支付完成']=index_goods_confirm_pay_order_num
        dict2['支付完成']=self.data.get_data_order_num(self.data_font,df_index_goods_confirm_pay_order,self.data_payment,num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_index_goods_confirm_pay_order,num=1)
        dict1['订单退款'] = index_goods_order_refund_phone
        dict2['订单退款'] = self.data.get_data_refund_1(self.data_font,df_index_goods_confirm_pay_order,num=2)
        dic3=self.data.save_data(dic1=dict1,sheet_name='首页弹窗-退款订单',dic2=dict2)
        return dic3

    # 分类页--分类列表--分类详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def category_refund(self):
        dic1={}
        dic2={}
        df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
        dic1['分类页']=category_num
        dic2['分类页']=0
        df_category_detail_phone,category_detail_num=self.data.get_data_xpath(self.data_font,df_category_phone,'.*?(category,)+category_detail',page_name='category_detail')
        dic1['分类详情']=category_detail_num
        dic2['分类详情']=0
        df_category_detail_goods_phone,category_detail_goods_num=self.data.get_data_xpath(self.data_font,df_category_detail_phone,path='.*?(category,)+(category_detail,)+goods_detail',page_name='goods_detail')
        dic1['商品详情']=category_detail_goods_num
        dic2['商品详情']=0
        df_category_detail_goods_click_phone,category_detail_click_goods=self.data.get_data_click(self.data_font,df_category_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=category_detail_click_goods
        dic2['立即购买']=0
        df_category_detail_goods_confirm_phone,category_detail_goods_confirm_num=self.data.get_data_xpath(self.data_font,df_category_detail_goods_click_phone,path='.*?(category_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
        dic1['提交支付']=category_detail_goods_confirm_num
        dic2['提交支付']=self.data.get_data_order_num(self.data_font,df_category_detail_goods_confirm_phone,self.data_payment,num=1)
        df_category_detail_goods_confirm_buy_order,category_detail_goods_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_category_detail_goods_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
        dic1['付款完成']=category_detail_goods_confirm_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_category_detail_goods_confirm_buy_order,self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_category_detail_goods_confirm_buy_order,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_category_detail_goods_confirm_buy_order, num=2)
        dic3=self.data.save_data(dic1=dic1,sheet_name='分类页-退款订单',dic2=dic2)
        return dic3

    # 首页--搜索--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_search_refound(self):
        dic1={}
        dic2={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['首页']=index_num
        dic2['首页']=0
        df_index_search_phone,index_search_num=self.data.get_data_xpath(self.data_font,df_index_phone,page_name='hot_search_keywords',path='(index,)+hot_search_keywords')
        dic1['搜索']=index_search_num
        dic2['搜索']=0
        df_index_search_goods_phone,index_search_goods_num=self.data.get_data_xpath(self.data_font,df_index_search_phone,path='(index,)+(hot_search_keywords,)+goods_detail')
        dic1['商品详情']=index_search_goods_num
        dic2['商品详情']=0
        df_index_search_goods_click_phone,index_search_goods_click_num=self.data.get_data_click(self.data_font,df_index_search_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=index_search_goods_click_num
        dic2['立即购买']=0
        df_index_search_goods_click_confirm_phone,index_search_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_index_search_goods_click_phone,path='(index,)+(hot_search_keywords,)+(goods_detail,)+confirm_order')
        dic1['提交支付']=index_search_goods_click_confirm_num
        dic2['提交支付'] = self.data.get_data_order_num(self.data_font, df_index_search_goods_click_confirm_phone,self.data_payment, num=1)
        df_index_search_goods_click_confirm_pay_phone,index_search_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_search_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        dic1['付款完成']=index_search_goods_click_confirm_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_index_search_goods_click_confirm_pay_phone,self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_index_search_goods_click_confirm_pay_phone,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_index_search_goods_click_confirm_pay_phone, num=2)
        return self.data.save_data(dic1=dic1,sheet_name='首页-搜索-退款订单',dic2=dic2)

    # 品牌页--品牌列表--品牌详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def brand_refund(self):
        dic1={}
        dic2={}
        df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='brand')
        dic1['品牌页']=category_num
        dic2['品牌页']=0
        df_brand_detail_phone, brand_detail_num = self.data.get_data_xpath(self.data_font, df_category_phone,'.*?(brand,)+brand_detail',page_name='brand_detail')
        dic1['品牌详情']=brand_detail_num
        dic2['品牌详情']=0
        df_brand_detail_goods_phone, brand_detail_goods_num = self.data.get_data_xpath(self.data_font,df_brand_detail_phone,path='.*?(brand,)+(brand_detail,)+goods_detail')
        dic1['商品详情']=brand_detail_goods_num
        dic2['商品详情']=0
        df_brand_detail_goods_click_phone,brand_detail_goods_click_num=self.data.get_data_click(self.data_font,df_brand_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=brand_detail_goods_click_num
        dic2['立即购买']=0
        df_brand_detail_goods_confirm_phone,brand_detail_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_brand_detail_goods_click_phone,path='.*?(brand,)+(brand_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
        dic1['提交支付']=brand_detail_goods_click_confirm_num
        dic2['提交支付'] = self.data.get_data_order_num(self.data_font, df_brand_detail_goods_confirm_phone,self.data_payment, num=1)
        df_brand_detail_goods_confirm_pay_phone,brand_detail_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_brand_detail_goods_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        dic1['付款完成']=brand_detail_goods_click_confirm_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_brand_detail_goods_confirm_pay_phone,self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_brand_detail_goods_confirm_pay_phone,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_brand_detail_goods_confirm_pay_phone, num=2)
        return self.data.save_data(dic1=dic1,sheet_name='品牌页-退款订单',dic2=dic2)

    # 首页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_activity_refund(self):
        dic1 ={}
        dic2={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['首页']=index_num
        dic2['首页']=0
        df_index_activity_phone,index_activity_num=self.data.get_data_xpath(self.data_font,df_index_phone,path='(index,)+activity',page_name='activity')
        dic1['活动页']=index_activity_num
        dic2['活动页']=0
        df_index_activity_goods_phone,index_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_activity_phone,path='(index,)+(activity,)+goods_detail',page_name='goods_detail')
        dic1['商品详情页']=index_activity_goods_num
        dic2['商品详情页']=0
        df_index_activity_goods_click_phone,index_activity_goods_click_num=self.data.get_data_click(self.data_font,df_index_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=index_activity_goods_click_num
        dic2['立即购买']=0
        df_index_activity_goods_click_confirm_phone,index_activity_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_index_activity_goods_click_phone,path='(index,)+(activity,)+(goods_detail,)+confirm_order')
        dic1['提交支付']=index_activity_goods_click_confirm_num
        dic2['提交支付'] = self.data.get_data_order_num(self.data_font, df_index_activity_goods_click_confirm_phone,self.data_payment, num=1)
        df_index_activity_goods_click_confirm_pay_phone,index_activity_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_activity_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        dic1['付款完成']=index_activity_goods_click_confirm_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_index_activity_goods_click_confirm_pay_phone, self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_index_activity_goods_click_confirm_pay_phone,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_index_activity_goods_click_confirm_pay_phone, num=2)
        return self.data.save_data(dic1=dic1,sheet_name='首页-活动页-退款订单',dic2=dic2)


    # 活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def activity_refund(self):
        dic1={}
        dic2={}
        df_click_activity_phone,click_activity_num=self.data.get_data_first(self.data_font,page_name='activity')
        dic1['活动页']=click_activity_num
        dic2['活动页']=0
        df_click_activity_goods_phone,click_activity_goods_num=self.data.get_data_xpath(self.data_font, df_click_activity_phone,path='.*?(activity,)+goods_detail')
        dic1['商品详情页']=click_activity_goods_num
        dic2['商品详情页']=0
        df_click_activity_goods_buy_phone,click_activity_goods_buy_num=self.data.get_data_click(self.data_font,df_click_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=click_activity_goods_buy_num
        dic2['立即购买']=0
        df_click_activity_goods_confirm_phone,click_activity_goods_confirm_num=self.data.get_data_xpath(self.data_font,df_click_activity_goods_buy_phone,path='.*?(activity,)+(goods_detail,)+confirm_order',page_name='confirm_order')
        dic1['提交支付']=click_activity_goods_confirm_num
        dic2['提交支付'] = self.data.get_data_order_num(self.data_font, df_click_activity_goods_confirm_phone,self.data_payment, num=1)
        df_click_activity_goods_order_pay_phone,click_activity_goods_order_pay_num=self.data.get_data_pay_refund(self.data_font,df_click_activity_goods_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
        dic1['付款完成']=click_activity_goods_order_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_click_activity_goods_order_pay_phone,self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_click_activity_goods_order_pay_phone,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_click_activity_goods_order_pay_phone,num=2)
        return self.data.save_data(dic1=dic1,sheet_name='活动页-退款订单',dic2=dic2)


    # 我的页面--订单列表--订单详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def my_page_refund(self):
        dic1={}
        dic2={}
        df_my_page_phone,my_page_num=self.data.get_data_first(self.data_font,page_name='my_page')
        dic1['我的页面']=my_page_num
        dic2['我的页面']=0
        df_my_order_phone,my_order_num=self.data.get_data_first(self.data_font,page_name='my_order')
        dic1['订单列表']=my_order_num
        dic2['订单列表']=0
        df_my_order_detail_phone,my_order_detail_num=self.data.get_data_xpath(self.data_font,df_my_order_phone,path='(my_page,)+(my_order,)+order_detail',page_name='order_detail')
        dic1['订单详情']=my_order_detail_num
        dic2['订单详情']=0
        df_my_order_detail_goods_phone,my_order_detail_goods_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_phone,path='(my_page,)+(my_order,)+(order_detail,)+goods_detail',page_name='goods_detail')
        dic1['商品详情']=my_order_detail_goods_num
        dic2['商品详情']=0
        df_my_order_detail_goods_click_phone,my_order_detail_goods_click_num=self.data.get_data_click(self.data_font,df_my_order_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
        dic1['立即购买']=my_order_detail_goods_click_num
        dic2['立即购买']=0
        df_my_order_detail_goods_click_confirm_phone,my_order_detail_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_goods_click_phone,path='(my_page,)+(my_order,)+(order_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
        dic1['提交支付']=my_order_detail_goods_click_confirm_num
        dic2['提交支付'] = self.data.get_data_order_num(self.data_font, df_my_order_detail_goods_click_confirm_phone,self.data_payment, num=1)
        df_my_order_detail_goods_click_confirm_pay_phone,my_order_detail_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_my_order_detail_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        dic1['付款完成']=my_order_detail_goods_click_confirm_pay_num
        dic2['付款完成'] = self.data.get_data_order_num(self.data_font, df_my_order_detail_goods_click_confirm_pay_phone,self.data_payment, num=2)
        df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund_1(self.data_font,df_my_order_detail_goods_click_confirm_pay_phone,num=1)
        dic1['订单退款'] = index_goods_order_refund_phone
        dic2['订单退款'] = self.data.get_data_refund_1(self.data_font, df_my_order_detail_goods_click_confirm_pay_phone, num=2)
        return self.data.save_data(dic1=dic1,sheet_name='我的页面-退款订单',dic2=dic2)
