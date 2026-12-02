// Two-pass loudness normalisation to -14 LUFS / -1.5 dBTP (video stream copied untouched).
// usage: node finish.mjs in.mp4 out.mp4
import {spawnSync} from 'node:child_process';
const [,, inp, out] = process.argv;
const ff = (args) => spawnSync('npx', ['remotion', 'ffmpeg', '-hide_banner', ...args], {encoding: 'utf8', shell: process.platform === 'win32', maxBuffer: 1 << 26});
const target = 'I=-14:TP=-2.5:LRA=11';
const pre = '';
const p1 = ff(['-i', inp, '-vn', '-af', `${pre}loudnorm=${target}:print_format=json`, '-c:a', 'pcm_s16le', '-f', 'null', '-']);
const txt = (p1.stderr || '') + (p1.stdout || '');
const m = JSON.parse(txt.slice(txt.lastIndexOf('{'), txt.lastIndexOf('}') + 1));
const af = `${pre}loudnorm=${target}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`;
const p2 = ff(['-y', '-i', inp, '-c:v', 'copy', '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', out]);
if (p2.status !== 0) { console.error(p2.stderr); process.exit(1); }
console.log(`Loudness: ${m.input_i} LUFS -> -14 LUFS. Saved ${out}`);
