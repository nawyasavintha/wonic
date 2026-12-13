/* Unicode Sinhala -> FM-layout legacy font codes (for fonts such as "SINHA Samadi 2012"
   that have no Unicode Sinhala table and map glyphs onto ASCII keys).
   Covers the letters and signs used in names; verified glyph-by-glyph against the font. */
(function (global) {
  const C = {
    'ක': 'l', 'ඛ': 'L', 'ග': '.', 'ඝ': '>', 'ඞ': 'X', 'ච': 'p', 'ඡ': 'P', 'ජ': 'c', 'ඣ': 'CJ', 'ඤ': '{',
    'ට': 'g', 'ඨ': 'G', 'ඩ': 'v', 'ඪ': 'V', 'ණ': 'K', 'ඬ': '~', 'ත': ';', 'ථ': ':', 'ද': 'o', 'ධ': 'O',
    'න': 'k', 'ඳ': '|', 'ප': 'm', 'ඵ': 'M', 'බ': 'n', 'භ': 'N', 'ම': 'u', 'ඹ': 'U', 'ය': 'h', 'ර': 'r',
    'ල': ',', 'ව': 'j', 'ශ': 'Y', 'ෂ': 'I', 'ස': 'i', 'හ': 'y', 'ළ': '<', 'ෆ': '*',
  };
  const IND = { 'අ': 'w', 'ආ': 'wd', 'ඇ': 'we', 'ඈ': 'wE', 'ඉ': 'b', 'ඊ': 'B', 'උ': 'W', 'ඌ': 'W!', 'එ': 't', 'ඒ': 'ta', 'ඔ': 'T', 'ඕ': 'Ta', 'ඖ': 'T!' };
  // consonants whose ු / ූ use the short hooked forms ('=' / '+')
  const SHORT_U = new Set(['ක', 'ග', 'ත', 'භ', 'ශ']);
  // ready-made ligatures in the font
  const LIG = { 'ඳු': '\\', 'දු': 'Þ', 'රු': 're', 'රූ': 'rE' };
  const HAL = '්', ZWJ = '‍';

  function convert(text) {
    let out = '', i = 0;
    const s = text.normalize('NFC');
    while (i < s.length) {
      const ch = s[i];
      if (IND[ch]) { out += IND[ch]; i++; continue; }
      if (!C[ch]) {
        const sign = { 'ං': 'x', 'ඃ': '#' }[ch];
        out += sign !== undefined ? sign : ch; i++; continue;
      }
      // consonant cluster: C (+ ් ZWJ ර / ය)
      let base = ch, body = C[ch], j = i + 1, post = '';
      if (s[j] === HAL && s[j + 1] === ZWJ && (s[j + 2] === 'ර' || s[j + 2] === 'ය')) {
        post = s[j + 2] === 'ර' ? '%' : 'H'; j += 3;
      }
      const v = s[j] || '';
      let pre = '', tail = '';
      switch (v) {
        case 'ා': tail = 'd'; j++; break;
        case 'ැ': tail = 'e'; j++; break;
        case 'ෑ': tail = 'E'; j++; break;
        case 'ි': tail = 's'; j++; break;
        case 'ී': tail = 'S'; j++; break;
        case 'ු': case 'ූ':
          if (!post && LIG[base + v]) { body = LIG[base + v]; }
          else tail = SHORT_U.has(base) && !post ? (v === 'ු' ? '=' : '+') : (v === 'ු' ? 'q' : 'Q');
          j++; break;
        case 'ෘ': tail = 'D'; j++; break;
        case 'ෙ': pre = 'f'; j++; break;
        case 'ේ': pre = 'f'; tail = 'a'; j++; break;
        case 'ො': pre = 'f'; tail = 'd'; j++; break;
        case 'ෝ': pre = 'f'; tail = 'da'; j++; break;
        case 'ෞ': pre = 'f'; tail = '!'; j++; break;
        case 'ෛ': pre = 'ff'; j++; break;
        case HAL: tail = 'a'; j++; break;
      }
      out += pre + body + post + tail;
      i = j;
    }
    return out;
  }
  global.toFM = convert;
  if (typeof module !== 'undefined') module.exports = convert;
})(typeof window !== 'undefined' ? window : globalThis);
