#!/usr/bin/env python3
"""Run the actual offline gallery in the locally installed QtWebEngine.

The outer process uses ordinary Python. It launches Slicer's PythonQt runtime
with software composition and an offscreen Qt platform, then receives exact
DOM test results and screenshots through local files. No download, display
server, network connection, or mock DOM is required.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import traceback


ROOT = Path(__file__).resolve().parent


def _inside_slicer():
    import qt
    import slicer

    root = Path(os.environ['Q60_RENDER_ROOT'])
    source = Path(os.environ['Q60_RENDER_HTML'])
    destination = Path(os.environ['Q60_RENDER_OUTPUT'])
    destination.mkdir(parents=True, exist_ok=True)
    result = {'status': 'failed', 'backend': 'QtWebEngine real browser'}
    web = None
    try:
        web = slicer.qSlicerWebWidget()
        web.size = qt.QSize(1440, 1000)
        web.show()

        def pause(milliseconds):
            loop = qt.QEventLoop()
            qt.QTimer.singleShot(milliseconds, loop.quit)
            loop.exec()

        def javascript(expression, timeout=45000):
            loop = qt.QEventLoop()
            received = []
            script = 'JSON.stringify(' + expression + ')'

            def completed(actual_script, value):
                if str(actual_script) == script:
                    received.append(str(value))
                    loop.quit()

            web.connect('evalResult(QString,QString)', completed)
            timer = qt.QTimer()
            timer.setSingleShot(True)
            timer.connect('timeout()', loop.quit)
            timer.start(timeout)
            web.evalJS(script)
            loop.exec()
            timer.stop()
            web.disconnect('evalResult(QString,QString)', completed)
            if not received:
                raise RuntimeError('QtWebEngine JavaScript evaluation timed out')
            return json.loads(received[0])

        def navigate(path):
            web.url = path.resolve().as_uri()
            for _ in range(80):
                pause(100)
                state = javascript('({ready:document.readyState,integrity:document.documentElement.dataset.integrity,url:location.href})', 5000)
                if state.get('url') == path.resolve().as_uri() and state.get('ready') == 'complete' and state.get('integrity') in ('verified', 'failed'):
                    return state
            raise RuntimeError('offline gallery did not finish loading')

        initial_state = navigate(source)
        if initial_state['integrity'] != 'verified':
            raise AssertionError('unaltered gallery failed integrity verification')
        javascript("(()=>{window.__q60RuntimeErrors=[];window.addEventListener('error',event=>window.__q60RuntimeErrors.push(String(event.message)));window.addEventListener('unhandledrejection',event=>window.__q60RuntimeErrors.push(String(event.reason)));return true;})()")
        test_expression = (root / 'renderer_tests.js').read_text()
        result = javascript(test_expression, 90000)
        result['backend'] = 'QtWebEngine real browser'
        result['html_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
        result['client_sha256'] = hashlib.sha256((root / 'gallery.js').read_bytes()).hexdigest()
        result['runtime_errors'] = javascript('window.__q60RuntimeErrors')
        if result['runtime_errors']:
            result['failures'].append({'name': 'browser JavaScript errors', 'error': json.dumps(result['runtime_errors'])})
        for record in result.pop('sha256_vectors'):
            expected = hashlib.sha256(record['text'].encode()).hexdigest()
            if record['sha256'] != expected:
                result['failures'].append({'name': 'independent SHA-256 vectors', 'error': 'browser hash differs from hashlib'})
        result['checks'].append({'name': 'independent SHA-256 empty, ASCII, Unicode, and 100000-byte vectors', 'detail': True})
        exported = []
        svg_dir = destination / 'svg'
        svg_dir.mkdir(exist_ok=True)
        for item in result.pop('svg_exports'):
            text = item['svg']
            if 'xmlns=' not in text.split('>', 1)[0]:
                text = text.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
            path = svg_dir / (item['id'] + '.svg')
            path.write_text(text)
            exported.append({'id': item['id'], 'file': str(path.relative_to(destination)),
                             'sha256': hashlib.sha256(text.encode()).hexdigest()})
        result['svg_exports'] = exported
        javascript('(()=>{window.scrollTo(0,0);return true;})()')
        pause(150)
        if not web.grab().save(str(destination / 'desktop.png')):
            raise RuntimeError('desktop screenshot could not be saved')
        web.size = qt.QSize(420, 900)
        pause(250)
        mobile = javascript("({width:window.innerWidth,scroll_width:document.documentElement.scrollWidth,cards:Array.from(document.querySelectorAll('.card')).map(card=>({id:card.dataset.scene,width:card.getBoundingClientRect().width,svg_width:card.querySelector('svg').getBoundingClientRect().width,body_columns:getComputedStyle(card.querySelector('.cardbody')).gridTemplateColumns}))})")
        mobile['no_horizontal_overflow'] = mobile['scroll_width'] <= mobile['width'] + 2
        result['mobile'] = mobile
        if not mobile['no_horizontal_overflow']:
            result['failures'].append({'name': '420-pixel mobile layout', 'error': json.dumps(mobile)})
        if not web.grab().save(str(destination / 'mobile.png')):
            raise RuntimeError('mobile screenshot could not be saved')
        result['checks'].append({'name': '420-pixel real-browser mobile layout and screenshot',
                                 'detail': {'width': mobile['width'], 'scroll_width': mobile['scroll_width']}})
        web.size = qt.QSize(1440, 1000)
        document = source.read_text()
        match = re.search(r'(<script[^>]*id="payload"[^>]*data-sha256=")([0-9a-f]+)("[^>]*>)([\s\S]*?)(</script>)', document)
        if not match:
            raise RuntimeError('embedded payload could not be located for corruption tests')
        mutations = []
        first = document[:match.start(4)] + match.group(4).replace('"encoded":', '"encoded_broken":', 1) + document[match.end(4):]
        mutations.append(('payload_hash_mismatch', first))
        payload = json.loads(match.group(4))
        payload['scenes'][0]['encoded'] += ' '
        changed_payload = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
        outer_hash = hashlib.sha256(changed_payload.encode()).hexdigest()
        second = (document[:match.start(2)] + outer_hash + match.group(3) + changed_payload + document[match.end(4):])
        mutations.append(('view_hash_mismatch', second))
        result['corruption_tests'] = []
        with tempfile.TemporaryDirectory(prefix='q60-qt-integrity-') as temporary:
            for name, changed_html in mutations:
                path = Path(temporary) / (name + '.html')
                path.write_text(changed_html)
                navigate(path)
                observed = javascript("({integrity:document.documentElement.dataset.integrity,badges:document.querySelectorAll('.badge').length,cards:document.querySelectorAll('.card').length,message:document.getElementById('integrity').textContent})")
                observed['name'] = name
                result['corruption_tests'].append(observed)
                if observed['integrity'] != 'failed' or observed['badges'] != 0 or observed['cards'] != 0:
                    result['failures'].append({'name': name, 'error': 'corrupted payload displayed a card or badge'})
        result['checks'].append({'name': 'payload and individual-view corruption fail closed before badges', 'detail': True})
        result['status'] = 'failed' if result['failures'] else 'passed'
    except Exception:
        result['status'] = 'failed'
        result['exception'] = traceback.format_exc()
    finally:
        if web is not None:
            web.close()
        (destination / 'runtime.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
        slicer.app.exit(0 if result['status'] == 'passed' else 1)


def run(html=None, output=None, timeout=150):
    html = Path(html or ROOT / 'Q60-views.html').resolve()
    output = Path(output or ROOT / 'reports' / 'renderer-runtime').resolve()
    output.mkdir(parents=True, exist_ok=True)
    report_path = output / 'runtime.json'
    if report_path.exists():
        report_path.unlink()
    executable = os.environ.get('Q60_SLICER_EXECUTABLE') or shutil.which('Slicer') or '/opt/slicer/5.12.4/Slicer'
    plugin_directory = os.environ.get('Q60_QT_PLATFORM_PLUGINS', '/usr/lib/x86_64-linux-gnu/qt5/plugins/platforms')
    if not Path(executable).is_file() or not (Path(plugin_directory) / 'libqoffscreen.so').is_file():
        return {'status': 'unavailable', 'reason': 'local Slicer QtWebEngine or offscreen Qt plugin is unavailable'}
    environment = os.environ.copy()
    environment.update({'Q60_RENDER_INSIDE': '1', 'Q60_RENDER_ROOT': str(ROOT), 'Q60_RENDER_HTML': str(html),
                        'Q60_RENDER_OUTPUT': str(output), 'QT_QPA_PLATFORM': 'offscreen',
                        'QT_QPA_PLATFORM_PLUGIN_PATH': plugin_directory, 'QT_QUICK_BACKEND': 'software',
                        'QT_OPENGL': 'software',
                        'QTWEBENGINE_CHROMIUM_FLAGS': '--disable-gpu --disable-gpu-compositing --disable-dev-shm-usage'})
    command = [executable, '--no-splash', '--no-main-window', '--disable-modules', '--testing',
               '--python-script', str(Path(__file__).resolve())]
    completed = subprocess.run(command, env=environment, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, timeout=timeout)
    (output / 'engine.log').write_text(completed.stdout)
    if not report_path.is_file():
        return {'status': 'failed', 'returncode': completed.returncode, 'error': 'QtWebEngine produced no test report',
                'engine_output': completed.stdout[-5000:]}
    report = json.loads(report_path.read_text())
    report['process_returncode'] = completed.returncode
    if completed.returncode and report['status'] == 'passed':
        report['status'] = 'failed'
        report.setdefault('failures', []).append({'name': 'browser process exit',
                                                 'error': 'nonzero process return code ' + str(completed.returncode)})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, default=ROOT / 'Q60-views.html')
    parser.add_argument('--out', type=Path, default=ROOT / 'reports' / 'renderer-runtime')
    arguments = parser.parse_args()
    result = run(arguments.html, arguments.out)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result['status'] == 'passed' else 1


if os.environ.get('Q60_RENDER_INSIDE') == '1':
    _inside_slicer()
elif __name__ == '__main__':
    raise SystemExit(main())
