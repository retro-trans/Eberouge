"""Outline a readable sans-serif subtitle font; retain frozen cue wording."""
from pathlib import Path
import movie_subtitles as movie
movie.FONT=Path(__file__).resolve().parent/'fonts/noto-sans/NotoSans-SemiBold.ttf'
movie.STYLES['noto13']=dict(size=13,stroke=1,crisp=False,matte=0)
if __name__=='__main__':movie.main()
