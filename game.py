import pygame
import sys

# 1. Iniciar Pygame y crear la ventana del juego
pygame.init()
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Prueba de Gravedad y Saltos")
reloj = pygame.time.Clock()

# 2. Variables de nuestro personaje
x_personaje = 400
y_personaje = 100
ancho_personaje = 40
alto_personaje = 40
velocidad_y = 0  # Velocidad a la que cae
gravedad = 1     # Fuerza constante hacia abajo
en_suelo = False # Saber si está pisando algo para poder saltar

# 3. El ciclo principal del juego (corre 60 veces por segundo)
while True:
    # A. Revisar si le damos a la "X" para cerrar la ventana
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # B. Leer el teclado para movernos
    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]:
        x_personaje -= 5  # Mover a la izquierda
    if teclas[pygame.K_RIGHT]:
        x_personaje += 5  # Mover a la derecha
        
    # Si presionamos Arriba y estamos apoyados en el suelo, saltamos
    if teclas[pygame.K_UP] and en_suelo:
        velocidad_y = -15  # Un impulso fuerte hacia arriba (negativo es subir)
        en_suelo = False

    # C. Aplicar la física (Gravedad)
    velocidad_y += gravedad  # La gravedad siempre empuja hacia abajo
    y_personaje += velocidad_y # Aplicar esa velocidad a la posición del personaje

    # D. Un "suelo" invisible temporal (Para que no caiga al infinito)
    if y_personaje >= 500: # Si llega a la parte baja de la pantalla
        y_personaje = 500
        velocidad_y = 0
        en_suelo = True
    else:
        en_suelo = False

    # E. Dibujar todo
    pantalla.fill((0, 0, 0)) # Limpiar la pantalla (pintar de negro)
    
    # Dibujar un piso blanco abajo para tener referencia
    pygame.draw.rect(pantalla, (255, 255, 255), (0, 540, 800, 60))
    
    # Dibujar al personaje (un cuadrado Rojo)
    pygame.draw.rect(pantalla, (255, 0, 0), (x_personaje, int(y_personaje), ancho_personaje, alto_personaje))

    pygame.display.flip() # Mostrar los dibujos nuevos
    reloj.tick(60) # Mantener la velocidad a 60 cuadros por segundo