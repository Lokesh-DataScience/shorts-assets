import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const frames = process.argv[2].split(',').map(Number);
const serveUrl = process.env.BUNDLE || await bundle({entryPoint: path.resolve('src/index.ts')});
const opts = {browserExecutable: '/usr/bin/google-chrome', chromiumOptions: {gl: 'angle'}};
const composition = await selectComposition({serveUrl, id: process.env.COMP || 'Kamal', ...opts});
for (const f of frames) {
  await renderStill({composition, serveUrl, output: `/tmp/st/f${f}.png`, frame: f, ...opts});
  console.log('ok', f);
}
