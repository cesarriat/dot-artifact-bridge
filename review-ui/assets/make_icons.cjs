// Repackage the supplied artwork. Node and ImageMagick are only needed to regenerate icons.
const fs = require('node:fs');
const {execFileSync} = require('node:child_process');
process.chdir(__dirname);
const convert = process.env.IMAGEMAGICK || (process.platform === 'win32' ? 'magick' : 'convert');
const sizes = [16, 24, 32, 48, 64, 128, 256, 512];
const images = new Map(sizes.map(size => [size, execFileSync(convert, [
  'bridge-logo.webp', '-resize', String(size), '-strip', '+dither', '-colors', '128', 'PNG8:-'
])]));
fs.writeFileSync('icon.png', images.get(256));
const entries = sizes.filter(n => n <= 256);
const directory = Buffer.alloc(6 + entries.length * 16);
directory.writeUInt16LE(1, 2);
directory.writeUInt16LE(entries.length, 4);
let offset = directory.length;
const parts = [directory];
for (const size of entries) {
  const i = 6 + 16 * (parts.length - 1);
  const png = images.get(size);
  directory[i] = directory[i+1] = size % 256;
  directory.writeUInt16LE(1, i+4);
  directory.writeUInt16LE(8, i+6);
  directory.writeUInt32LE(png.length, i+8);
  directory.writeUInt32LE(offset, i+12);
  parts.push(png);
  offset += png.length;
}
fs.writeFileSync('icon.ico', Buffer.concat(parts));
const header = Buffer.alloc(8);
header.write('icns');
const chunks = [header];
for (const [size, tag] of [[16,'icp4'],[32,'icp5'],[64,'icp6'],[128,'ic07'],[256,'ic08'],[512,'ic09']]) {
  const info = Buffer.alloc(8);
  info.write(tag);
  info.writeUInt32BE(8 + images.get(size).length, 4);
  chunks.push(info, images.get(size));
}
header.writeUInt32BE(chunks.reduce((n,c) => n+c.length, 0), 4);
fs.writeFileSync('icon.icns', Buffer.concat(chunks));
