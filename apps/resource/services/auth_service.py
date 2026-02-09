from apps.ms_collabs import MScollabs_apps
import tkinter as tk
from apps.resource.libs.ciscoaxl import axl
from apps.resource.libs.ciscoperfmon import perfmon
import json

class AuthService():
    def __init__(self,master):
        self.app = None
        self.master = master
    
    def perfmon_openSession(self,ip, username, password):
        try:
            self.perfmon = perfmon(cucm=ip, username=username, password=password)
            session = self.perfmon.openSession()
            # addCounterData = self.perfmon.addCounter(session=session)
            addCounter = self.perfmon.collectSessionData(session=session)
            collectSessionData = self.perfmon.collectCounterData()
            print(collectSessionData)
            readQueryCounter = self.perfmon.queryCounterDescription()
            return{
                'responseCode': 0,
                'data': readQueryCounter
            }
        except Exception as e:
            return {
                'responseCode': 1,
                'data': str(e)
            }
            
    def listCounterData(self,ip, username, password):
        try:
            self.perfmon = perfmon(cucm=ip, username=username, password=password)
            self.listNode = axl(cucm=ip, username=username, password=password, cucm_version="11.5")
            listNode = self.listNode.get_listProcessNode()
            # print(listNode)
            # for node in listNode['return']['processNode']:
            #     if node['name'] == "EnterpriseWideData":
            #         pass
            #     else:
            #         print(node['name'])
            #         listCounterData = self.perfmon.listCounter(host=node['name'])
            listCounterData = self.perfmon.listCounter(host='198.18.133.3')
            return{
                'responseCode': 0,
                'data': listCounterData
            }
        except Exception as e:
            return {
                'responseCode': 1,
                'data': str(e)
            }
            
    # def perfmon_get(self,ip, username, password):
    #     try:
    #         self.perfmon = perfmon(cucm=ip, username=username, password=password)
    #         session = self.perfmon.openSession()
    #         collectSessionData = self.perfmon.collectSessionData(session=session)
    #         return{
    #             'responseCode': 0,
    #             'data': collectSessionData
    #         }
    #     except Exception as e:
    #         return {
    #             'responseCode': 1,
    #             'data': str(e)
    #         }
            