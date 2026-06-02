import requests
import webbrowser
import os
import json
import queue
import sounddevice as sd

from vosk import Model, KaldiRecognizer

# =========================
# MEMÓRIA
# =========================

ARQUIVO_MEMORIA = "memoria.json"

def carregar_memoria():

    if not os.path.exists(ARQUIVO_MEMORIA):

        with open(ARQUIVO_MEMORIA, "w") as f:
            json.dump({}, f)

    with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as f:

        return json.load(f)

def salvar_memoria(memoria):

    with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as f:

        json.dump(
            memoria,
            f,
            indent=4,
            ensure_ascii=False
        )

def lembrar(chave, valor):

    memoria = carregar_memoria()

    memoria[chave] = valor

    salvar_memoria(memoria)

def recordar(chave):

    memoria = carregar_memoria()

    return memoria.get(chave, None)

# =========================
# VOSK
# =========================

modelo = Model("jarvis/vosk-model-small-pt-0.3/vosk-model-small-pt-0.3")

recognizer = KaldiRecognizer(modelo, 16000)

q = queue.Queue()

# =========================
# MICROFONE
# =========================

def callback(indata, frames, time, status):

    q.put(bytes(indata))

# =========================
# COMANDOS
# =========================

def executar_comando(comando):

    comando = comando.lower()

    # YOUTUBE
    if "youtube" in comando:

        webbrowser.open("https://youtube.com")

        return "Abrindo YouTube."

    # GOOGLE
    elif "google" in comando:

        webbrowser.open("https://google.com")

        return "Abrindo Google."

    # GITHUB
    elif "github" in comando:

        webbrowser.open("https://github.com")

        return "Abrindo GitHub."

    # CALCULADORA
    elif "calculadora" in comando:

        os.system("calc")

        return "Abrindo calculadora."

    # VS CODE
    elif "vscode" in comando or "visual studio code" in comando:

        os.system("code")

        return "Abrindo VS Code."

    return None

# =========================
# IA
# =========================

def perguntar_jarvis(pergunta):

    pergunta_lower = pergunta.lower()

    # =========================
    # MEMÓRIA
    # =========================

    if "meu nome é" in pergunta_lower:

        nome = pergunta_lower.replace(
            "meu nome é",
            ""
        ).strip()

        lembrar("nome", nome)

        return f"Entendido. Vou lembrar que seu nome é {nome}."

    if "qual meu nome" in pergunta_lower:

        nome = recordar("nome")

        if nome:

            return f"Seu nome é {nome}."

        else:

            return "Você ainda não me informou seu nome."

    # =========================
    # COMANDOS
    # =========================

    resposta_comando = executar_comando(pergunta)

    if resposta_comando:

        return resposta_comando

    # =========================
    # CONTEXTO
    # =========================

    nome_usuario = recordar("nome")

    contexto = ""

    if nome_usuario:

        contexto += f"O nome do usuário é {nome_usuario}.\n"

    # =========================
    # PROMPT
    # =========================

    prompt = f"""
Você é Jarvis, um assistente virtual futurista inspirado no Homem de Ferro.

Regras:
- Responda em português
- Seja inteligente
- Seja tecnológico
- Seja natural
- Evite respostas muito longas
- Seja útil
- Fale como uma IA avançada

Contexto:
{contexto}

Usuário: {pergunta}

Jarvis:
"""

    # =========================
    # OLLAMA
    # =========================

    resposta = requests.post(
        "http://localhost:11434/api/generate",

        json={

            "model": "qwen2.5:3b",

            "prompt": prompt,

            "stream": False,

            "options": {

                "temperature": 0.7,

                "num_predict": 120,

                "num_ctx": 2048
            }
        }
    )

    return resposta.json()["response"]

# =========================
# INICIAR
# =========================

print("🤖 Jarvis online.")
print("🎤 Sistema de voz iniciado.\n")

with sd.RawInputStream(

    samplerate=16000,

    blocksize=8000,

    dtype='int16',

    channels=1,

    callback=callback
):

    while True:

        data = q.get()

        if recognizer.AcceptWaveform(data):

            resultado = json.loads(
                recognizer.Result()
            )

            texto = resultado.get("text", "")

            if texto != "":

                print(f"\n🧑 Você: {texto}")

                # ENCERRAR
                if "encerrar" in texto:

                    print("\n🤖 Jarvis: Encerrando sistemas.\n")

                    break

                resposta = perguntar_jarvis(texto)

                print(f"\n🤖 Jarvis: {resposta}\n")