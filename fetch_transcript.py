from langchain_community.document_loaders import YoutubeLoader

def get_youtube_transcript(video_url: str) -> str:
    """
    Fetches the transcript of a YouTube video using LangChain's YoutubeLoader.
    """
    try:
        # LangChain handles extracting the video ID from various YouTube URL formats
        loader = YoutubeLoader.from_youtube_url(
            video_url,
            add_video_info=False,
            language=["en", "en-US"] # Defaults to English; add more if needed
        )
        
        # Load returns a list of Document objects
        docs = loader.load()
        
        if not docs:
            return ""
            
        # Combine the page_content of all returned documents into a single string
        transcript = " ".join([doc.page_content for doc in docs])
        return transcript
        
    except Exception as e:
        raise Exception(f"Failed to fetch transcript: {str(e)}")