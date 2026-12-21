import sys; sys.path.insert(0,'src')
from media_transcoding.api import TranscodingAPI
api=TranscodingAPI()
j=api.submit('movie.mp4','hd720',duration_s=120,width=1920,height=1080)
print(api.run_job(j['id'],b'x'*2048))
print(api.report('markdown'))
