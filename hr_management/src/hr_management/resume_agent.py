from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
import uvicorn
import os
import requests
import json
import pdfplumber
import pytesseract
from PIL import Image

app = FastAPI()

HTML_FORM = """
<html>
    <body>
        <h2>Upload Resume PDF</h2>
        <form action="/upload_resume/" enctype="multipart/form-data" method="post">
            <input name="pdf_file" type="file" accept=".pdf"/>
            <input type="submit"/>
        </form>
    </body>
</html>
"""

GEMINI_API_KEY = "AIzaSyD84QybSUrnH__LVVIUUJosdT0DzMnaXb4"

@app.get("/", response_class=HTMLResponse)
async def main():
    return HTML_FORM

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Try text extraction
            page_text = page.extract_text() or ""
            # OCR fallback
            img = page.to_image(resolution=200).original.convert("L")  # grayscale
            # Increase contrast
            img = img.point(lambda x: 0 if x < 180 else 255, '1')
            ocr_text = pytesseract.image_to_string(img)
            # Combine both
            combined = page_text + "\n" + ocr_text
            text += combined
    return text

def call_gemini_api(api_key, resume_text):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    headers = {"Content-Type": "application/json"}
    prompt = (
        "Extract the following fields from this resume text: "
        "Name, College, Tech Skills, Soft Skills, CGPA. "
        "Return the result as a JSON object with these keys."
    )
    data = {
        "contents": [
            {"parts": [{"text": f"{prompt}\n\nResume:\n{resume_text}"}]}
        ]
    }
    response = requests.post(f"{url}?key={api_key}", headers=headers, json=data)
    if response.status_code == 200:
        try:
            text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except Exception as e:
            print("Error parsing Gemini response:", e)
            print("Raw response:", response.text)
            return None
    else:
        print("Gemini API error:", response.text)
        return None

@app.post("/upload_resume/", response_class=HTMLResponse)
async def upload_resume(pdf_file: UploadFile = File(...)):
    pdf_path = f"temp_{pdf_file.filename}"
    with open(pdf_path, "wb") as f:
        f.write(await pdf_file.read())
    resume_text = extract_text_from_pdf(pdf_path)
    os.remove(pdf_path)
    result = call_gemini_api(GEMINI_API_KEY, resume_text)
    # Prepare HTML output
    raw_text_html = f"<pre style='background:#eee;padding:1em;'>{resume_text}</pre>"
    if result:
        name = result.get("Name", "N/A")
        college = result.get("College", "N/A")
        tech_skills = result.get("Tech Skills", "N/A")
        soft_skills = result.get("Soft Skills", "N/A")
        html = f"""
        <html>
            <body>
                <h2>Extracted Resume Data</h2>
                <ul>
                    <li><strong>Name:</strong> {name}</li>
                    <li><strong>College:</strong> {college}</li>
                    <li><strong>Tech Skills:</strong> {tech_skills}</li>
                    <li><strong>Soft Skills:</strong> {soft_skills}</li>
                </ul>
                <h3>Raw Extracted Text (for debugging)</h3>
                {raw_text_html}
                <a href="/">Upload another resume</a>
            </body>
        </html>
        """
    else:
        html = f"""
        <html>
            <body>
                <h2>Error extracting data from resume.</h2>
                <h3>Raw Extracted Text (for debugging)</h3>
                {raw_text_html}
                <a href="/">Try again</a>
            </body>
        </html>
        """
    return HTMLResponse(content=html)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)