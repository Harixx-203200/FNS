import yt_dlp

url = "https://youtu.be/EZK89ivEOdk?si=K4KKRMSfQwOIlB4g"

try:
    with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
        info = ydl.extract_info(url, download=False)
        print("Title:", info["title"])
except Exception as e:
    print("Error:", e)