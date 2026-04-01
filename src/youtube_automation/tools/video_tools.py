import os
import requests
import asyncio
import edge_tts
from crewai.tools import tool

# Upewniamy się, że folder na gotowe filmy i dźwięki istnieje
os.makedirs("output", exist_ok=True)

@tool("Pexels Video Downloader")
def download_pexels_video(query: str) -> str:
    """
    Użyj tego narzędzia, aby pobrać pionowe wideo z Pexels.
    Wejście: zapytanie w języku ANGIELSKIM (np. 'dark forest', 'ancient pyramid').
    Zwraca: Ścieżkę do pobranego pliku .mp4.
    """
    print(f"🎬 Szukam wideo dla hasła: {query}...")
    api_key = os.getenv("PEXELS_API_KEY")
    
    if not api_key:
        return "Błąd: Brak klucza PEXELS_API_KEY w pliku .env!"

    # Zwróć uwagę na 'orientation=portrait' - szukamy tylko pionowych filmów pod Shorts!
    url = f"https://api.pexels.com/videos/search?query={query}&per_page=1&orientation=portrait"
    headers = {"Authorization": api_key}
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if data.get('videos'):
            # Wyciągamy najwyższą jakość (często HD)
            video_url = data['videos'][0]['video_files'][0]['link']
            safe_query = query.replace(" ", "_").lower()
            filepath = f"output/scena_{safe_query}.mp4"
            
            # Pobieranie pliku
            vid_data = requests.get(video_url).content
            with open(filepath, "wb") as f:
                f.write(vid_data)
            print(f"✅ Sukces: Pobrano {filepath}")
            return filepath
            
    return f"Błąd: Nie znaleziono wideo dla zapytania '{query}'."

@tool("Edge TTS Voice Generator")
def generate_voiceover(text: str) -> str:
    """
    Użyj tego narzędzia, aby wygenerować głos lektora z tekstu.
    Wejście: Tekst do przeczytania (najlepiej po polsku).
    Zwraca: Ścieżkę do pliku .mp3.
    """
    print("🎙️ Generuję głos lektora...")
    output_file = "output/voiceover.mp3"
    # Używamy darmowego, świetnie brzmiącego polskiego głosu od Microsoftu
    voice = "pl-PL-MarekNeural" 
    
    # Edge-TTS działa asynchronicznie, więc musimy to "opakować"
    async def _generate():
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)
        
    asyncio.run(_generate())
    print(f"✅ Sukces: Głos zapisany w {output_file}")
    return output_file

@tool("Merge Video and Audio")
def merge_video_audio(video_path: str, audio_path: str) -> str:
    """
    Użyj tego narzędzia, aby złożyć pobrane wideo i wygenerowany dźwięk (voiceover) w gotowy film Shorts.
    Wejście: Ścieżka do wideo (.mp4) oraz ścieżka do audio (.mp3).
    Zwraca: Ścieżkę do gotowego filmu .mp4.
    """
    print(f"🎞️ Łączę wideo {video_path} z dźwiękiem {audio_path}...")
    output_file = "output/final_short.mp4"
    
    try:
        from moviepy.editor import VideoFileClip, AudioFileClip
        import moviepy.video.fx.all as vfx
        
        audio = AudioFileClip(audio_path)
        video = VideoFileClip(video_path)
        
        if video.duration < audio.duration:
            video = video.fx(vfx.loop, duration=audio.duration)
        else:
            video = video.subclip(0, audio.duration)
            
        final_video = video.set_audio(audio)
        final_video.write_videofile(
            output_file, 
            fps=30, 
            codec="libx264", 
            audio_codec="aac"
        )
        
        audio.close()
        video.close()
        final_video.close()
        
        print(f"✅ Sukces: Gotowy film zapisany w {output_file}")
        return output_file
    except Exception as e:
        return f"Błąd podczas scalania wideo: {e}"