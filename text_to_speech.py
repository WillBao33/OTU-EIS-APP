# import subprocess

# class TextToSpeech:
#     def say_message(self, message):
#         subprocess.Popen(['espeak-ng', message])

import subprocess

class TextToSpeech:
    def say_message(self, message):
        subprocess.run([
            "/home/jetson/tts_env/bin/python",
            "/home/jetson/ultralytics/ultralytics/app_files/say.py",  # <-- Fixed path
            message
        ])

