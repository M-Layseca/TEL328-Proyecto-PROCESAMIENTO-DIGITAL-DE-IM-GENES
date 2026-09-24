import cv2
import pygame
import sys

# ============================================================
# CONFIGURACIÓN INICIAL
# ============================================================
pygame.init()
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Plataformas de Pizarra")
reloj = pygame.time.Clock()
fuente = pygame.font.SysFont(None, 48)

camara = cv2.VideoCapture("http://10.35.98.11:8080/video") #Modificar
if not camara.isOpened():
    print("No se pudo abrir la cámara.")
    pygame.quit()
    sys.exit()

# Personaje
personaje = pygame.Rect(400, 100, 40, 40)
POS_INICIAL = (400, 50)
velocidad_y = 0
GRAVEDAD = 1
en_suelo = False

# Área mínima para ignorar ruido visual
AREA_MINIMA = 500

# ============================================================
# RANGOS DE COLOR (HSV)
# Cada entrada define: nombre, rango bajo, rango alto, color de dibujo (BGR)
# ============================================================
COLORES = {
    "piso": {
        "bajo": (20, 100, 20),
        "alto": (35, 255, 255),
        "dibujo": (0, 255, 255),   # amarillo
    },
    "lava": {
        "bajo": (0, 120, 20),
        "alto": (10, 255, 255),
        "dibujo": (0, 0, 255),     # rojo
    },
    "meta": {
        "bajo": (40, 100, 20),
        "alto": (80, 255, 255),
        "dibujo": (0, 255, 0),     # verde
    },
}

# Estado del juego: "jugando", "ganado", "muerto"
estado = "jugando"


def detectar_color(hsv, bajo, alto):
    """Devuelve la lista de rectángulos (pygame.Rect) detectados para un rango de color."""
    mascara = cv2.inRange(hsv, bajo, alto)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, None, iterations=2)
    mascara = cv2.GaussianBlur(mascara, (5, 5), 0)

    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    rects = []
    for contorno in contornos:
        if cv2.contourArea(contorno) > AREA_MINIMA:
            x, y, w, h = cv2.boundingRect(contorno)
            rects.append(pygame.Rect(x, y, w, h))
    return rects, mascara


def procesar_fisica(plataformas):
    """Aplica gravedad, controles y colisiones verticales contra las plataformas."""
    global velocidad_y, en_suelo

    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]:
        personaje.x -= 5
    if teclas[pygame.K_RIGHT]:
        personaje.x += 5
    if teclas[pygame.K_UP] and en_suelo:
        velocidad_y = -15
        en_suelo = False

    velocidad_y += GRAVEDAD
    personaje.y += velocidad_y
    en_suelo = False

    for plataforma in plataformas:
        if personaje.colliderect(plataforma) and velocidad_y > 0:
            if personaje.bottom <= plataforma.top + velocidad_y + 5:
                personaje.bottom = plataforma.top
                velocidad_y = 0
                en_suelo = True

    if personaje.y > ALTO:
        reiniciar_personaje()


def reiniciar_personaje():
    global velocidad_y
    personaje.x, personaje.y = POS_INICIAL
    velocidad_y = 0


def dibujar_texto_centrado(texto, color):
    render = fuente.render(texto, True, color)
    rect = render.get_rect(center=(ANCHO // 2, ALTO // 2))
    pantalla.blit(render, rect)


# ============================================================
# BUCLE PRINCIPAL
# ============================================================
while True:
    exito, frame = camara.read()
    if not exito:
        break
    frame = cv2.resize(frame, (ANCHO, ALTO))
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # --- Detección de cada color ---
    plataformas, mascara_piso = detectar_color(hsv, COLORES["piso"]["bajo"], COLORES["piso"]["alto"])
    peligros, mascara_lava = detectar_color(hsv, COLORES["lava"]["bajo"], COLORES["lava"]["alto"])
    metas, mascara_meta = detectar_color(hsv, COLORES["meta"]["bajo"], COLORES["meta"]["alto"])

    # Suelo invisible de respaldo, para no caer al infinito
    suelo = pygame.Rect(0, ALTO - 40, ANCHO, 40)
    plataformas.append(suelo)

    # --- Eventos ---
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            camara.release()
            pygame.quit()
            sys.exit()
        if evento.type == pygame.KEYDOWN and estado != "jugando":
            if evento.key == pygame.K_r:
                estado = "jugando"
                reiniciar_personaje()

    # --- Física y colisiones (solo si se está jugando) ---
    if estado == "jugando":
        procesar_fisica(plataformas)

        for peligro in peligros:
            if personaje.colliderect(peligro):
                estado = "muerto"

        for meta in metas:
            if personaje.colliderect(meta):
                estado = "ganado"

    # --- Dibujar ---
    pantalla.fill((0, 0, 0))

    for caja in plataformas:
        pygame.draw.rect(pantalla, (255, 255, 0), caja, 2)   # piso: amarillo
    for caja in peligros:
        pygame.draw.rect(pantalla, (255, 0, 0), caja, 2)     # lava: rojo
    for caja in metas:
        pygame.draw.rect(pantalla, (0, 255, 0), caja, 2)     # meta: verde

    pygame.draw.rect(pantalla, (255, 255, 255), personaje)

    if estado == "ganado":
        dibujar_texto_centrado("¡GANASTE! (R para reiniciar)", (0, 255, 0))
    elif estado == "muerto":
        dibujar_texto_centrado("MORISTE (R para reiniciar)", (255, 0, 0))

    pygame.display.flip()

    # --- Ventanas de depuración de la cámara ---
    cv2.imshow("Camara", frame)
    cv2.imshow("Mascara Piso (amarillo)", mascara_piso)
    cv2.imshow("Mascara Lava (rojo)", mascara_lava)
    cv2.imshow("Mascara Meta (verde)", mascara_meta)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    reloj.tick(60)

camara.release()
cv2.destroyAllWindows()