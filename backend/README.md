# Translation Backend (FastAPI)

This is the backend service for the AI Translation Web Application, powered by the `AngelSlim/Hy-MT1.5-1.8B-1.25bit` model.

## Prerequisites

- Python 3.9+
- 8GB+ RAM (16GB recommended for smooth inference)
- (Optional) CUDA-compatible GPU for faster translation

## Setup Instructions

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn app:app --reload
   ```

## API Endpoints

### POST `/translate`

**Request Body:**
```json
{
  "text": "Hello",
  "source_lang": "english",
  "target_lang": "hindi"
}
```

**Response:**
```json
{
  "translated_text": "नमस्ते"
}
```

### GET `/health`
Returns the status of the model and device being used.
