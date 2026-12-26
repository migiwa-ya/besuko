from pathlib import Path

# Geometry modules share the frame dimensions and the mesh construction functions.
for name in ('bike.py', 'drive.py', 'details.py', 'save.py'):
    path = Path('/work/src') / name
    exec(compile(path.read_text(), str(path), 'exec'))
