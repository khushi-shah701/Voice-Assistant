import pyttsx3
import time

for i in range(5):
    print("Speaking", i)

    engine = pyttsx3.init()
    engine.say(f"Message number {i}")
    engine.runAndWait()
    engine.stop()

    time.sleep(3)