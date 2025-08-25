from TTS.utils.manage import ModelManager
from TTS.utils.synthesizer import Synthesizer
import sys
import os
import hashlib

# Combine all command-line arguments into one message
message = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Hello from TTS"

# Create a cache filename based on hash of the message
cache_dir = "tts_cache"
os.makedirs(cache_dir, exist_ok=True)
message_hash = hashlib.md5(message.encode()).hexdigest()
cached_wav = os.path.join(cache_dir, f"{message_hash}.wav")

if not os.path.exists(cached_wav):
    # Load model only if we need to synthesize
    model_path, config_path, model_item = ModelManager().download_model("tts_models/en/vctk/vits")
    synth = Synthesizer(
        tts_checkpoint=model_path,
        tts_config_path=config_path,
        use_cuda=False
    )

    wav = synth.tts(message, speaker_name="p225")
    synth.save_wav(wav, cached_wav)

# Play cached audio
os.system(f"aplay {cached_wav}")
