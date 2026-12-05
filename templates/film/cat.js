// ambrosio-edit-viral · mascote opcional do "pulo do gato": gato 2D (SVG articulado). Cores: catSVG(p, w, {body, shade, stripe, cream, eye}). Peças com id próprio pra animar com M.kf:
//   <p>root (posição/escala/rotação do corpo inteiro, origem nos pés), <p>sq (squash/stretch, origem nos pés),
//   <p>tail (rabo, origem na base), <p>head (cabeça, origem no pescoço), <p>earL / <p>earR, <p>eyes (piscar = scaleY),
//   <p>pupL / <p>pupR (olhar = x/y), <p>pawL / <p>pawR (patas da frente), <p>legs (patas de trás).
// viewBox 0 0 400 420: os pés ficam em (200, 400).
window.catSVG = function (p, w = 300, o = {}) {
  const O = o.body || '#f59e3b', OD = o.shade || '#d9761e', ST = o.stripe || '#b85c12', CR = o.cream || '#fff1dc', PK = '#f7a3b5', INK = '#1d1410', EYE = o.eye || '#3ddc84';
  return `<svg id="${p}svg" width="${w}" height="${w * 1.05}" viewBox="0 0 400 420" style="overflow:visible">
  <defs>
    <radialGradient id="${p}gb" cx="45%" cy="35%" r="70%"><stop offset="0" stop-color="#ffb35c"/><stop offset=".7" stop-color="${O}"/><stop offset="1" stop-color="${OD}"/></radialGradient>
    <radialGradient id="${p}gh" cx="42%" cy="35%" r="70%"><stop offset="0" stop-color="#ffbd6e"/><stop offset=".75" stop-color="${O}"/><stop offset="1" stop-color="${OD}"/></radialGradient>
  </defs>
  <ellipse id="${p}shadow" cx="200" cy="404" rx="120" ry="16" fill="rgba(0,0,0,.28)"/>
  <g id="${p}root"><g id="${p}sq">
    <g id="${p}tail">
      <path d="M262 372 C330 372 362 330 352 262 C346 222 318 196 300 206 C286 214 300 232 312 246 C330 270 326 318 288 338 C276 344 264 348 252 350 Z" fill="${O}"/>
      <path d="M318 236 C326 244 333 254 336 262" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
      <path d="M340 290 C340 300 338 310 334 318" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
      <path d="M300 206 C292 210 290 220 298 228 C304 222 308 214 300 206Z" fill="${CR}"/>
    </g>
    <g id="${p}legs">
      <ellipse cx="128" cy="356" rx="66" ry="50" fill="${OD}"/>
      <ellipse cx="272" cy="356" rx="66" ry="50" fill="${OD}"/>
      <ellipse cx="112" cy="392" rx="40" ry="16" fill="${O}"/>
      <ellipse cx="288" cy="392" rx="40" ry="16" fill="${O}"/>
    </g>
    <path id="${p}body" d="M200 168 C262 168 292 236 296 300 C300 360 262 400 200 400 C138 400 100 360 104 300 C108 236 138 168 200 168Z" fill="url(#${p}gb)"/>
    <path d="M200 230 C236 230 252 290 250 330 C248 372 228 396 200 396 C172 396 152 372 150 330 C148 290 164 230 200 230Z" fill="${CR}"/>
    <path d="M118 262 C130 262 138 270 140 280" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <path d="M112 300 C126 300 136 308 138 318" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <path d="M282 262 C270 262 262 270 260 280" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <path d="M288 300 C274 300 264 308 262 318" stroke="${ST}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <g id="${p}pawL"><path d="M152 300 C150 336 150 370 152 392 C154 404 186 404 188 392 C190 370 190 336 186 300Z" fill="${O}"/><ellipse cx="170" cy="396" rx="24" ry="13" fill="${CR}"/><path d="M162 396v-8M178 396v-8" stroke="${OD}" stroke-width="3" stroke-linecap="round"/></g>
    <g id="${p}pawR"><path d="M214 300 C210 336 210 370 212 392 C214 404 246 404 248 392 C250 370 250 336 248 300Z" fill="${O}"/><ellipse cx="230" cy="396" rx="24" ry="13" fill="${CR}"/><path d="M222 396v-8M238 396v-8" stroke="${OD}" stroke-width="3" stroke-linecap="round"/></g>
    <g id="${p}head">
      <g id="${p}earL"><path d="M104 120 C96 70 104 30 118 18 C136 30 164 56 180 82 Z" fill="${O}"/><path d="M118 96 C114 70 118 48 124 40 C136 52 150 66 160 82 Z" fill="${PK}"/></g>
      <g id="${p}earR"><path d="M296 120 C304 70 296 30 282 18 C264 30 236 56 220 82 Z" fill="${O}"/><path d="M282 96 C286 70 282 48 276 40 C264 52 250 66 240 82 Z" fill="${PK}"/></g>
      <path d="M200 64 C276 64 318 110 318 160 C318 214 270 242 200 242 C130 242 82 214 82 160 C82 110 124 64 200 64Z" fill="url(#${p}gh)"/>
      <path d="M200 70 v30 M176 74 C180 84 182 92 182 100 M224 74 C220 84 218 92 218 100" stroke="${ST}" stroke-width="9" stroke-linecap="round" fill="none"/>
      <path d="M88 170 C70 168 58 162 50 154 M90 184 C72 186 60 186 48 182" stroke="${ST}" stroke-width="8" stroke-linecap="round" fill="none"/>
      <path d="M312 170 C330 168 342 162 350 154 M310 184 C328 186 340 186 352 182" stroke="${ST}" stroke-width="8" stroke-linecap="round" fill="none"/>
      <path d="M200 166 C236 166 262 186 262 206 C262 228 234 238 200 238 C166 238 138 228 138 206 C138 186 164 166 200 166Z" fill="${CR}"/>
      <g id="${p}eyes">
        <ellipse cx="150" cy="150" rx="27" ry="31" fill="${INK}"/>
        <ellipse cx="250" cy="150" rx="27" ry="31" fill="${INK}"/>
        <g id="${p}pupL"><ellipse cx="150" cy="152" rx="19" ry="23" fill="${EYE}"/><ellipse cx="150" cy="154" rx="9" ry="17" fill="${INK}"/><circle cx="141" cy="140" r="8" fill="#fff"/><circle cx="158" cy="164" r="3.5" fill="#fff"/></g>
        <g id="${p}pupR"><ellipse cx="250" cy="152" rx="19" ry="23" fill="${EYE}"/><ellipse cx="250" cy="154" rx="9" ry="17" fill="${INK}"/><circle cx="241" cy="140" r="8" fill="#fff"/><circle cx="258" cy="164" r="3.5" fill="#fff"/></g>
      </g>
      <path d="M188 184 C188 178 212 178 212 184 C212 190 204 196 200 198 C196 196 188 190 188 184Z" fill="${PK}"/>
      <path d="M200 198 v10 M200 208 C194 216 182 216 178 208 M200 208 C206 216 218 216 222 208" stroke="${INK}" stroke-width="4.5" stroke-linecap="round" fill="none"/>
      <g stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".85">
        <path d="M150 200 C120 196 96 196 72 200"/><path d="M152 210 C124 212 102 216 80 224"/>
        <path d="M250 200 C280 196 304 196 328 200"/><path d="M248 210 C276 212 298 216 320 224"/>
      </g>
    </g>
  </g></g>
</svg>`;
};
// origens de transformação (coordenadas do viewBox): chamar depois de inserir o SVG
window.catOrigins = function (p) {
  const set = (id, o) => { const e = document.getElementById(p + id); if (e) gsap.set(e, { svgOrigin: o }); };
  set('root', '200 400'); set('sq', '200 400'); set('tail', '262 360'); set('head', '200 236');
  set('earL', '140 100'); set('earR', '260 100'); set('eyes', '200 150'); set('pawL', '170 300'); set('pawR', '230 300'); set('legs', '200 380');
};
