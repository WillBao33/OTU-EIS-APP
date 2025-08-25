from TTS.utils.manage import ModelManager
from TTS.utils.synthesizer import Synthesizer
import os

# Use VCTK VITS with built-in vocoder
model_path, config_path, model_item = ModelManager().download_model("tts_models/en/vctk/vits")

synth = Synthesizer(
    tts_checkpoint=model_path,
    tts_config_path=config_path,
    use_cuda=False  # set False if you want to test CPU instead
)

text = "Welcome to the Innovation Engineering Studio. Please scan your student ID."

# Must specify speaker_name since this is a multispeaker model
wav = synth.tts(text, speaker_name="p225")
synth.save_wav(wav, "vctk_final.wav")
os.system("aplay vctk_final.wav")
