import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_cache = {}
MAX_CACHE = 10

def make_spectrogram(name, filter_coeffs):

    '''
    
    Render the model's FIR filter response (coeffs per time frame) as a heatmap PNG.
    This is the filter envelope the DDSP applies to noise — NOT the STFT of the output audio
    
    '''

    matrix = filter_coeffs.squeeze().cpu().numpy().T

    fig, ax = plt.subplots(figsize=(4, 2.5))
    ax.imshow(matrix, aspect="auto", origin="lower", cmap="magma", vmin=0, vmax=1)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout(pad=0)

    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=100, facecolor="#17121F")
    plt.close(fig)
    buffer.seek(0)

    _cache[name] = buffer.read()
    if len(_cache) > MAX_CACHE:
        _cache.pop(next(iter(_cache)))

def get_spectrogram(name):
    return _cache.get(name)