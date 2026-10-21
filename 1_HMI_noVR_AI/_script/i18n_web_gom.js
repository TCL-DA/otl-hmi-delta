// Gom từ điển EN của web 6081 (ui.html: const EN = {...}; xem_me.js: Object.assign(EN, {...})) -> i18n/web_nguon.tsv
// (số · vi · en). Số giữ cố định: câu đã có số thì giữ, câu mới nối vào cuối.   node i18n_web_gom.js
const fs = require('fs');
const path = require('path');
const WEB = 'F:/Project/112_Quanly/noVNC';
const RA = path.join(__dirname, 'i18n', 'web_nguon.tsv');

function khoi(src, mo) {
  const i = src.indexOf(mo);
  if (i < 0) throw new Error('không thấy ' + mo);
  let j = src.indexOf('{', i), sau = 0;
  for (let k = j; k < src.length; k++) {
    const c = src[k];
    if (c === "'" || c === '"' || c === '`') {                       // bỏ qua chuỗi
      const q = c; k++;
      while (src[k] !== q) { if (src[k] === '\\') k++; k++; }
      continue;
    }
    if (c === '/' && src[k + 1] === '/') { k = src.indexOf('\n', k); continue; }
    if (c === '{') sau++;
    if (c === '}' && --sau === 0) return Function('return ' + src.slice(j, k + 1))();
  }
  throw new Error('khối chưa đóng: ' + mo);
}

const EN = Object.assign({},
  khoi(fs.readFileSync(path.join(WEB, 'ui.html'), 'utf8'), 'const EN = {'),
  khoi(fs.readFileSync(path.join(WEB, 'xem_me.js'), 'utf8'), 'Object.assign(EN, {'));
const cu = new Map();
if (fs.existsSync(RA)) {
  for (const d of fs.readFileSync(RA, 'utf8').split('\n').slice(1)) {
    const c = d.split('\t'); if (c.length >= 3) cu.set(c[1].replace(/¶/g, '\n'), +c[0]);
  }
}
let max = Math.max(0, ...cu.values());
const hang = [];
for (const [vi, en] of Object.entries(EN)) {
  const so = cu.has(vi) ? cu.get(vi) : ++max;
  hang.push([so, vi, en]);
}
hang.sort((a, b) => a[0] - b[0]);
const sach = (s) => String(s).replace(/\t/g, ' ').replace(/\r?\n/g, '¶');
fs.writeFileSync(RA, 'so\tvi\ten\n' + hang.map((h) => [h[0], sach(h[1]), sach(h[2])].join('\t')).join('\n') + '\n');
console.log(RA, hang.length, 'câu');
