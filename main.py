from fastapi import FastAPI, UploadFile, File,HTTPException
from fastapi.responses import HTMLResponse
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
async def upload_form():
    return """
    <html>
        <head><title>Resume Analyzer</title></head>
        <body>
            <h2>Upload Resume for ATS Analysis</h2>
            <form action="/data" method="post" enctype="multipart/form-data">
                <input type="file" name="file" accept=".txt,.pdf"/>
                <input type="submit" value="Analyze Resume"/>
            </form>
        </body>
    </html>
    """

@app.post("/data", response_class=HTMLResponse)
async def analyze_resume(file: UploadFile):
    
    try:
        content = await file.read()
        text = content.decode("utf-8", errors="ignore")

        model = genai.GenerativeModel("gemini-flash-latest")
        prompt = f"""
        You are an ATS (Applicant Tracking System) evaluator.
        Analyze the following resume text:
        {text}
        Provide:
        - ATS score (0–100) based on keyword match, clarity, and relevance
        - Key strengths
        - Potential weaknesses
        - Suggested job roles
        - Improvements to make resume stronger
        """

        response = model.generate_content(prompt)

        return f"""
        <html>
            <head><title>ATS Resume Analysis</title></head>
            <body>
                <h2>Analysis for {file.filename}</h2>
                <p>{response.text}</p>
                <a href="/">Upload another resume</a>
            </body>
        </html>
        """
    except Exception as e:
        raise HTTPException(status_code=500,detail=str(e))