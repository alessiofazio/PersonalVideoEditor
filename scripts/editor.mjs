import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const result = spawnSync(python, ['-u', 'scripts/orchestrate.py', ...process.argv.slice(2)], {
  cwd: root, stdio: 'inherit', env: {...process.env, PYTHONUTF8: '1'},
});
if (result.error) {
  console.error('Controlla .venv e requirements.txt.', result.error.message);
}
process.exitCode = result.status ?? 1;
