from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app) # ضروري جداً للسماح لموقعك في Netlify بالتحدث مع السيرفر

@app.route('/info', methods=['GET'])
def get_info():
    video_url = request.args.get('url')
    if not video_url:
        return jsonify({"error": "رابط مفقود"}), 400

    # إعدادات yt-dlp لجلب الروابط فقط بدون تحميلها على السيرفر
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'format': 'best',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            formats = []
            
            for f in info['formats']:
                # نختار الجودات التي تحتوي على فيديو وصوت معاً لسهولة التحميل
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    formats.append({
                        'quality': f.get('format_note', 'N/A'),
                        'extension': f.get('ext'),
                        'url': f.get('url'),
                        'size': f.get('filesize_approx', 0)
                    })
            
            return jsonify({
                "title": info.get('title'),
                "thumbnail": info.get('thumbnail'),
                "links": formats[::-1]
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run()