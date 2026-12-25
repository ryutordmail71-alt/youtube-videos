import subprocess,json,time,urllib.parse,sys
UA='charumera-video/1.0 (https://github.com/ryutordmail71-alt/youtube-videos)'
def api(p):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode({**p,'format':'json'})
    for k in range(8):
        r=subprocess.run(['curl','-sS','-m','25','-A',UA,u],capture_output=True,text=True).stdout
        try: return json.loads(r)
        except Exception: time.sleep(6)
    return None
if __name__=='__main__':
    for q in sys.argv[1:]:
        d=api({'action':'query','generator':'search','gsrsearch':q+' filetype:video','gsrnamespace':6,'gsrlimit':12,'prop':'videoinfo','viprop':'url|size|extmetadata|mime','viextmetadatafilter':'LicenseShortName|Artist'})
        print('##',q, 'FAIL' if d is None else '')
        for p in ((d or {}).get('query',{}).get('pages',{}) or {}).values():
            v=p['videoinfo'][0]; m=v.get('extmetadata',{})
            print(p['title'][5:85],'|',m.get('LicenseShortName',{}).get('value'),'|',v['width'],'x',v['height'],'|',round(v.get('duration',0)),'s |',v['url'])
