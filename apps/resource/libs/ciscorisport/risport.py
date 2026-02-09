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

class risport(object):
    def __init__(self, username, password, cucm, cucm_port=8443):
        url = f"https://{cucm}:{cucm_port}/realtimeservice2/services/RISService70?wsdl"          

        session = Session()
        session.verify= False
        session.auth = HTTPBasicAuth(username,password)
        transport = Transport(cache=SqliteCache(), session=session, timeout=20)
        history = HistoryPlugin()
        risport_client = Client(wsdl=url, transport=transport, plugins=[history])

        self._zeep = risport_client
        self.username = username
        self.password = password
        # self.wsdl = wsdl
        self.cucm = cucm
        self.history = history
        # self.UUID_PATTERN = re.compile(r"^[\da-f]{8}-([\da-f]{4}-){3}[\da-f]{12}$", re.IGNORECASE)
        self.client = risport_client

    def get_PhoneDetails(self,name):
        details={}
        StateInfo=''
        CmSelectionCriteria = {
            'MaxReturnedDevices': 1,
            'DeviceClass': 'Any',
            'Model': 255,
            'SelectBy': 'Name',
            'SelectItems': {'item': name}
        }
        try:
            # Create a request message for 'selectCmDevice' operation
            ris_request = self.client.service.selectCmDevice(
                CmSelectionCriteria=CmSelectionCriteria, StateInfo=StateInfo
            )
            if hasattr(ris_request.SelectCmDeviceResult.CmNodes, 'item'):
                cucmGroup = ris_request.SelectCmDeviceResult.CmNodes.item
                if cucmGroup :
                    # print(cucmGroup)
                    for byNodedevice in cucmGroup:
                        devices = byNodedevice.CmDevices.item
                        # print(devices)
                        
                        for device in devices:
                            details['model']=device.Model
                            details['status']=device.Status
                            if device.IPAddress:
                                for deviceIP in device.IPAddress.item:
                                    details['ipaddress']=deviceIP.IP
                            else:
                                details['ipaddress']="None"
                            if details['model']==635:
                                details['extension']="None"
                            else:
                                details['extension']=device.DirNumber
                else:
                    details['model']="None"
                    details['status']="None"
                    details['ipaddress']="None"
                    details['extension']="None"
            else:
                details['model']="None"
                details['status']="None"
                details['ipaddress']="None"
                details['extension']="None"
            return details
        except Fault:
            for item in [self.history.last_sent, self.history.last_received]:
                print(etree.tostring(item["envelope"], encoding="unicode", pretty_print=True))