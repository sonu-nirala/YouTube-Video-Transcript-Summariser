import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load the environment variables from the .env file
load_dotenv()

def summarize_transcript(transcript: str) -> str:
    """
    Summarizes the transcript using Gemini and a LangChain prompt template.
    """
    if not transcript:
        return "No transcript available to summarize."
        
    # LangChain automatically looks for the GOOGLE_API_KEY environment variable
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0.3,          
    )
    
    template = """
    You are an expert content summarizer. Please read the following video transcript 
    and provide a concise, comprehensive summary of the main points.
    
    Transcript:
    {transcript}
    
    Summary:
    """
    
    prompt = PromptTemplate(
        input_variables=["transcript"],
        template=template
    )
    
    chain = prompt | llm | StrOutputParser()
    
    try:
        summary = chain.invoke({"transcript": transcript})
        return summary
    except Exception as e:
        raise Exception(f"Failed to generate summary: {str(e)}")