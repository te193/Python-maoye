from public_class import GetData
# 各个广告位类
class activity_path():
    def __init__(self,data,data_font,data_payment,data_ad_code):
        self.data = data
        self.data_font=data_font
        self.data_payment = data_payment
        self.data_ad_code = data_ad_code

    # def category_activity_refund(self):
    #     dic1={}
    #     dic2={}
    #     df_category_phone,category_num=self.data.ad_click(self.data_font,self.data_ad_code,advertising='149914')
    #     # df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
    #     dic1['分类页']=category_num
    #     dic2['分类页']=0
    #     dic3,dic4=dic1.copy(),dic2.copy()
    #     dic5,dic6=self.data.activity_clearn(self.data_font,df_category_phone,self.data_payment,dic1=dic1,page_name='category',dic2=dic2)
    #     data_zong=self.data.save_data(dic1=dic5,dic2=dic6,sheet_name='分类详情页广告')
    #     dic7,dic8=self.data.activity_cart_clearn(self.data_font,df_category_phone,self.data_payment,dic1=dic3,page_name='category',dic2=dic4)
    #     data_zong_cart=self.data.save_data(dic1=dic7,dic2=dic8,sheet_name='分类详情页广告_购物车')
    #     return data_zong,data_zong_cart
    #
    # # 我的页面--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    # def my_page_activity_refund(self):
    #     dic1={}
    #     dic2={}
    #     df_my_page_phone, my_page_num = self.data.ad_click(self.data_font, self.data_ad_code, advertising='131781')
    #     # df_my_page_phone, my_page_num = self.data.get_data_first(self.data_font, page_name='my_page')
    #     dic1['我的页面'] = my_page_num
    #     dic2['我的页面']=0
    #     dic3, dic4 = dic1.copy(), dic2.copy()
    #     dic5,dic6=self.data.activity_clearn(self.data_font,df_my_page_phone,self.data_payment,dic1=dic1,page_name='my_page',dic2=dic2)
    #     data_zong=self.data.save_data(dic1=dic5,dic2=dic6,sheet_name='我的页面广告位')
    #     dic7, dic8 = self.data.activity_cart_clearn(self.data_font, df_my_page_phone, self.data_payment, dic1=dic3,
    #                                            page_name='my_page', dic2=dic4)
    #     data_zong_cart = self.data.save_data(dic1=dic7, dic2=dic8, sheet_name='我的页面广告位_购物车')
    #     return data_zong,data_zong_cart
    #
    # # 支付结果页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    # def pay_result_activity_refund(self):
    #     dic1={}
    #     dic2={}
    #     df_pay_result_phone, pay_result_num = self.data.ad_click(self.data_font, self.data_ad_code, advertising='119594')
    #     # df_pay_result_phone,pay_result_num=self.data.get_data_first(self.data_font, page_name='pay_result_list')
    #     dic1['支付结果页']=pay_result_num
    #     dic2['支付结果页']=0
    #     dic3, dic4 = dic1.copy(), dic2.copy()
    #     dic5,dic6=self.data.activity_clearn(self.data_font,df_pay_result_phone,self.data_payment,dic1=dic1,page_name='pay_result_list',dic2=dic2)
    #     data_zong=self.data.save_data(dic1=dic5,dic2=dic6,sheet_name='支付结果页广告位')
    #     dic7, dic8 = self.data.activity_cart_clearn(self.data_font, df_pay_result_phone, self.data_payment, dic1=dic3,
    #                                            page_name='pay_result_list', dic2=dic4)
    #     data_zong_cart = self.data.save_data(dic1=dic7, dic2=dic8, sheet_name='支付结果页广告位_购物车')
    #     return data_zong,data_zong_cart
    #     pass
    #
    # # 品牌详情页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    # def brand_detail_activity_refund(self):
    #     dic1={}
    #     dic2={}
    #     df_brand_detail_phone,brand_detail_num = self.data.ad_click(self.data_font, self.data_ad_code,
    #                                                              advertising='158551')
    #     # df_brand_detail_phone,brand_detail_num=self.data.get_data_first(self.data_font,page_name='brand_detail')
    #     dic1['品牌详情']=brand_detail_num
    #     dic2['品牌详情']=0
    #     dic3, dic4 = dic1.copy(), dic2.copy()
    #     dic5,dic6=self.data.activity_clearn(self.data_font,df_brand_detail_phone,self.data_payment,dic1=dic1,page_name='brand_detail',dic2=dic2)
    #     data_zong=self.data.save_data(dic1=dic5,dic2=dic6,sheet_name='品牌详情广告页')
    #     dic7, dic8 = self.data.activity_cart_clearn(self.data_font, df_brand_detail_phone, self.data_payment, dic1=dic3,page_name='brand_detail', dic2=dic4)
    #     data_zong_cart = self.data.save_data(dic1=dic7, dic2=dic8, sheet_name='品牌详情广告页_购物车')
    #     return data_zong,data_zong_cart
    #
    # # 首页--点击轮播图--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    # def index_rotation_activity_refund(self):
    #     dic1={}
    #     dic2={}
    #     df_click_rotation_banner_phone, click_rotation_banner_num = self.data.ad_click(self.data_font, self.data_ad_code,advertising='165250')
    #     # df_click_rotation_banner_phone,click_rotation_banner_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_rotation_banner')
    #     dic1['首页弹窗']=click_rotation_banner_num
    #     dic2['首页弹窗']=0
    #     dic7=dic1.copy()
    #     dic8=dic2.copy()
    #     dic3,dic4=self.data.activity_clearn(self.data_font,df_click_rotation_banner_phone,self.data_payment,dic1=dic1,page_name='index',dic2=dic2)
    #     df_zong=self.data.save_data(dic1=dic3,dic2=dic4,sheet_name='首页弹窗')
    #     dic5, dic6 = self.data.activity_cart_clearn(self.data_font, df_click_rotation_banner_phone, self.data_payment,dic1=dic7, page_name='index', dic2=dic8)
    #     df_zong_cart = self.data.save_data(dic1=dic5, dic2=dic6, sheet_name='首页弹窗_购物车')
    #     return df_zong,df_zong_cart
    #
    # # 首页--点击轮播图--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    # def cart_activity_refund(self):
    #     dic1 = {}
    #     dic2 = {}
    #     df_cart_banner_phone, cart_banner_num = self.data.ad_click(self.data_font,self.data_ad_code,advertising='107164')
    #     # df_click_rotation_banner_phone,click_rotation_banner_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_rotation_banner')
    #     dic1['首页弹窗'] = cart_banner_num
    #     dic2['首页弹窗'] = 0
    #     dic7 = dic1.copy()
    #     dic8 = dic2.copy()
    #     dic3, dic4 = self.data.activity_clearn(self.data_font, df_cart_banner_phone, self.data_payment,dic1=dic1, page_name='cart', dic2=dic2)
    #     df_zong = self.data.save_data(dic1=dic3, dic2=dic4, sheet_name='购物车广告位')
    #     dic5, dic6 = self.data.activity_cart_clearn(self.data_font, df_cart_banner_phone,self.data_payment, dic1=dic7, page_name='cart', dic2=dic8)
    #     df_zong_cart = self.data.save_data(dic1=dic5, dic2=dic6, sheet_name='购物车广告位_购物车')
    #     return df_zong, df_zong_cart

    def activity_refund(self,advertising='',page_name='',sheet_name='',ad_model=''):
        dic1 = {}
        dic2 = {}
        df_activity_banner_phone,activity_banner_num = self.data.ad_click(self.data_font, self.data_ad_code,advertising=advertising)
        dic1[ad_model] = activity_banner_num
        dic2[ad_model] = 0
        dic7 = dic1.copy()
        dic8 = dic2.copy()
        dic3, dic4 = self.data.activity_clearn(self.data_font, df_activity_banner_phone, self.data_payment, dic1=dic1,page_name=page_name, dic2=dic2)
        df_zong = self.data.save_data(dic1=dic3, dic2=dic4, sheet_name=sheet_name)
        dic5, dic6 = self.data.activity_cart_clearn(self.data_font, df_activity_banner_phone, self.data_payment, dic1=dic7,page_name=page_name, dic2=dic8)
        df_zong_cart = self.data.save_data(dic1=dic5, dic2=dic6, sheet_name=f'{sheet_name}_购物车')
        return df_zong, df_zong_cart


