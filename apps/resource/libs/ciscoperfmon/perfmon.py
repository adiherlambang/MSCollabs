from zeep import Client, Settings
from zeep.transports import Transport
from zeep.cache import SqliteCache
from zeep.exceptions import Fault
from requests import Session
from requests.auth import HTTPBasicAuth
from zeep.plugins import HistoryPlugin
import os
from pathlib import Path
from lxml import etree
import re
import ssl
from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

ssl._create_default_https_context = ssl._create_unverified_context
disable_warnings(InsecureRequestWarning)

class perfmon(object):
    def __init__(self, username, password, cucm, cucm_port=8443):
        url = f"https://{cucm}:{cucm_port}/perfmonservice2/services/PerfmonService?wsdl"          

        session = Session()
        session.verify= False
        session.auth = HTTPBasicAuth(username,password)
        transport = Transport(cache=SqliteCache(), session=session, timeout=20)
        history = HistoryPlugin()
        perfmon_client = Client(wsdl=url, transport=transport, plugins=[history])

        self._zeep = perfmon_client
        self.username = username
        self.password = password
        # self.wsdl = wsdl
        self.cucm = cucm
        self.history = history
        # self.UUID_PATTERN = re.compile(r"^[\da-f]{8}-([\da-f]{4}-){3}[\da-f]{12}$", re.IGNORECASE)
        self.client = perfmon_client
        
    def openSession(self):
        try:
            perfmon_req = self.client.service.perfmonOpenSession()
            return perfmon_req
        except Exception as e:
            return str(e)
        
    def collectSessionData(self, session):
        try:
            perfmon_req = self.client.service.perfmonCollectSessionData(SessionHandle=session)
            return perfmon_req
        except Exception as e:
            return str(e)
        
    def listCounter(self,host):
        try:
            perfmon_req = self.client.service.perfmonListCounter(Host=host)
            return perfmon_req
        except Exception as e:
            return str(e)
        
    def addCounter(self,session):
        query ={
                'item': [
                    {
                        'Name': {
                            '_value_1': 'CallsAttempted'
                        }
                    },
                ]
        }
        try:
            perfmon_req = self.client.service.perfmonAddCounter(SessionHandle=session,ArrayOfCounter=query)
            return perfmon_req
        except Exception as e:
            return str(e)
        
    def collectCounterData(self,host="198.18.133.3",objectCounter="Cisco Phones"):
        try:
            perfmon_req = self.client.service.perfmonCollectCounterData(Host=host,Object=objectCounter)
            return perfmon_req
        except Exception as e:
            return str(e)
        
    def queryCounterDescription(self):
        try:
            perfmon_req = self.client.service.perfmonQueryCounterDescription(Counter="\\\\198.18.133.3\\Cisco Phones\\CallsAttempted")
            return perfmon_req
        except Exception as e:
            return str(e)