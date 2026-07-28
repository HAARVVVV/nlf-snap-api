import io
import soundfile as sf
from fastapi import FastAPI, Response
from generator import generate_perc, sample_rate, percussions
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import time 
from db import init_db, save_generation
from spectrogram import make_spectrogram, get_spectrogram
app = FastAPI()
init_db()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")

def raiz():

    with open("static/index.html", encoding="utf-8") as f:

        contenido = f.read()

    return HTMLResponse(content = contenido)

@app.get("/generate/{percussion}")

def generate(percussion: str):

    percussion = percussion.upper()
    
    audio, latent, filter_coeffs = generate_perc(percussion)

    if audio is None:
        return {"error": f"La percusion '{percussion}' no existe. Opciones: {list(percussions.values())}"}

    audio_np = audio.squeeze().detach().numpy()

    buffer = io.BytesIO()
    sf.write(buffer, audio_np, sample_rate, format="WAV")
    buffer.seek(0)

    resultado = save_generation(percussion, latent)
    make_spectrogram(resultado["name"], filter_coeffs)

    return Response(
        content=buffer.read(),
        media_type="audio/wav",
        headers={"X-Sample-Name": resultado["name"]}
    )

@app.get("/spectrogram/{name}")

def spectrogram(name: str):

    png = get_spectrogram(name)
    if png is None:
        return Response(status_code=404)
    
    return Response(content=png, media_type="image/png")