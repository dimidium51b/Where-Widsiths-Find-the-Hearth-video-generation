import os
from src.ffmpeg_utils import stitch_chunks


def test_stitch_writes_concat_and_runs(tmp_path, monkeypatch):
    # Create dummy chunk files
    chunk_files = []
    for i in range(3):
        p = tmp_path / f"chunk_{i}.mp4"
        p.write_text("dummy")
        chunk_files.append(str(p))

    wav = str(tmp_path / "audio.wav")
    (tmp_path / "audio.wav").write_text("dummy-audio")

    called = {}

    def fake_run(cmd, shell, check):
        called['cmd'] = cmd
        called['shell'] = shell
        called['check'] = check
        class R: pass
        return R()

    monkeypatch.setattr('subprocess.run', fake_run)

    concat_path = tmp_path / "concat.txt"
    cmd = stitch_chunks(chunk_files, wav, output=str(tmp_path / 'out.mp4'), concat_path=str(concat_path))

    # Verify concat file contents
    content = concat_path.read_text().splitlines()
    assert len(content) == len(chunk_files)
    assert content[0].startswith("file '")

    # Verify subprocess.run called with expected args
    assert 'ffmpeg' in called['cmd']
    assert called['shell'] is True
    assert called['check'] is True
    assert str(tmp_path / 'out.mp4') in called['cmd']
    assert cmd == called['cmd']
