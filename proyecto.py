import cv2
import pygame
import sys

# --- 1. CONFIGURACIÓN INICIAL ---
pygame.init()
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Plataformas de Pizarra")
reloj = pygame.time.Clock()

camara = cv2.VideoCapture(0)

# Variables del personaje (Ahora usamos un "Rect" de pygame para que sea más fácil calcular choques)
personaje = pygame.Rect(400, 100, 40, 40)
velocidad_y = 0
gravedad = 1
en_suelo = False

# --- 2. EL BUCLE PRINCIPAL ---
while True:
    # --- A. PROCESAMIENTO DE LA CÁMARA (OpenCV) ---
    exito, frame = camara.read()
    if not exito:
        break
    frame = cv2.resize(frame, (ANCHO, ALTO))
    
    # Estiramos el video de la cámara para que mida exactamente lo mismo que la ventana del juego
    # --- LA NUEVA MAGIA: DETECCIÓN POR COLOR (ROJO) ---
    
    # --- LA NUEVA MAGIA: DETECCIÓN POR COLOR (VERDE) ---
    
    # 1. Convertir el video al espacio de color HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # 2. Definir los límites matemáticos del color VERDE
    # Estos valores atrapan los tonos verdes desde oscuros hasta los más brillantes
    verde_bajo = (40, 100, 20)
    verde_alto = (80, 255, 255)
    
    # 3. Crear el filtro (máscara) que borra todo menos el verde
    mascara_total = cv2.inRange(hsv, verde_bajo, verde_alto)
    
    # Suavizamos un poco para evitar bordes dentados
    mascara_total = cv2.GaussianBlur(mascara_total, (5, 5), 0)
    
    # 4. Encontramos los contornos buscando ÚNICAMENTE en nuestro filtro verde
    contornos, _ = cv2.findContours(mascara_total, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # --- FIN DE LA MAGIA ---
    
    # Convertir los dibujos en plataformas sólidas
    plataformas = []
    for contorno in contornos:
        # Filtramos la "basura" visual: solo tomamos en cuenta dibujos medianos/grandes
        if cv2.contourArea(contorno) > 500:
            # Encerramos el dibujo en un rectángulo perfecto para Pygame (X, Y, Ancho, Alto)
            x, y, w, h = cv2.boundingRect(contorno)
            caja = pygame.Rect(x, y, w, h)
            plataformas.append(caja)

    suelo = pygame.Rect(0, ALTO - 40, ANCHO, 40) # Suelo invisible para que el personaje no caiga al infinito
    plataformas.append(suelo)

    # --- B. CONTROLES Y FÍSICA (Pygame) ---
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            camara.release()
            pygame.quit()
            sys.exit()

    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]:
        personaje.x -= 5
    if teclas[pygame.K_RIGHT]:
        personaje.x += 5
        
    if teclas[pygame.K_UP] and en_suelo:
        velocidad_y = -15
        en_suelo = False

    velocidad_y += gravedad
    personaje.y += velocidad_y
    en_suelo = False

    # --- C. COLISIONES (¡La unión de los dos mundos!) ---
    for plataforma in plataformas:
        # Si el personaje choca con una plataforma y además está cayendo (velocidad positiva)
        if personaje.colliderect(plataforma) and velocidad_y > 0:
            # Nos aseguramos de que aterrice sobre la caja y no se quede atascado a los lados
            if personaje.bottom <= plataforma.top + velocidad_y + 5:
                personaje.bottom = plataforma.top # Lo apoyamos justo arriba de la línea
                velocidad_y = 0
                en_suelo = True

    # Si se cae por debajo de la pantalla, lo teletransportamos arriba para que vuelva a caer
    if personaje.y > ALTO:
        personaje.y = 50
        personaje.x = 400

    # --- D. DIBUJAR TODO ---
    pantalla.fill((0, 0, 0)) # Limpiar pantalla a negro
    
    # Dibujar las plataformas detectadas por la cámara (líneas blancas)
    for caja in plataformas:
        pygame.draw.rect(pantalla, (255, 255, 255), caja, 2)
        
    # Dibujar al personaje (cuadrado rojo)
    pygame.draw.rect(pantalla, (255, 0, 0), personaje)

    pygame.display.flip() # Mostrar los gráficos en la ventana
    
    # Mostramos también lo que ve la cámara en una ventanita aparte para que te puedas guiar
    cv2.imshow("Guia de la Camara", frame)
    cv2.imshow("Filtro Rojo", mascara_total)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
        
    reloj.tick(60)