'use strict';
// ---------- Công cụ nhỏ ----------
const $ = id => document.getElementById(id);
const so = (v, n = 0) => Number(v).toFixed(n).replace('.', ',');
const ngayViet = t => t.split('-').reverse().join('/');          // 2025-01-07 thành 07/01/2025
const ngayMay = t => t.trim().split('/').reverse().map(s => s.padStart(2, '0')).join('-');   // 1/7/2025 thành 2025-07-01
let TEN_MUC = [];
const NGUONG = [0, 50, 100, 150, 200, 300, 500];
const CACH = {
  moc: { ten: 'Mốc', ta: 'Chép lại số của ngày gần nhất', mau: 'var(--moc)' },
  R1: { ten: 'R1 (đoán điểm)', ta: 'Đoán ra số điểm AQI', mau: 'var(--r1)' },
  R3: { ten: 'R3 (quy đổi)', ta: 'Đoán ra điểm rồi đổi sang mức', mau: 'var(--r3)' },
  T1: { ten: 'T1 (đoán mức)', ta: 'Đoán thẳng ra mức', mau: 'var(--t1)' },
};
const tenMuc = i => `<span class="muc" style="--mau:var(--m${i})">${TEN_MUC[i]}</span>`;

async function goi(viec, duLieu = {}) {
  const r = await fetch('/' + viec, { method: 'POST', body: JSON.stringify(duLieu) })
    .catch(() => { throw Error('Không kết nối được. Kiểm tra cửa sổ Terminal còn chạy python app.py không.'); });
  const kq = await r.json();
  if (!r.ok) throw Error(kq.loi);
  return kq;
}

function hienChiDan(e, chu) {
  const h = $('chi-dan');
  h.innerHTML = chu; h.hidden = false;
  const x = Math.min(e.pageX + 14, scrollX + document.documentElement.clientWidth - h.offsetWidth - 8);
  h.style.left = x + 'px'; h.style.top = e.pageY - h.offsetHeight - 12 + 'px';
}
document.addEventListener('pointermove', e => {
  const t = e.target.closest?.('[data-chi]');
  if (t) hienChiDan(e, t.dataset.chi); else $('chi-dan').hidden = true;
});

