"""Re-render existing subtitle wording in Fusion Pixel12; source cues stay frozen."""
import movie_subtitles as movie
import fusion_font
movie.FONT=__import__('pathlib').Path(fusion_font.native(12).path)
movie.STYLES['fusion12']=dict(size=12,stroke=1,crisp=True,matte=0)
if __name__=='__main__':movie.main()
