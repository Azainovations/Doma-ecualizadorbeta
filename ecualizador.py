import pygame
import librosa
import numpy as np
import time
import sys

# 1. Cargar la letra desde el archivo
def cargar_letra(archivo):
    letras = {}
    with open(archivo, 'r') as f:
        for linea in f:
            if "[" in linea and "]" in linea:
                try:
                    tiempo_str = linea.split(']')[0].replace('[', '')
                    if ":" in tiempo_str:
                        min, sec = tiempo_str.split(':')
                        tiempo = int(min) * 60 + float(sec)
                        letras[tiempo] = linea.split(']')[1].strip()
                except ValueError:
                    continue
    return dict(sorted(letras.items()))

# 2. Configuración inicial
archivo_musica = "cancion.mp3"
archivo_letra = "letra.lrc"

print("Analizando audio y cargando letra...")
y, sr = librosa.load(archivo_musica)
letras = cargar_letra(archivo_letra)

pygame.mixer.init()
pygame.mixer.music.load(archivo_musica)
pygame.mixer.music.play()

# 3. Función principal de visualización
def ejecutar_visualizador():
    picos = np.zeros(10)
    colores_letra = ["\033[96m", "\033[95m", "\033[94m", "\033[92m", "\033[93m"]
    
    # Variables para la animación de la letra
    anim_idx = 0
    last_phrase = ""
    
    print("¡Ecualizador Definitivo iniciado! Ctrl+C para salir.")
    
    try:
        while pygame.mixer.music.get_busy():
            pos = pygame.mixer.music.get_pos() / 1000.0
            
            # --- Análisis FFT ---
            start = int(pos * sr)
            fragmento = y[start:start + 2048]
            if len(fragmento) < 2048: break
            
            fft_data = np.abs(np.fft.rfft(fragmento))
            bandas = np.array_split(fft_data[:512], 10)
            
            # --- Dibujar barras ---
            linea = ""
            for i, banda in enumerate(bandas):
                intensidad = int(np.mean(banda) * 5)
                picos[i] = max(intensidad, picos[i] - 1.5) 
                altura = min(int(picos[i]), 10)
                
                if altura < 4: color = "\033[92m"
                elif altura < 8: color = "\033[93m"
                else: color = "\033[91m"
                
                linea += color + "█" * altura + " " * (10 - altura) + "| "
            
            # --- Letra (Efecto Máquina de escribir) ---
            frase_actual = ""
            indice_frase = 0
            tiempos_ordenados = sorted(letras.keys())
            
            for i, t in enumerate(tiempos_ordenados):
                if pos >= t:
                    frase_actual = letras[t]
                    indice_frase = i % len(colores_letra)
            
            # Reiniciar animación si la frase cambia
            if frase_actual != last_phrase:
                anim_idx = 0
                last_phrase = frase_actual
            
            # Dibujar solo hasta el carácter 'anim_idx'
            frase_animada = frase_actual[:anim_idx]
            if anim_idx < len(frase_actual):
                anim_idx += 1
            
            # Imprimir
            sys.stdout.write(f"\r{linea}\033[0m\n{colores_letra[indice_frase]}{frase_animada:^60}\033[0m\033[F")
            sys.stdout.flush()
            
            time.sleep(0.03)
            
    except KeyboardInterrupt:
        pygame.mixer.music.stop()
        print("\n\n¡Música detenida!")

if __name__ == "__main__":
    ejecutar_visualizador()