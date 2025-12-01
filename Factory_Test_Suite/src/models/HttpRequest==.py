import requests
import time
import json
class HttpRequest:
    def __init__(self,params=None):
        self.url = None
        self.port = None
        self.params = params
        self.response = None
        self.status_code = None
        self.text = None
        self.station_no = None
        self.SN = None
        self.url_res = "failed"
        self.start_time = time.strftime("%Y%m%d_%H%M%S")
        self.time = time.time()
 
    def post(self,url):
        try:
            self.response = requests.post(url, data=self.params)
            self.status_code = self.response.status_code
            self.text = self.response.text
            
        except requests.exceptions.RequestException as e:
            print(f"error: {e}")
            self.text = None
    def get(self):
        try:
            self.response = requests.get(self.url, params=self.params)
            self.status_code = self.response.status_code
            self.text = self.response.text
        except requests.exceptions.RequestException as e:
            print(f"error: {e}")
            self.text = None
    def put(self):
        try:
            self.response = requests.put(self.url, data=self.params)
            self.status_code = self.response.status_code
            self.text = self.response.text
        except requests.exceptions.RequestException as e:
            print(f"error: {e}")
            self.text = None

    def patch(self):
        try:
            self.response = requests.patch(self.url, data=self.params)
            self.status_code = self.response.status_code
            self.text = self.response.text
        except requests.exceptions.RequestException as e:
            print(f"error: {e}")
            self.text = None
    def head(self):
        try:
            self.response = requests.head(self.url, data=self.params)
            self.status_code = self.response.status_code
            self.text = self.response.text
        except requests.exceptions.RequestException as e:
            print(f"error: {e}")
            self.text = None
    def checkmes(self)->bool:
 
            #"http://10.33.20.134:8033/api/CHKRoute/serial/KIB01MB2520600035/station/K2-3F-S01-FW DL01"

            url = f'http://{self.url}:{self.port}/api/CHKRoute/serial/{self.SN}/station/{self.station_no}'
            print(f"checkmes url: {url}")
            checkmes=HttpRequest(url)
            checkmes.post(url)
 
            if checkmes.status_code==200 :
                mes_res = json.loads( checkmes.text)
                if mes_res=='OK':
                     
                    return True
                else:
                     
                    return False
            else:
                
                 
                return False

    def uploadmes(self)->bool:
        
        # pass: 
        # url_res='passed'  NG: 'failed'

        endtime=time.strftime("%Y%m%d_%H%M%S")
        strattime=self.start_time
            # http://" + MesIP + ":" + port + "/api/2/serial/" + mesphases.serial + "/station/" + STATION_NO+ "/info"
        url = f'http://{self.url}:{self.port}/api/2/serial/{self.SN}/station/{self.station_no}/info'
        print(f"uploadmes url: {url}")
        # print(f"uploadmes params: {self.params}")
        params= {
                "serial": self.SN,
                "start_time":strattime,
                "finish_time":endtime,
                "status": self.url_res,
                "error_code":"",
                "Fix_Num":self.station_no,
                "test_time":str(self.time)
                }
        upload=HttpRequest(url)
        upload.post(url)
        
        if upload.status_code==200 :
            
            return True
        else:
                
            return False
       
if __name__ == "__main__":
   


































    # url = "http://10.32.13.198/bobcat/sfc_response.aspx" # C区
    # url = 'http://10.33.20.134:8033/api/KibeamPVTKB01/CheckIsRoute' #验证用服务器
    '''
    检查是否为当前站点    http://10.33.20.134:8033/api/KibeamPVTKB01/CheckIsRoute  
       params = {
            "SERIALNUMBER": "TESTJT12352",
            "TERMINAL_Name":"KIB01_lens quick check01",
           } 
    过站
    http://10.33.20.134:8033/api/KibeamPVTKB01/CheckSNPass
     params =  { 
    "SERIALNUMBER": "TESTJT12345", 
    "TERMINAL_Name":"KIB01_lens quick check01",  
    "TestCode":"OK"                                     # pass-->OK return info:ok  fail-->NG
    }

    过站含测试信息
    http://10.58.10.15:8990/api/2/serial/TESTJT12345/station/KIB01_Focus test01/info
    params =  { 
    "serial": "TESTJT12345", 
    "start_time": "2025-04-01 00:30:11", 
    "finish_time": "2025-04-01 00:33:22", 
    "status": "passed",   ng-->fail
    "error_code": "", 
    "Fix_Num": "KIB01_Focus test01", 
    "test_time": "191.2062423"

    }

    '''
     
#http://10.33.20.134:8033/api/CHKRoute/serial/NK10POE2513100089/station/SWDL104
    # url = "http://10.33.20.134:8033/api/CHKRoute/serial/KIB01MB2520600035/station/K2-3F-S01-FW DL01" # k区
    # # params = {
    # #     "c": "QUERY_RECORD",
    # #     "sn": "W003202511000562", 
    # #     "p": "unit_process_check",
    # #     "tsid": "WO03_Print_RSN_Label01"
    # # }KIB01MB2520600035
    # # url = 'http://10.33.20.134:8033/api/KibeamPVTKB01/CheckIsRoute' 
    # # params = {
       
    # #         "SERIALNUMBER": "KIB01MB2520600035",
    # #         "TERMINAL_Name":"FW DLO1",
    # # }
    # #"TERMINAL_Name":"CX_link KBD01"
    # hr=HttpRequest(url)
    # hr.post()
    # import json
    # print(hr.status_code)
    # print(type(hr.text))
    # print((hr.text))
    
'''
Ok:

{"code":200,"info":"OK","data":null}

检查站点：
    oK:{"code":200,"info":"OK","data":null}

    NG:{"code":400,"info":"Next:KIB01_lens quick check /Current:KIB01_Focus t","data":null}

error:
{"code":500,"info":"未收到测试结果，请测试后上传","data":null}

'''