import cv2

camara = cv2.VideoCapture(0)

while True:
    exito, frame = camara.read()
    if not exito:
        break
        
    # 1. Escala de grises: Simplificamos quitando colores
    grises = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # 2. Desenfoque: Suavizamos la imagen para ignorar ruido o manchas pequeñas de luz
    suave = cv2.GaussianBlur(grises, (7, 7), 0)
    
    # 3. Umbral Adaptativo: La computadora analiza la luz por zonas y se adapta sola
    umbral = cv2.adaptiveThreshold(suave, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    
    # 4. Contornos: Encontramos las figuras en nuestro nuevo fondo limpio
    contornos, _ = cv2.findContours(umbral, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Dibujar una línea verde gruesa sobre lo que la computadora detecta como "dibujo"
    cv2.drawContours(frame, contornos, -1, (0, 255, 0), 3)

    # Mostrar dos ventanas para que veas cómo piensa la máquina
    cv2.imshow("Camara con deteccion (Verde)", frame)
    cv2.imshow("Lo que ve la computadora", umbral)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camara.release()
cv2.destroyAllWindows()