// ---------- Biểu đồ bảy ngày, dùng cho cả hai phần đầu ----------
// d: {nhan:[7 nhãn], aqi:[7 số], nhanD, kq, dapAn}, keo: hàm gọi khi kéo một điểm
function veBayNgay(khung, d, keo) {
  const W = Math.max(khung.clientWidth, 340), hep = W < 620;
  const H = 360, T = 14, B = 48, L = 46, R = hep ? 14 : 118, cao = H - T - B;
  const cot = (W - L - R) / 9, X = i => L + cot * (i + .5);
  const moi = [...d.aqi.filter(v => v !== null)];
  if (d.kq) moi.push(d.kq.R1.diem, d.kq.moc.diem);
  if (d.dapAn != null) moi.push(d.dapAn);
  const lon = Math.max(...moi, 0);
  const max = keo ? (d.max ||= lon > 230 ? 500 : 260) : [120, 170, 260, 340, 500, 800].find(v => v >= lon * 1.08) || lon * 1.1;
  const Y = v => T + cao * (1 - v / max);
  let s = '';
  for (let i = 0; i < 6; i++) {                                     // nền sáu mức
    const tu = NGUONG[i], den = i === 5 ? max : Math.min(NGUONG[i + 1], max);
    if (tu >= max) break;
    s += `<rect x="${L}" y="${Y(den)}" width="${W - L - R}" height="${Y(tu) - Y(den)}" fill="var(--n${i})"/>`;
    s += `<text class="phu" x="${L - 8}" y="${Y(tu) + 4}" text-anchor="end">${tu}</text>`;
    const c = Y(tu) - Y(den), chu = hep ? [] : tachChu(TEN_MUC[i], 15);
    if (chu.length && c >= chu.length * 15) chu.forEach((t, k) =>
      s += `<text class="phu" x="${W - R + 10}" y="${(Y(tu) + Y(den)) / 2 + 5 + (k - (chu.length - 1) / 2) * 15}">${t}</text>`);
  }
  // ngày D-1: chưa có số liệu
  s += `<rect x="${X(7) - cot / 2}" y="${T}" width="${cot}" height="${cao}" fill="#fff" opacity=".62"/>`;
  tachChu('chưa có số liệu', hep ? 5 : 9).forEach((t, k) => s += `<text class="phu" x="${X(7)}" y="${T + cao / 2 + k * 17}" text-anchor="middle">${t}</text>`);
  s += `<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="var(--chu-phu)"/>`;
  [...d.nhan, 'D − 1', d.nhanD].forEach((t, i) => {
    s += `<text class="${i === 8 ? 'dam' : ''}" x="${X(i)}" y="${H - 27}" text-anchor="middle" ${hep ? 'style="font-size:11px"' : ''}>${hep && i < 7 && i % 2 ? '' : t}</text>`;
    if (!hep && d.phu?.[i]) s += `<text class="phu" x="${X(i)}" y="${H - 9}" text-anchor="middle">${d.phu[i]}</text>`;
  });
  // đường nối các ngày có số liệu, đứt ở chỗ thiếu
  let duong = '', lien = false;
  d.aqi.forEach((v, i) => { if (v === null) { lien = false; return; } duong += `${lien ? 'L' : 'M'}${X(i)} ${Y(v)}`; lien = true; });
  s += `<path d="${duong}" fill="none" stroke="var(--chu)" stroke-width="2" stroke-linejoin="round"/>`;
  d.aqi.forEach((v, i) => {
    if (v === null) { s += `<text class="phu" x="${X(i)}" y="${Y(0) - 10}" text-anchor="middle">thiếu</text>`; return; }
    s += `<circle cx="${X(i)}" cy="${Y(v)}" r="${keo ? 9 : 5.5}" fill="var(--chu)" stroke="#fff" stroke-width="2"/>`;
    s += `<text class="dam" x="${X(i)}" y="${Y(v) - (keo ? 16 : 12)}" text-anchor="middle">${v}</text>`;
    if (keo) s += `<rect class="keo" data-i="${i}" x="${X(i) - cot / 2}" y="${T}" width="${cot}" height="${cao}" fill="transparent"/>`;
  });
  if (d.kq) {                                                       // hai cách đoán ra điểm
    const x = X(8), xm = x + (hep ? 0 : 20), { moc, R1 } = d.kq;
    const y1 = Y(R1.diem), ym = Y(moc.diem);
    if (d.dapAn != null) s += `<line x1="${x}" x2="${x}" y1="${y1}" y2="${Y(d.dapAn)}" stroke="var(--r1)" stroke-width="2"/>`;
    s += `<rect data-chi="Mốc: ${so(moc.diem)} điểm" x="${xm - 6}" y="${ym - 6}" width="12" height="12" rx="2" fill="var(--moc)" stroke="#fff" stroke-width="2"/>`;
    s += `<circle data-chi="${CACH.R1.ten}: ${soDiem(R1.diem)} điểm" cx="${x}" cy="${y1}" r="8" fill="var(--r1)" stroke="#fff" stroke-width="2"/>`;
    if (d.dapAn != null) s += `<circle data-chi="Thực tế: ${d.dapAn} điểm" cx="${x}" cy="${Y(d.dapAn)}" r="8" fill="#fff" stroke="var(--chu)" stroke-width="3"/>`;
    // nhãn cạnh các điểm, đẩy ra để không chồng nhau
    const nhan = [[y1, `R1 ${so(R1.diem)}`], [ym, `Mốc ${so(moc.diem)}`]];
    if (d.dapAn != null) nhan.push([Y(d.dapAn), `Thực tế ${d.dapAn}`]);
    nhan.sort((a, b) => a[0] - b[0]);
    for (let k = 1; k < nhan.length; k++) nhan[k][0] = Math.max(nhan[k][0], nhan[k - 1][0] + 17);
    const du = nhan.at(-1)[0] - (Y(0) - 3);
    if (du > 0) nhan.forEach(n => n[0] -= du);
    nhan.forEach(([y, t]) => s += `<text class="dam" x="${x - 14}" y="${y + 5}" text-anchor="end" ${hep ? 'style="font-size:12px"' : ''}>${t}</text>`);
  }
  khung.innerHTML = `<svg viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="AQI bảy ngày và dự báo cho ngày D">${s}</svg>`;
  if (keo) {
    const svg = khung.firstChild;
    svg.onpointerdown = e => {
      const o = e.target.closest('.keo'); if (!o) return;
      e.preventDefault();
      const i = +o.dataset.i, hop = svg.getBoundingClientRect();
      const doi = ev => keo(i, Math.round(Math.min(max, Math.max(0, max * (1 - ((ev.clientY - hop.top) * H / hop.height - T) / cao)))));
      const thoi = () => { removeEventListener('pointermove', doi); removeEventListener('pointerup', thoi); removeEventListener('pointercancel', thoi); };
      addEventListener('pointermove', doi); addEventListener('pointerup', thoi); addEventListener('pointercancel', thoi);
      doi(e);
    };
  }
}
function tachChu(t, dai) {
  const dong = [''];
  for (const tu of t.split(' ')) (dong.at(-1) + ' ' + tu).trim().length > dai && dong.at(-1) ? dong.push(tu) : dong[dong.length - 1] = (dong.at(-1) + ' ' + tu).trim();
  return dong;
}

