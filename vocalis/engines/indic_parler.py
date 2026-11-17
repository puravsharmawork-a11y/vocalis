"""Indic Parler-TTS (AI4Bharat, Apache-2.0): 20+ Indian languages with named speakers.
EXPERIMENTAL here: written from the model card, not tested on a real machine. About 0.9B
parameters, so it is slow on a CPU - a GPU is strongly recommended. Verify by listening."""
import importlib.util

from .base import Engine, Voice

MODEL = "ai4bharat/indic-parler-tts"
# language -> (label, [(speaker, gender)]). Speaker names come from the model card; a wrong name
# only gives a generic voice. Verify against the card before shipping.
SPEAKERS = {
    "hi-IN": ("Hindi", [("Divya", "female"), ("Rohit", "male")]),
    "bn-IN": ("Bengali", [("Aditi", "female"), ("Arjun", "male")]),
    "ta-IN": ("Tamil", [("Jaya", "female"), ("Kavitha", "female")]),
    "te-IN": ("Telugu", [("Lalitha", "female"), ("Prakash", "male")]),
    "mr-IN": ("Marathi", [("Sunita", "female"), ("Sanjay", "male")]),
    "gu-IN": ("Gujarati", [("Neha", "female"), ("Yash", "male")]),
    "kn-IN": ("Kannada", [("Anu", "female"), ("Suresh", "male")]),
    "ml-IN": ("Malayalam", [("Anjali", "female"), ("Harish", "male")]),
    "pa-IN": ("Punjabi", [("Divjot", "female"), ("Gurpreet", "male")]),
    "or-IN": ("Odia", [("Debjani", "female"), ("Manas", "male")]),
    "en-IN": ("English (Indian)", [("Mary", "female"), ("Aakash", "male")]),
}


class IndicParlerEngine(Engine):
    name, label = "indic_parler", "Indic Parler-TTS (Indian languages, experimental, heavy)"
    max_chars = 250

    def __init__(self):
        self._model = self._tok = self._dtok = None
        self._device = "cpu"

    @classmethod
    def available(cls):
        return importlib.util.find_spec("parler_tts") is not None

    def voices(self):
        return [Voice("indic_parler", spk, f"{spk} ({lab})", lang, g, "Experimental, slow on CPU",
                      accent="Indian" if lang == "en-IN" else "")
                for lang, (lab, spks) in SPEAKERS.items() for spk, g in spks]

    def _load(self):
        if self._model is None:
            import torch
            from parler_tts import ParlerTTSForConditionalGeneration
            from transformers import AutoTokenizer

            self._device = "cuda" if torch.cuda.is_available() else "cpu"
            self._model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL).to(self._device)
            self._tok = AutoTokenizer.from_pretrained(MODEL)
            self._dtok = AutoTokenizer.from_pretrained(self._model.config.text_encoder._name_or_path)

    def synthesize(self, text, voice, speed, hint="", emotion="neutral"):
        self._load()
        pace = "slow" if speed < 0.9 else "fast" if speed > 1.15 else "moderate"
        extra = f" The delivery is {hint}." if hint else ""
        desc = (f"{voice.id}'s voice is clear and natural with a {pace} pace, recorded in a studio "
                f"with very clear audio and no background noise.{extra}")
        d = self._dtok(desc, return_tensors="pt").to(self._device)
        p = self._tok(text, return_tensors="pt").to(self._device)
        gen = self._model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                   prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        return gen.cpu().numpy().squeeze().astype("float32"), int(self._model.config.sampling_rate)
