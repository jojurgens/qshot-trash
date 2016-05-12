import sys
sys.path.append(r'C:\tank\polly\tank\install\core\python\tank_vendor')
import shotgun_api3.shotgun as api3

URL = 'maya' in sys.executable\
    and 'http://electricputty.shotgunstudio.com' \
    or 'https://electricputty.shotgunstudio.com'

# name and key for ShotGun API scripts.
# Modify the key, and the script name if you've changed it
API_NO_LOG =  ['python_noLog', 'c442cc8a2c8094e94b3674c11ac17caafc1cc023']
API =         ['python_api',   'c209f86d5d166373db0809d9ff94159fd1df1329']


class Shotgun(api3.Shotgun):
    def __init__(self,
                 base_url = URL,
                 script_name = API[0],
                 api_key=API[1], **kwargs):
        super(Shotgun, self).__init__(base_url, script_name, api_key, **kwargs)


if __name__=='__main__':
    sg = Shotgun()
    project = sg.find('Project',
                      [['code', 'is', 'big_buck_bunny']],
                      ['code','project'])
    print project