// ---------- Các khối chữ và bảng ----------
function veDauVao(khung, kq, aqi) {
  khung.innerHTML = `<div class="phep-tinh"><p>x₁, AQI của ngày gần nhất: <b>${kq.x1}</b></p>
    <p>x₂, trung bình bảy ngày: <b>${so(kq.x2, 2)}</b><span class="nho">(${aqi.join(' + ')}) / 7 = ${kq.tong} / 7</span></p>
    <p class="chu-thich">Mô hình chỉ nhìn hai số này.</p></div>`;
}
// 50,4953 thuộc mức Tốt. Nếu hiện 50,50 thì dễ tưởng là Trung bình, nên số sát ngưỡng hiện bốn chữ số.
const soDiem = v => so(v, NGUONG.some(n => n && v.toFixed(2) === n + '.50') ? 4 : 2);
function veBang(khung, kq, dapAn) {
  const co = dapAn && dapAn.aqi !== null;
  const dong = Object.entries(CACH).map(([k, c]) => {
    const v = kq[k], diem = v.diem === undefined ? 'không đoán điểm' : k === 'moc' ? so(v.diem) : soDiem(v.diem);
    return `<tr><td class="ten-cach"><i class="cham ${k === 'moc' ? 'vuong' : ''}" style="background:${c.mau}"></i>${c.ten}<small>${c.ta}</small></td>
      <td class="so">${v.diem === undefined ? `<span class="nho">${diem}</span>` : `<b>${diem}</b>`}${co && v.diem !== undefined ? `<span class="nho">lệch ${so(Math.abs(v.diem - dapAn.aqi), k === 'moc' ? 0 : 2)}</span>` : ''}</td>
      <td>${tenMuc(v.muc)}</td>${co ? `<td class="${v.muc === dapAn.muc ? 'dung">✓ Đúng' : 'sai">✕ Sai'}</td>` : ''}</tr>`;
  }).join('');
  khung.innerHTML = `<table><thead><tr><th>Cách</th><th class="so">Điểm AQI</th><th>Mức</th>${co ? '<th>Đoán mức</th>' : ''}</tr></thead><tbody>${dong}</tbody></table>`;
}
function veXacSuat(khung, T1) {
  const p = T1.xac_suat;
  khung.innerHTML = `<div class="thanh">${p.map((v, i) => `<i data-chi="${TEN_MUC[i]}: ${so(v * 100, 2)}%" style="--mau:var(--m${i});flex:${v} 0 0"></i>`).join('')}</div>
    <div class="ds-muc">${p.map((v, i) => `<div class="${i === T1.muc ? 'chon' : ''}" style="--mau:var(--m${i})"><b>${so(v * 100, 1)}%</b>${TEN_MUC[i]}</div>`).join('')}</div>`;
}

