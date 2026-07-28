# nlf-snap-api

The service layer for [NLF-SNAP](https://github.com/HAARVVVV/NLF-SNAP), a conditional variational autoencoder that sculpts high-fidelity percussive sounds through DDSP-based (Engel et al., 2020) substractive synthesis. nlf-snap-api wraps a FastAPI application that serves the NLF-SNAP model over HTTP with a browser interface to generate, play and browse percussive samples in real time.

![demo](assets/demo.gif)

🎥 **Video:** [`▶ Ver Demo`](https://github.com/user-attachments/assets/14f8ccfe-3eda-4c22-8ea9-e60bc844bbdd)

## What it does

A `GET /generate/{percussion}` (where `{percussion}` is one of five classes: KICK, SNARE, HIHAT, TOM & PERC) endpoint runs the model, logs the
generation to a SQLite catalog, and returns the audio as a `.wav` file.

For each sample a heatmap of the model's **FIR filter response**
over time is generated. Because the model shapes flat-spectrum noise, this filter
response is a faithful view of the output's spectral envelope.

Samples are numbered per class and stored under a
`UNIQUE(percussion, class_index)` constraint, so the catalog never
duplicates a generation. Moreover, each generation also stores its latent vector `z` (as `JSON`), keeping a trace of which point in the model's latent space produced the sound.

## Running it

The trained model weights are bundled within the repository in `/model/best_nddsp.pt`, so no download step is needed, only Docker.

```bash
git clone https://github.com/HAARVVVV/nlf-snap-api.git
cd nlf-snap-api
docker build -t nlf-snap-api .
docker run -p 8000:8000 -v $(pwd)/data:/app/data nlf-snap-api
```

Then open `http://localhost:8000` in your browser to access the page.

The model is loaded once at startup and reused across all requests,
so generation doesn't pay the model-loading cost per call.

## Stack

- **FastAPI**: HTTP API and static file serving
- **PyTorch**: runs the trained model
- **SQLite**: generations catalog
- **matplotlib**: filter-response heatmaps
- **Docker**: packaging and reproducible runs
- **Web Audio API**: reactive waveform in the browser

## Model

The model served here is **NLF-SNAP**, a conditional variational
autoencoder for percussion synthesis. See the
[NLF-SNAP repository](https://github.com/HAARVVVV/NLF-SNAP) for the
architecture, training and audio demos.
