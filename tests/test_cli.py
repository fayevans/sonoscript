import numpy as np

from sonoscript.cli import main
from sonoscript.clip import AudioClip
from sonoscript.io_wav import load_wav, write_wav


def _make_wav(path, seconds: float = 2.0, sample_rate: int = 16000) -> None:
    t = np.arange(int(seconds * sample_rate)) / sample_rate
    audio = (0.1 * np.sin(2.0 * np.pi * 220.0 * t)).astype(np.float32)
    write_wav(path, AudioClip(audio, sample_rate))


def test_apply_writes_output(tmp_path):
    src, out = tmp_path / "in.wav", tmp_path / "out.wav"
    _make_wav(src)
    rc = main(["apply", str(src), "-e", "insert bell at 0.5s", "-o", str(out)])
    assert rc == 0
    assert load_wav(out).num_samples > 0


def test_apply_uses_default_output_name(tmp_path):
    src = tmp_path / "clip.wav"
    _make_wav(src)
    rc = main(["apply", str(src), "-e", "delete from 0.2s to 0.4s"])
    assert rc == 0
    assert (tmp_path / "clip.edited.wav").exists()


def test_list_voices(capsys):
    rc = main(["list-voices"])
    assert rc == 0
    assert "bell" in capsys.readouterr().out


def test_info(tmp_path, capsys):
    src = tmp_path / "in.wav"
    _make_wav(src)
    rc = main(["info", str(src)])
    assert rc == 0
    assert "sample_rate" in capsys.readouterr().out


def test_no_command_prints_help():
    assert main([]) == 1
