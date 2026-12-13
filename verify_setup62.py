import subprocess
import tempfile
from pathlib import Path

setup = Path('D:/workspace/FlightRouteAnalyzer-Setup-0.6.2.exe')
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    target = folder / '测试安装'
    subprocess.run([setup, '--test-install', target], check=True, timeout=90)
    exe = target / 'FlightRouteAnalyzer.exe'
    assert (target / '_internal/flight.ico').is_file()
    for flags, log in [([], 'quick.log'), (['--software'], 'soft.log')]:
        subprocess.run([exe, '--smoke', *flags], cwd=folder, check=True, timeout=60)
        report = (folder / log).read_text(encoding='utf8')
        assert 'BASELINE PASS' in report and report.splitlines()[-1].startswith('PASS ')
        print(report.splitlines()[0], report.splitlines()[-1])
