"""Run a muted project DuckStation and capture its internal screenshots on Windows."""

import argparse
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT / 'work/emulator/duckstation'
EXE = EMU / 'duckstation-qt-x64-ReleaseLTCG.exe'
KEYS = {'start': 0x0D, 'circle': 0x5A, 'cross': 0x58, 'up': 0x26, 'down': 0x28,
        'left': 0x25, 'right': 0x27, 'shot': 0x79, 'save': 0x70}


def send_key(pid, key):
    import win32api
    import win32con
    import win32gui
    import win32process

    windows = []

    def collect(handle, _):
        if win32process.GetWindowThreadProcessId(handle)[1] == pid:
            if win32gui.GetWindowText(handle) and 'QWindow' in win32gui.GetClassName(handle):
                windows.append(handle)

    win32gui.EnumWindows(collect, None)
    for handle in list(windows):
        win32gui.EnumChildWindows(handle, lambda child, _: windows.append(child), None)
    if not windows:
        raise RuntimeError('the project DuckStation window is not ready')
    scan = win32api.MapVirtualKey(key, 0)
    message = 1 | (scan << 16)
    for handle in windows:
        win32gui.PostMessage(handle, win32con.WM_KEYDOWN, key, message)
    time.sleep(0.1)
    for handle in windows:
        win32gui.PostMessage(handle, win32con.WM_KEYUP, key, message | (3 << 30))


def capture(process, directory, label):
    folder = EMU / 'screenshots'
    before = {file: file.stat().st_mtime_ns for file in folder.rglob('*.png')}
    send_key(process.pid, KEYS['shot'])
    for _ in range(30):
        time.sleep(0.15)
        for file in folder.rglob('*.png'):
            if file.stat().st_mtime_ns == before.get(file) or not file.stat().st_size:
                continue
            target = directory / f'{label}.png'
            try:
                data = file.read_bytes()
            except PermissionError:  # The encoder still has its Windows file handle open.
                continue
            if not data.endswith(b'IEND\xaeB`\x82'):
                continue
            target.write_bytes(data)
            print(target, flush=True)
            return
    raise TimeoutError('DuckStation did not capture a screenshot')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cue', type=Path)
    parser.add_argument('--state', type=Path, help='load a save state made with this build')
    parser.add_argument('steps', nargs='+', help='e.g. wait:20 start wait:4 shot:title')
    args = parser.parse_args()
    settings = (EMU / 'settings.ini').read_text(encoding='utf-8')
    if 'OutputMuted = true' not in settings:
        raise ValueError('set OutputMuted = true in the project emulator first')
    directory = ROOT / 'work/ui/captures' / str(time.time_ns())
    directory.mkdir(parents=True)
    startup = subprocess.STARTUPINFO()
    startup.dwFlags = subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    command = [str(EXE), '-batch', '-nofullscreen']
    if args.state:
        command += ['-statefile', str(args.state.resolve())]
    command += ['--', str(args.cue.resolve())]
    process = subprocess.Popen(command, cwd=EMU, startupinfo=startup)
    try:
        for step in args.steps:
            if process.poll() is not None:
                raise RuntimeError(f'DuckStation exited with code {process.returncode}')
            action, _, value = step.partition(':')
            if action == 'wait':
                time.sleep(float(value))
            elif action == 'shot':
                if not value or not value.replace('-', '').replace('_', '').isalnum():
                    raise ValueError('use a unique alphanumeric screenshot label')
                if (directory / f'{value}.png').exists():
                    raise ValueError(f'duplicate screenshot label {value}')
                capture(process, directory, value)
            else:
                send_key(process.pid, KEYS[action])
                time.sleep(0.15)
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=10)


if __name__ == '__main__':
    main()
