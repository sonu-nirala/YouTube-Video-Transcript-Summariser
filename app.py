import os
from flask import Flask, request, jsonify, session, render_template
from fetch_transcript import get_youtube_transcript
from summariser import summarize_transcript

app = Flask(__name__)

# A secret key is REQUIRED to use Flask sessions. 
# In production, keep this hidden in your .env file.
app.secret_key = os.getenv("FLASK_SECRET_KEY", "super_secret_pipeline_key_123")

@app.route('/')
def home():
    """
    Renders the beautiful frontend UI dashboard.
    """
    return render_template('index.html')


@app.route('/transcript', methods=['GET', 'POST'])
def transcript_api():
    """
    Step 1 in the pipeline.
    Fetches and caches the transcript.
    """
    url = ""
    if request.method == 'POST':
        if request.is_json:
            url = request.json.get('url', '')
        else:
            url = request.form.get('url', '')
    else:
        url = request.args.get('url', '')
        
    if not url:
        return jsonify({
            "status": "awaiting_input",
            "prompt": "Please enter your YouTube URL."
        }), 400
        
    try:
        transcript = get_youtube_transcript(url)
        if not transcript:
            return jsonify({
                "status": "error",
                "error": "Could not retrieve transcript for this video."
            }), 404
            
        # Store the data inside the session pipeline
        session['pipeline_transcript'] = transcript
        session['pipeline_url'] = url
        
        return jsonify({
            "status": "success",
            "message": "Transcript successfully loaded into the pipeline!",
            "url": url,
            "transcript": transcript,
            "next_step": "Now hit the /summary endpoint to generate your summary."
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


@app.route('/summary', methods=['GET', 'POST'])
def summary_api():
    """
    Step 2 in the pipeline.
    Reads the cached transcript and summarizes it.
    """
    transcript = ""
    url = ""
    
    if request.method == 'POST' and request.is_json:
        transcript = request.json.get('transcript', '')
        url = request.json.get('url', '')
        
    if not transcript:
        transcript = session.get('pipeline_transcript')
        url = session.get('pipeline_url')
    
    if not transcript:
        return jsonify({
            "status": "error",
            "error": "The pipeline is empty. You must either POST the transcript as JSON or hit the /transcript endpoint first."
        }), 400
        
    try:
        # Run the transcript through the Gemini LangChain summarizer
        final_summary = summarize_transcript(transcript)
        
        return jsonify({
            "status": "completed",
            "url": url,
            "summary": final_summary
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


if __name__ == '__main__':
    if not os.getenv("GOOGLE_API_KEY"):
        print("WARNING: GOOGLE_API_KEY is missing from your environment/dotenv file!")
        
    app.run(debug=True)