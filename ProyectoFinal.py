import cv2
import mediapipe as mp
import pyautogui
import speech_recognition as sr
import threading

pyautogui.FAILSAFE = False

sensitivity = 3.8
smooth_factor = 0.35
screen_width, screen_height = pyautogui.size()
cursor_x, cursor_y = screen_width // 2, screen_height // 2
prev_x, prev_y = cursor_x, cursor_y

recognizer = sr.Recognizer()
mic = sr.Microphone()

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

caps_lock_on = False  # Estado de mayúsculas

def toggle_caps_lock():
    global caps_lock_on
    caps_lock_on = not caps_lock_on
    pyautogui.press("capslock")
    estado = "activadas" if caps_lock_on else "desactivadas"
    print(f"🔠 Mayúsculas {estado}")

def voice_commands():
    global running
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Esperando comandos de voz...")

        while running:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                command = recognizer.recognize_google(audio, language="es-ES").lower()
                print(f"Comando detectado: {command}")

                # === COMANDOS DE MOUSE ===
                if command in ["clic izquierdo", "click izquierdo", "clic", "click"]:
                    pyautogui.click()
                    print("Clic izquierdo")
                elif command in ["clic derecho", "click derecho"]:
                    pyautogui.click(button='right')
                    print("Clic derecho")
                elif command in ["doble clic", "doble click"]:
                    pyautogui.doubleClick()
                    print("Doble clic")

                # === CONTROL DE SCROLL MOUSE ===
                elif command == "subir":
                    pyautogui.scroll(500)
                    print("⬆Desplazamiento hacia arriba")
                elif command == "bajar":
                    pyautogui.scroll(-500)
                    print("⬇Desplazamiento hacia abajo")

                # === COMBINACIONES DE TECLADO ===
                elif "copiar" in command:
                    pyautogui.hotkey('ctrl', 'c')
                elif "pegar" in command:
                    pyautogui.hotkey('ctrl', 'v')
                elif "seleccionar todo texto" in command:
                    pyautogui.hotkey('ctrl', 'e')
                elif "seleccionar todo código" in command:
                    pyautogui.hotkey('ctrl', 'a')
                elif "deshacer" in command:
                    pyautogui.hotkey('ctrl', 'z')
                elif "centrar puntero" in command:
                    pyautogui.moveTo(screen_width // 2, screen_height // 2)

                # === CERRAR EL PROGRAMA ===
                elif "finalizar programa" in command or "cerrar programa" in command:
                    running = False
                    print("-----Programa finalizado-----")

                # === SIMBOLOS ===
                elif "suma" in command:
                    pyautogui.press("add")
                    print("Escrito: + (teclado numérico)")
                elif "resta" in command or "menos" in command:
                    pyautogui.press("subtract")
                    print("Escrito: - (teclado numérico)")
                elif "multiplicación" in command or "por" in command:
                    pyautogui.press("multiply")
                    print("Escrito: * (teclado numérico)")
                elif "división" in command or "dividido" in command:
                    pyautogui.press("divide")
                    print("Escrito: / (teclado numérico)")

                elif "paréntesis izquierdo" in command or "parentesis izquierdo" in command:
                    pyautogui.write("(")
                elif "paréntesis derecho" in command or "parentesis derecho" in command:
                    pyautogui.write(")")

                elif command == "coma":
                    pyautogui.write(",")
                    print("Escrito: ,")
                elif command == "punto":
                    pyautogui.write(".")
                    print("Escrito: .")
                elif command == "punto y coma":
                    pyautogui.write(";")
                    print("Escrito: ;")
                elif command == "dos puntos":
                    pyautogui.write(":")
                    print("Escrito: :")
                elif "interrogacion izquierda" in command:
                    pyautogui.write("¿")
                    print("Escrito: ¿")
                elif "interrogacion derecha" in command:
                    pyautogui.write("?")
                    print("Escrito: ?")
                elif "exclamación izquierda" in command or "exclamacion izquierda" in command:
                    pyautogui.write("¡")
                    print("Escrito: ¡")
                elif "exclamación derecha" in command or "exclamacion derecha" in command:
                    pyautogui.write("!")
                    print("Escrito: !")

                # === MAYÚSCULAS ===
                elif "mayúscula" in command or "mayuscula" in command:
                    toggle_caps_lock()

                # === ESCRITURA ===
                elif command.startswith("escribir "):
                    text = command.replace("escribir ", "", 1).strip()
                    if text:
                        pyautogui.write(text)
                        print(f"Escrito: {text}")

                elif "space" in command or "barra espaciadora" in command:
                    pyautogui.press("space")
                elif "borrar" in command or "retroceso" in command:
                    pyautogui.press("backspace")
                elif "enter" in command:
                    pyautogui.press("enter")

                else:
                    print("-----Comando no reconocido-----")

            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                print("-----No se entendió el comando-----")
            except Exception as e:
                print(f"Error: {e}")

# === INICIO DEL HILO DE VOZ ===
running = True
voice_thread = threading.Thread(target=voice_commands)
voice_thread.start()

cap = cv2.VideoCapture(0)

while running:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = face_mesh.process(rgb)

    if result.multi_face_landmarks:
        landmarks = result.multi_face_landmarks[0].landmark
        left_eye = landmarks[145]
        right_eye = landmarks[374]
        x = (left_eye.x + right_eye.x) / 2
        y = (left_eye.y + right_eye.y) / 2

        x_offset = x - 0.5
        y_offset = y - 0.45

        target_x = screen_width / 2 + (x_offset * screen_width * sensitivity)
        target_y = screen_height / 2 + (y_offset * screen_height * sensitivity)

        cursor_x = int(prev_x + (target_x - prev_x) * smooth_factor)
        cursor_y = int(prev_y + (target_y - prev_y) * smooth_factor)

        pyautogui.moveTo(cursor_x, cursor_y)
        prev_x, prev_y = cursor_x, cursor_y

    cv2.imshow("E.V.A - Eye and Voice Assistant", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        running = False

cap.release()
cv2.destroyAllWindows()
voice_thread.join()
