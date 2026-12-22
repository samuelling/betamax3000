// Bundles sounds/*.mp3 into one file: node tools/sounds.mjs
import fs from 'fs'; const o = {}; for (const f of fs.readdirSync('sounds').sort()) o[f.replace('.mp3', '')] = fs.readFileSync('sounds/' + f).toString('base64'); fs.writeFileSync('public/a/sounds.json', JSON.stringify(o)); console.log(Object.keys(o).length, 'sounds', (fs.statSync('public/a/sounds.json').size / 1e6).toFixed(1), 'MB');