// ---------- Phần 1: xem một ngày ----------
let dangXem = null, luot = 0;
function veNgay() {
  if (!dangXem) return;
  const d = dangXem;
  veBayNgay($('do-thi-ngay'), {
    nhan: d.lich_su.map(h => ngayViet(h.ngay).slice(0, 5)), aqi: d.lich_su.map(h => h.aqi), nhanD: ngayViet(d.ngay).slice(0, 5),
    phu: ['', '', '', '', '', '', 'gần nhất', '', 'cần dự báo'], kq: d.ket_qua, dapAn: d.dap_an?.aqi,
  });
}
async function xemNgay(e) {
  e?.preventDefault();
  const lan = ++luot, yeuCau = { county: $('county').value, ngay: ngayMay($('ngay').value) };
  $('bao-ngay').textContent = ''; $('kq-ngay').hidden = true; dangXem = null;
  try {
    const d = await goi('du_bao', yeuCau);
    if (lan !== luot) return;
    dangXem = d;
    $('kq-ngay').hidden = false;
    $('ten-ngay').textContent = `${d.ten}, ngày ${ngayViet(d.ngay)}`;
    const du = !d.thieu.length;
    document.querySelectorAll('#kq-ngay .hai-cot, #kq-ngay h3, #xac-suat-ngay, #hang-dap-an').forEach(x => x.hidden = !du);
    if (du) {
      veDauVao($('dau-vao-ngay'), d.ket_qua, d.lich_su.map(h => h.aqi));
      veBang($('bang-ngay'), d.ket_qua); veXacSuat($('xac-suat-ngay'), d.ket_qua.T1);
      $('dap-an').textContent = 'Xem dự báo trước, rồi mở đáp án để biết mô hình đúng hay sai.'; $('dap-an').className = 'chu-thich'; $('mo-dap-an').disabled = false;
    } else {
      $('bao-ngay').textContent = `Không dự báo được vì thiếu số liệu của ${d.thieu.length} ngày: ${d.thieu.map(ngayViet).join(', ')}. Mô hình cần đủ bảy ngày liên tiếp.`;
    }
    veNgay();
  } catch (loi) { if (lan === luot) $('bao-ngay').textContent = loi.message; }
}
$('bieu-mau').onsubmit = xemNgay;
for (const id of ['county', 'ngay']) $(id).addEventListener('input', () => { luot++; dangXem = null; $('kq-ngay').hidden = true; $('bao-ngay').textContent = ''; });
$('mo-dap-an').onclick = async () => {
  const d = dangXem, lan = luot;
  try {
    const da = await goi('dap_an', { county: d.county, ngay: d.ngay });
    if (lan !== luot) return;
    $('mo-dap-an').disabled = true;
    if (da.aqi === null) return void ($('dap-an').textContent = 'Ngày này EPA không có số đo, nên không đối chiếu được.');
    d.dap_an = da; $('dap-an').className = '';
    $('dap-an').innerHTML = `Thực tế <b>${da.aqi}</b> điểm, ${tenMuc(da.muc)}`;
    veBang($('bang-ngay'), d.ket_qua, da); veNgay();
  } catch (loi) { $('dap-an').textContent = loi.message; }
};
document.querySelectorAll('[data-vd]').forEach(b => b.onclick = () => {
  const [c, t] = b.dataset.vd.split(' '); $('county').value = c; $('ngay').value = t; xemNgay();
});

// ---------- Phần 2: tự nhập số ----------
const nhap = { nhan: ['D − 8', 'D − 7', 'D − 6', 'D − 5', 'D − 4', 'D − 3', 'D − 2'], nhanD: 'D', aqi: [44, 41, 41, 38, 38, 38, 44],
  phu: ['', '', '', '', '', '', 'gần nhất', '', 'cần dự báo'] };
