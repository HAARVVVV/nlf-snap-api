const selector = document.getElementById("percussion");
const button = document.getElementById("sample");
const player = document.getElementById("play");
const container = document.getElementById("history");
const soundHistory = [];
let counter = 0;

function writeHistory() {
    container.innerHTML = "";
    for (const input of soundHistory) {
        const line = document.createElement("div");
        line.className = "slot";

        const tag = document.createElement("span");
        tag.className = "slot-name";
        tag.textContent = input.name;

        const img = document.createElement("img");
        img.className = "slot-screen";
        img.src = "/spectrogram/" + input.name;
        img.alt = input.name;

        const repro = document.createElement("audio");
        repro.controls = true;
        repro.src = input.url;

        line.appendChild(tag);
        line.appendChild(img);
        line.appendChild(repro);
        container.appendChild(line);
    }

    container.scrollLeft = container.scrollWidth;
}

button.addEventListener("click", async () => {
    const perc = selector.value;
    button.disabled = true;
    try {
        const response = await fetch("/generate/" + perc);
        const name = response.headers.get("X-Sample-Name");
        const data = await response.blob();
        const url = URL.createObjectURL(data);
       
        player.src = url;
        player.play();
        soundHistory.push({ name: name, url: url });

        if (soundHistory.length > 10) {
           const removed = soundHistory.shift();   // el más antiguo ahora es el primero
            URL.revokeObjectURL(removed.url);
        }
        writeHistory();
        
    } finally {
        button.disabled = false;
    }
});

const canvas = document.getElementById("wave");
const ctx = canvas.getContext("2d");
canvas.width = window.innerWidth;
canvas.height = window.innerHeight;

let audioCtx = null;
let analyser = null;
const connected = new WeakSet();

function conectarAudio(el) {
    if (!audioCtx) {
        audioCtx = new AudioContext();
        analyser = audioCtx.createAnalyser();
        analyser.fftSize = 2048;
        analyser.connect(audioCtx.destination);
    }
    if (!connected.has(el)) {
        const source = audioCtx.createMediaElementSource(el);
        source.connect(analyser);
        connected.add(el);
    }
    audioCtx.resume();
}

const datos = new Uint8Array(1024);

function dibujar() {
    requestAnimationFrame(dibujar);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!analyser) return;

    analyser.getByteTimeDomainData(datos);

    const centro = canvas.height / 2;
    const amplitud = canvas.height * 0.28;

    ctx.beginPath();
    for (let i = 0; i < datos.length; i++) {
        const x = (i / datos.length) * canvas.width;
        const desvio = (datos[i] - 128) / 128;
        const y = centro + desvio * amplitud;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }

    ctx.strokeStyle = "rgba(232, 77, 91, 0.55)";
    ctx.lineWidth = 2;
    ctx.shadowColor = "rgba(232, 77, 91, 0.8)";
    ctx.shadowBlur = 18;
    ctx.stroke();
    ctx.shadowBlur = 0;
}
dibujar();

document.addEventListener("play", (e) => conectarAudio(e.target), true);

window.addEventListener("resize", () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
});
