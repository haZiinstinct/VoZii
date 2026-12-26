"""Exe-Filter in scripts/build.py: laesst er alles drin, was Parakeet laedt?"""

import importlib.util
import os

import onnx_asr.preprocessors
from onnx_asr.preprocessors import resampler

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _keep_data():
    spec = importlib.util.spec_from_file_location(
        "vozii_build", os.path.join(_ROOT, "scripts", "build.py"))
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    src = build._SPEC_TEMPLATE
    start = src.index("def _keep_data")
    ns = {}
    exec(src[start:src.index("\n\n\n", start)], ns)
    return ns["_keep_data"]


def test_exe_enthaelt_alle_onnx_asr_dateien_fuer_parakeet(monkeypatch):
    """1.14.0/1.14.1: die Resampler-Dateien fehlten, Parakeet startete nicht."""
    data_dir = os.path.join(os.path.dirname(onnx_asr.preprocessors.__file__), "data")
    loaded = []
    monkeypatch.setattr(resampler, "create_onnx_session",
                        lambda model, *a, **kw: loaded.append(model))
    resampler.Resampler(16000, {})
    assert loaded

    keep = _keep_data()
    shipped = [open(os.path.join(data_dir, f), "rb").read() for f in os.listdir(data_dir)
               if keep((f"onnx_asr/preprocessors/data/{f}", "", "DATA"))]
    assert all(model in shipped for model in loaded)
    assert os.path.isfile(os.path.join(data_dir, "fbanks.npz"))
    assert keep(("onnx_asr/preprocessors/data/fbanks.npz", "", "DATA"))
    assert not keep(("onnx_asr/preprocessors/data/whisper80.onnx", "", "DATA"))
