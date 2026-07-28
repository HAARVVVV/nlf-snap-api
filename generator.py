import torch
import torchaudio
import soundfile as sf
import numpy as np 
import os
import json

from model.tfg_model import CVAE
from model.tfg_NoiseSynth import NoiseSynthesizer

def load_system(device, 
                num_percs, 
                latent_dim, 
                window_size, 
                hop_size, 
                n_mels, 
                sample_rate,
                model_state_dict,
                noise_synth_state_dict):
    
    
    model = CVAE(num_percs = num_percs, latent_dim = latent_dim).to(device)

    noise_synth = NoiseSynthesizer(window_size = window_size,
                                   hop_size = hop_size,
                                   n_mels = n_mels,
                                   sample_rate = sample_rate).to(device)

    model.load_state_dict(model_state_dict)
    noise_synth.load_state_dict(noise_synth_state_dict)

    model.eval()
    noise_synth.eval()

    return model, noise_synth

'''
Cargamos el modelo lo primero de todo, solo queremos llamar a la generación y cargar el modelo una única vez. 
'''
print("MODELO CARGADO")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
checkpoint_path = "./model/best_nddsp.pt"

if not os.path.exists(checkpoint_path):

    raise(print(f"ERROR: no se encuentra el modelo en {checkpoint_path}"))
    raise(print("Descarga 'best_nddsp.pt' y colocalo en la carpeta ./checkpoints/"))
    
checkpoint = torch.load(checkpoint_path, map_location = device)

config = checkpoint["config"]
    
model_state_dict = checkpoint["model_state_dict"]
noise_synth_state_dict = checkpoint["noise_synth_state_dict"]

percussions = {0: "HIHAT", 1: "KICK", 2: "SNARE", 3: "TOM", 4: "PERC"}

percussions_inv = {"HIHAT": 0, "KICK": 1, "SNARE": 2, "TOM": 3, "PERC": 4}

data = config["data_dir"]
audio_length = config["audio_length"]  # audio_length = 25600
num_percs = config["num_percs"] # num_percs = 5
latent_dim = config["latent_dim"]  # latent_dim = 16
window_size = config["window_size"]
n_mels = config["n_mels"]
hop_size = config["hop_size"]
sample_rate = config["sample_rate"] # sample_rate = 32000

model, noise_synth = load_system(device = device,
                                     num_percs = num_percs,
                                     latent_dim = latent_dim,
                                     window_size = window_size, 
                                     hop_size = hop_size, 
                                     n_mels = n_mels, 
                                     sample_rate = sample_rate,
                                     model_state_dict = model_state_dict,
                                     noise_synth_state_dict = noise_synth_state_dict)

@torch.no_grad()
def generate_perc(percussion):
 
    '''
    Recibe percussion como string correspondiente al tipo de percusión, 
    '''
    label_int = percussions_inv.get(percussion)
    
    if label_int is None:
    
     print(f"ERROR: la percusión {percussion} no existe")
    
     return

    z = torch.randn(1, latent_dim, device = device)

    latent = z.cpu().squeeze().tolist()    

    label = torch.tensor([label_int], device = device).long()

    filter_coeffs = model.decoder(z, label)
            
    audio_gen = noise_synth(mel_filter_coeffs = filter_coeffs, target_audio_length=audio_length).cpu()

    return audio_gen, json.dumps(latent), filter_coeffs

if __name__ == "__main__":
    audio, latent = generate_perc(percussion = 'KICK')
    sf.write("prueba.wav", audio.squeeze().numpy(), sample_rate)
    
    print("Generado prueba.wav")