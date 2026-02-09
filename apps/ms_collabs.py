from .resource.libs.ciscoaxl import axl
from .resource.libs.ciscorisport.risport import risport
import requests
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from zeep.exceptions import Fault
# from decouple import config


class MScollabs_apps:

    def __init__(self, ip: str, username: str, password: str, version: str):
        """
        Initialize the MscollabsApps class.

        Parameters:
            ip (str): The IP address CAll Manager.
            username (str): The username AXL Call Manager.
            password (str): The password AXL Call Manager.
            version (str): The Version  Call Manager.
        """
        self.axluser = username
        self.axlpassword = password
        self.cucmhost = ip
        self.version = version
        
        cucm_axl = axl(username=self.axluser,password=self.axlpassword,cucm=self.cucmhost,cucm_version=self.version)
        cucm_risport = risport(username=self.axluser,password=self.axlpassword,cucm=self.cucmhost)
        
        self.cucm_axl = cucm_axl
        self.cucm_risport = cucm_risport
        
        # print(self.cucm_axl.result_login)
        
    def authenticate(self):
        try:
            result = self.cucm_axl.get_listProcessNode()
            return {
                'responseCode': 0,
                'data': result
            }
        except Fault as e:
            return {
                'responseCode': 1,
                'data': str(e)
            }                   
    
    def fetch_device_details(self, device):
        arrayExtension = []
        new_data={}
        new_data['name']=device.name
        new_data['protocol']=device.protocol
        new_data['css']=device.callingSearchSpaceName['_value_1']
        realTimeDeviceStatus = self.cucm_risport.get_PhoneDetails(device.name)
        getDetailsPhone = self.cucm_axl.get_phone(name=device.name)
        new_data['dp']=getDetailsPhone.devicePoolName['_value_1']
        new_data['ip'] = realTimeDeviceStatus['ipaddress']
        if getDetailsPhone['lines'] == None:
            new_data['extension'] = "None"
        else:                  
            extension = getDetailsPhone['lines']['line']
            # print(extension)
            if len(extension) > 0:
                for dirNumber in extension:
                    arrayExtension.append(str(dirNumber['dirn']['pattern']))
                    new_data['extension'] = ', '.join(arrayExtension) 
            else:
                new_data['extension'] = extension['dirn']['pattern']
        new_data['model'] = getDetailsPhone['model']
        if realTimeDeviceStatus['status']=='None':
            new_data['status'] = "None"
        else:
            deviceStatus = realTimeDeviceStatus['status']
            new_data['status'] = deviceStatus[0].upper() + deviceStatus[1:].lower()
            
        return new_data
        
    def getInventoryPhone(self):
        """
        Get List Inventory devices from server.
        """           
        result=[]
        try:
            getPhone = self.cucm_axl.get_phones()
            # print(getPhone)
            with ThreadPoolExecutor(max_workers=50) as executor:
                # Create a future for each device fetch
                futures = {executor.submit(self.fetch_device_details, device): device for device in getPhone}

                for future in as_completed(futures):
                    try:
                        # print(future.result())
                        new_data = future.result()
                        result.append(new_data)
                    except Exception as exc:
                        return {
                            'responseCode': 1,
                            'data': f"Error : Get an error during fetching the data, Please try Again"
                        }
                        
            sorted_result = sorted(result, key=lambda x: x['name'])
            return {
                'responseCode': 0,
                'data': sorted_result
            }
        except Exception as e:
            return {
                'responseCode': 1,
                'data': f"Error : Get an error during fetching the data, Please try Again"
            }
        
    def modelname(self,modelnum=0):
        if modelnum == 336: return('Third-party SIP Device')
        elif modelnum == 503: return('Cisco Jabber')
        elif modelnum == 592: return('Cisco 3905')
        elif modelnum == 36213: return('Cisco 7811')
        elif modelnum == 621: return('Cisco 7821')
        elif modelnum == 623: return('Cisco 7861')
        elif modelnum == 683: return('Cisco 8841')
        elif modelnum == 685: return('Cisco 8861')
        elif modelnum == 495: return('Cisco 6921')
        elif modelnum == 497: return('Cisco 6961')
        elif modelnum == 622: return('Cisco 7841')
        elif modelnum == 307: return('Cisco 7911')
        elif modelnum == 115: return('Cisco 7941')
        elif modelnum == 434: return('Cisco 7942')
        elif modelnum == 435: return('Cisco 7945')
        elif modelnum == 365: return('Cisco 7921')
        elif modelnum == 484: return('Cisco 7925')
        elif modelnum == 431: return('Cisco 7937')
        elif modelnum == 30019: return('Cisco 7936 Conference')
        elif modelnum == 30007: return('Cisco 7912')
        elif modelnum == 36255: return('Cisco Spark')
        else:
            print('Undefined model name: {}'.format(modelnum))
            return modelnum
        
    def gethtml(self,url):
        try:
            r = requests.get(url, timeout = 6)
            r.encoding = 'utf-8'
            out = r.text
        except:
            return('No connect')
        return out
    
    def extract_sn(self,ip, model):
        out = {'ip': ip, 'model': model}
        weburl = ''
        sn_regex = ''
        sn = ''
        if (model == 'Cisco 7811') or (model == 'Cisco 7861'):
            weburl = 'http://{}/CGI/Java/Serviceability'.format(ip)
            sn_regex = r'</TD><TD><B>([A-Z]{3}\w{8})</B></TD>'
        elif model == 'Cisco 3905':
            weburl = 'http://{}/Device_Information.html'.format(ip)
            sn_regex = r'<td><p><b>([A-Z]{3}\w{8})</b></p></td>'
        elif (model == 'Cisco 6961') or (model == 'Cisco 6921'):
            weburl = 'http://{}'.format(ip)
            sn_regex = r'</TD><TD><strong>([A-Z]{3}\w{8})</strong></TD>'
        else:
            weburl = 'http://{}'.format(ip)
            sn_regex = r'</TD><TD><B>([A-Z]{3}\w{8})</B></TD>'

        if (model == 'Cisco Jabber') or (model == 'Third-party SIP Device'):
            sn = 'Not supported'
        else:
            html = self.gethtml(weburl)
            try:
                sn = re.search(sn_regex, html)[1]
            except:
                sn = 'No SN found'
        out['sn'] = sn
        return(out)