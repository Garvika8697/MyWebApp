from flask import Flask, render_template, request, send_file
import yt_dlp
import os
import io

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        video_url = request.form['video_url']
        
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': '%(id)s.%(ext)s',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                }],
                'noplaylist': True, # Ensures only single video is downloaded
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=True)
                original_filename = f"{info['id']}.mp3"
                
                safe_title = "".join([c for c in info.get('title', 'audio') if c.isalpha() or c.isdigit() or c==' ']).rstrip()
                download_name = f"{safe_title}.mp3"

            buffer = io.BytesIO()
            with open(original_filename, 'rb') as f:
                buffer.write(f.read())
            
            os.remove(original_filename)

            buffer.seek(0)
            
            return send_file(
                buffer,
                as_attachment=True,
                download_name=download_name,
                mimetype='audio/mpeg'
            )
            
        except Exception as e:
            return f"<h1>Error</h1><p>Ek galti ho gayi: {e}</p>"

    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)