let dangGoi = false, canGoi = false;
$('o-nhap').innerHTML = nhap.nhan.map((t, i) => `<label><input data-o="${i}" inputmode="numeric" maxlength="3" aria-label="AQI ngày ${t}"></label>`).join('');
function veNhap() { veBayNgay($('do-thi-nhap'), nhap, (i, v) => { nhap.aqi[i] = v; dienO(); tinhNhap(); }); }
function dienO() { document.querySelectorAll('[data-o]').forEach(o => { if (o !== document.activeElement) o.value = nhap.aqi[o.dataset.o]; }); }
async function tinhNhap() {
  veNhap();
  if (dangGoi) { canGoi = true; return; }                           // đang chờ thì chỉ giữ yêu cầu cuối
  dangGoi = true;
  try {
    const { ket_qua } = await goi('tu_nhap', { aqi: nhap.aqi });
    nhap.kq = ket_qua; $('bao-nhap').textContent = '';
    veDauVao($('dau-vao-nhap'), ket_qua, nhap.aqi); veBang($('bang-nhap'), ket_qua); veXacSuat($('xac-suat-nhap'), ket_qua.T1); veNhap();
  } catch (loi) { $('bao-nhap').textContent = loi.message; }
  dangGoi = false;
  if (canGoi) { canGoi = false; tinhNhap(); }
}
$('o-nhap').oninput = e => {
  const v = e.target.value.trim();
  if (!/^\d+$/.test(v) || +v > 500) return void ($('bao-nhap').textContent = 'Nhập số nguyên từ 0 đến 500.');
  nhap.aqi[e.target.dataset.o] = +v; nhap.max = null; tinhNhap();
};
$('o-nhap').addEventListener('focusout', () => setTimeout(() => { dienO(); $('bao-nhap').textContent = ''; }));
document.querySelectorAll('[data-nhap]').forEach(b => b.onclick = () => { nhap.aqi = b.dataset.nhap.split(',').map(Number); nhap.max = null; dienO(); tinhNhap(); });

