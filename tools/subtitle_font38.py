"""Pin an OFL subtitle font and rebuild existing native movie captions."""
import argparse,hashlib,json,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'tools/fonts/noto-sans'
COMMIT='ffebf8c1ee449e544955a7e813c54f9b73848eac'
BASE='https://raw.githubusercontent.com/notofonts/noto-fonts/'+COMMIT+'/'
FILES={'NotoSans-SemiBold.ttf':'hinted/ttf/NotoSans/NotoSans-SemiBold.ttf','OFL.txt':'LICENSE'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
 print(json.dumps({'family':'Noto Sans SemiBold','commit':COMMIT,'destination':str(FOLDER),'files':FILES,'subtitle_style':'13px antialiased white, black outline1; unchanged source wording/timing and native STR extents.'},indent=2))
 if not a.write:return
 assert not FOLDER.exists();FOLDER.mkdir(parents=True);rows=[]
 for name,source in FILES.items():
  data=urllib.request.urlopen(BASE+source).read();(FOLDER/name).write_bytes(data);rows.append({'file':name,'url':BASE+source,'sha256':hashlib.sha256(data).hexdigest()})
 assert b'SIL OPEN FONT LICENSE' in (FOLDER/'OFL.txt').read_bytes()
 (FOLDER/'upstream.json').write_text(json.dumps({'family':'Noto Sans SemiBold','commit':COMMIT,'files':rows},indent=2)+'\n')
if __name__=='__main__':main()
