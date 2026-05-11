from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from translation_service import translation_service
import asyncio

app = FastAPI(title="Translator API")

# Setup CORS to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the Vite frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranslationRequest(BaseModel):
    text: str
    source_lang: str
    target_lang: str

@app.on_event("startup")
async def startup_event():
    # Load model in a background thread to not block the server startup completely
    # In a real scenario, this might take a while
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, translation_service.load_model)

@app.get("/")
def read_root():
    return {"status": "Translation API is running", "model_loaded": translation_service.is_loaded}

@app.post("/translate")
def translate(request: TranslationRequest):
    if not request.text:
        raise HTTPException(status_code=400, detail="Text to translate is required")
    
    try:
        translated = translation_service.translate(
            text=request.text,
            source_lang=request.source_lang,
            target_lang=request.target_lang
        )
        return {
            "translated_text": translated["text"],
            "detected_lang": translated["detected"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