// ---------- Phần 3: kết quả cả năm ----------
let caNam = null;
function veCot(khung, nhom, chuoi, max, n, buoc) {
  const W = Math.max(khung.clientWidth, 340), hep = W < 620, H = 290, T = 26, B = 52, L = 40, cao = H - T - B;
  const rong = (W - L) / nhom.length, khe = hep ? 2 : 10, day = Math.min(24, (rong - 18) / chuoi.length - khe), Y = v => T + cao * (1 - v / max);
  let s = '';
  for (let v = 0; v <= max + 1e-9; v += buoc) s += `<line x1="${L}" x2="${W}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--ke)"/><text class="phu" x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${so(v, buoc < 1 ? 1 : 0)}</text>`;
  nhom.forEach((g, i) => {
    const giua = L + rong * (i + .5), dau = giua - (chuoi.length * (day + khe) - khe) / 2;
    chuoi.forEach((c, k) => {
      const v = g.gia_tri[k], x = dau + k * (day + khe), h = Math.max(Y(0) - Y(v), 0), r = Math.min(4, h);
      s += `<path d="M${x} ${Y(0)}V${Y(v) + r}q0 ${-r} ${r} ${-r}h${day - 2 * r}q${r} 0 ${r} ${r}V${Y(0)}z" fill="${CACH[c].mau}"/>`;
      if (!hep) s += `<text x="${x + day / 2}" y="${Y(v) - 6}" text-anchor="middle" style="font-size:12px">${so(Math.max(0, v - 1e-9), n)}</text>`;
      s += `<rect data-chi="${CACH[c].ten}, ${g.ten}: ${so(v, n)}" x="${x - 1}" y="${T}" width="${day + 2}" height="${cao}" fill="transparent"/>`;
    });
    tachChu(g.ten, Math.max(8, Math.floor(rong / 8))).slice(0, 3).forEach((t, k) => s += `<text class="phu" x="${giua}" y="${H - B + 19 + k * 15}" text-anchor="middle">${t}</text>`);
  });
  khung.innerHTML = `<div class="chu-giai">${chuoi.map(c => `<span><i class="cham vuong" style="background:${CACH[c].mau}"></i>${CACH[c].ten}</span>`).join('')}</div>
    <svg viewBox="0 0 ${W} ${H}" height="${H}">${s}</svg>`;
}
function veNam() {
  const d = caNam; if (!d) return;
  veCot($('cot-thay-doi'), d.theo_thay_doi.map(r => ({ ten: r.thay_doi + ' điểm', gia_tri: [+r.moc, +r.R1] })), ['moc', 'R1'], 80, 1, 20);
  const f = c => d.tung_muc.filter(r => r.phuong_phap === c);
  veCot($('cot-f1'), TEN_MUC.map((t, i) => ({ ten: t, gia_tri: ['Mốc', 'R3', 'T1'].map(c => +f(c)[i].F1) })), ['moc', 'R3', 'T1'], 1, 2, .2);
}
async function moNam() {
  if (!caNam) {
    try { caNam = await goi('ket_qua_ca_nam'); } catch (loi) { return void ($('tieu-de-nam').textContent = loi.message); }
    const ten = k => { const id = k === 'Mốc' ? 'moc' : k, c = CACH[id]; return `<td class="ten-cach"><i class="cham ${id === 'moc' ? 'vuong' : ''}" style="background:${c.mau}"></i>${c.ten}</td>`; };
    $('tieu-de-nam').textContent = `Kết quả trên ${caNam.tung_muc.filter(r => r.phuong_phap === 'T1').reduce((s, r) => s + +r.so_mau, 0).toLocaleString('vi-VN')} mẫu của năm 2025`;
    $('nam-diem').innerHTML = `<table><thead><tr><th>Cách</th><th class="so">Lệch trung bình (MAE)</th><th class="so">R²</th></tr></thead><tbody>${caNam.doan_diem.map(r => `<tr>${ten(r.phuong_phap)}<td class="so">${so(r.MAE, 2)}</td><td class="so">${so(r.R2, 3)}</td></tr>`).join('')}</tbody></table>`;
    $('nam-muc').innerHTML = `<table><thead><tr><th>Cách</th><th class="so">Macro-F1</th><th class="so">Đúng mức</th><th class="so">Phát hiện AQI trên 100</th></tr></thead><tbody>${caNam.doan_muc.map(r => `<tr>${ten(r.phuong_phap)}<td class="so">${so(r.MacroF1, 3)}</td><td class="so">${so(r.Accuracy * 100, 1)}%</td><td class="so">${r.phat_hien_tren_100} / ${+r.phat_hien_tren_100 + +r.bo_sot}</td></tr>`).join('')}</tbody></table>`;
    const them = t => (caNam.thu_them.find(r => r.cach === t) || {}).MAE;
    if (them('SVM')) $('nam-them').textContent = `Thử thêm sau khi đã biết kết quả: lấy trung bình x₁ và x₂ lệch ${so(them('Trung bình (x1 + x2) / 2'), 2)}, SVM lệch ${so(them('SVM'), 2)}.`;
  }
  veNam();
}

// ---------- Chuyển phần và khởi động ----------
const PHAN = ['ngay', 'nhap', 'nam'];
function moPhan(p) {
  for (const q of PHAN) { $('phan-' + q).hidden = q !== p; $('nut-' + q).setAttribute('aria-selected', q === p); }
  if (p === 'ngay') veNgay();
  if (p === 'nhap') { dienO(); tinhNhap(); }
  if (p === 'nam') moNam();
}
PHAN.forEach(p => $('nut-' + p).onclick = () => moPhan(p));
addEventListener('resize', () => { if (!$('phan-ngay').hidden) veNgay(); if (!$('phan-nhap').hidden) veNhap(); if (!$('phan-nam').hidden) veNam(); });
goi('thong_tin').then(d => {
  TEN_MUC = d.ten_muc;
  for (const c of d.county) $('county').add(new Option(c.ten, c.ma));
  $('county').value = '043';
  xemNgay();
}).catch(loi => $('bao-ngay').textContent = loi.message);
