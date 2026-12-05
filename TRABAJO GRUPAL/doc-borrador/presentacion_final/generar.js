// Genera Presentacion_Final_EPP_YOLO26.pptx a partir de cifras.json (salida de cifras.py).
// Estilo tomado de la presentación del parcial: Cambria/Calibri, azul noche, verde azulado y ámbar.
//
// Uso (desde TRABAJO GRUPAL/):
//   NODE_PATH=~/.cache/epp_vc/deck/node_modules node doc-borrador/presentacion_final/generar.js
// Opcional: segundo argumento con el .pptx de salida.

const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const AQUI = __dirname;
const IMG = (f) => path.join(AQUI, "img", f);
const CIF = JSON.parse(fs.readFileSync(path.join(AQUI, "cifras.json"), "utf8"));
const SALIDA = process.argv[2] || path.join(AQUI, "..", "Presentacion_Final_EPP_YOLO26.pptx");

// ---------- formato ----------
const nb = " ";
const f = (x, d = 3) => x.toFixed(d).replace(".", ",");
const fs_ = (x, d = 3) => (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d).replace(".", ",");
const NOMBRE = { yolov8n: "YOLOv8n", yolo11n: "YOLO11n", yolo26n: "YOLO26n" };
const NUM = ["cero", "una", "dos", "tres", "cuatro", "cinco"];
const nSem = CIF.n_semillas;
const nSemTxt = NUM[nSem] || String(nSem);
const T_ = CIF.tabla;
const dTab = (a, b, met) => T_[a][met][0] - T_[b][met][0];
const sdMax = Math.max(...CIF.modelos.map((m) => T_[m]["mAP50-95"][1]));
const semillas = [...CIF.semillas].sort((a, b) => [42, 7, 123, 2026].indexOf(a) - [42, 7, 123, 2026].indexOf(b));

// ---------- paleta (de la presentación del parcial) ----------
const P = {
  noche: "10202B", tinta: "14212B", texto: "44525C", suave: "5A6872", gris: "9FB3BB",
  fondo: "F6F4EE", tarjeta: "FDFCF8", borde: "DAD6CA",
  teal: "0B7A70", tealClaro: "E3F1EF", ambar: "E89B1C", ambarOsc: "B26F0A", ambarClaro: "FBF1DF",
};
const COL_MOD = { yolov8n: P.gris, yolo11n: P.suave, yolo26n: P.teal };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,33 × 7,5
pres.title = "Detección de casco y chaleco con YOLO26 · Examen final";
pres.author = "Grupo 02";
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };

const W = 13.333, M = 0.6;
const PIE = "Detección de casco y chaleco con YOLO26 · Examen final";

pres.defineSlideMaster({
  title: "OSCURO",
  background: { color: P.noche },
  objects: [
    { text: { text: PIE, options: { x: M, y: 7.0, w: 8, h: 0.3, fontFace: "Calibri", fontSize: 9, color: P.gris } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontFace: "Calibri", fontSize: 9, color: P.gris, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: P.fondo },
  objects: [
    { placeholder: { options: { name: "titulo", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.95, fontFace: "Cambria", fontSize: 26, color: P.noche, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: PIE, options: { x: M, y: 7.0, w: 8, h: 0.3, fontFace: "Calibri", fontSize: 9, color: P.suave } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.0, w: 0.6, h: 0.3, fontFace: "Calibri", fontSize: 9, color: P.suave, align: "right" },
});

const nueva = (titulo, notas) => {
  const s = pres.addSlide({ masterName: "CONTENIDO" });
  s.addText(titulo, { placeholder: "titulo" });
  if (notas) s.addNotes(notas);
  return s;
};
const sinCorte = (t) => (typeof t === "string" ? t.replace(/(\d) (\d{3})/g, "$1" + nb + "$2") : t.map((r) => ({ ...r, text: r.text.replace(/(\d) (\d{3})/g, "$1" + nb + "$2") })));
const txt = (s, t, o) => s.addText(sinCorte(t), { isTextBox: true, fontFace: "Calibri", color: P.texto, margin: 0, valign: "top", ...o });
const tarjeta = (s, x, y, w, h, o = {}) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: o.fill || P.tarjeta }, line: { color: o.line || P.borde, width: o.lw || 0.75 } });
const circulo = (s, x, y, d, n, color = P.teal) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color } });
  s.addText(String(n), { isTextBox: true, x, y, w: d, h: d, align: "center", valign: "middle", fontFace: "Cambria", fontSize: 14, bold: true, color: "FFFFFF", margin: 0 });
};
const ejes = {
  catAxisLabelColor: P.texto, valAxisLabelColor: P.suave, catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, valGridLine: { color: "E4E1D8", size: 0.5 }, catGridLine: { style: "none" },
  legendFontFace: "Calibri", legendFontSize: 11, legendColor: P.texto, dataLabelFontFace: "Calibri", dataLabelFontSize: 9,
  dataLabelColor: P.texto, catAxisLineShow: false, valAxisLineShow: false,
};

// =====================================================================
// D1 · Título
{
  const s = pres.addSlide({ masterName: "OSCURO" });
  txt(s, "VISIÓN POR COMPUTADORA · MAESTRÍA EN IA · UNMSM", { x: M, y: 0.7, w: 9, h: 0.35, fontSize: 11, bold: true, color: P.ambar, charSpacing: 3 });
  s.addText("Detección de casco y chaleco en obras con YOLO26n: comparación con dos generaciones previas bajo un protocolo idéntico", {
    isTextBox: true, x: M, y: 1.45, w: 10.6, h: 2.3, fontFace: "Cambria", fontSize: 36, color: "FFFFFF", margin: 0, valign: "top",
  });
  txt(s, "¿Mejora YOLO26n a YOLOv8n y YOLO11n en la escala nano, con los mismos datos y el mismo protocolo?", { x: M, y: 3.95, w: 10.6, h: 0.5, fontSize: 16, color: "D5E0E4" });
  txt(s, "Partición sin fuga · " + nSemTxt + " semillas por modelo · intervalos por bootstrap de grupos", { x: M, y: 4.5, w: 10.6, h: 0.4, fontSize: 14, color: P.ambar, italic: true });
  txt(s, "Eladio Abel Condori · Eduardo Ramirez Benavides · Javier Villegas Lainas · Juan Gonzalo Azabache Carrillo · Arnold Alvarado Giron", { x: M, y: 5.55, w: 12, h: 0.35, fontSize: 12, color: "FFFFFF" });
  txt(s, "Grupo 02 · Examen final · 12 de diciembre de 2026", { x: M, y: 6.0, w: 8, h: 0.3, fontSize: 11, color: P.gris });
  s.addNotes("0:15 · Buenos días. Somos el Grupo 02. Nuestra pregunta es si YOLO26n, la versión más reciente, detecta casco y chaleco mejor que YOLOv8n y YOLO11n en la escala nano, con los mismos datos y el mismo protocolo.");
}

// =====================================================================
// D2 · Problema y vacío
{
  const s = nueva("Verificar el EPP a mano falla, y ningún estudio evalúa aún YOLO26",
    "0:50 · Los trabajadores se quitan el casco o el chaleco, y la inspección manual se equivoca entre un 12 y un 15 %. Las obras ya graban imágenes, así que un detector puede vigilar esto. Revisamos la literatura con PRISMA en Scopus: de 75 estudios incluidos, 37 usan YOLO y ninguno evalúa YOLO26. Ese es el vacío que cubrimos.");
  const items = [
    ["Se omiten", "Los trabajadores se quitan el casco o el chaleco por incomodidad o descuido."],
    ["Tienen costo", "Sin casco hay más lesiones por caídas y por objetos que caen."],
    ["Se verifican mal", "La inspección manual es laboriosa y se equivoca entre un 12 % y un 15 %."],
  ];
  items.forEach(([t, d], i) => {
    const y = 1.6 + i * 1.2;
    tarjeta(s, M, y, 6.2, 1.0);
    circulo(s, M + 0.25, y + 0.25, 0.5, i + 1);
    txt(s, t, { x: M + 1.0, y: y + 0.14, w: 5.0, h: 0.35, fontSize: 16, bold: true, color: P.noche });
    txt(s, d, { x: M + 1.0, y: y + 0.5, w: 5.0, h: 0.45, fontSize: 13 });
  });
  txt(s, "Las obras ya capturan imágenes: un detector puede vigilar el EPP en ellas.", { x: M, y: 5.35, w: 6.2, h: 0.6, fontSize: 15, bold: true, color: P.teal });

  const x0 = 7.3, w0 = W - M - x0;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0, y: 1.6, w: w0, h: 4.4, rectRadius: 0.06, fill: { color: P.noche }, line: { color: P.noche } });
  txt(s, "REVISIÓN PRISMA 2020 · SCOPUS 2021–2026", { x: x0 + 0.4, y: 1.85, w: w0 - 0.8, h: 0.3, fontSize: 10, bold: true, color: P.ambar, charSpacing: 2 });
  const stats = [["158 → 75", "registros identificados → estudios incluidos"], ["37 de 75", "usan un detector YOLO"], ["0", "entrenan o evalúan YOLO26"]];
  stats.forEach(([n, d], i) => {
    const y = 2.35 + i * 1.2;
    txt(s, n, { x: x0 + 0.4, y, w: w0 - 0.8, h: 0.65, fontFace: "Cambria", fontSize: 34, color: i === 2 ? P.ambar : "FFFFFF" });
    txt(s, d, { x: x0 + 0.4, y: y + 0.66, w: w0 - 0.8, h: 0.35, fontSize: 13, color: "D5E0E4" });
  });
}

// =====================================================================
// D3 · Datos
{
  const s = nueva("Tres fuentes públicas, 20 944 imágenes y dos clases desbalanceadas",
    "0:30 · Unimos tres datasets públicos en dos clases: 20 944 imágenes, 47 700 cascos y 9 850 chalecos. Hay casi cinco cascos por cada chaleco, así que el chaleco es la clase difícil.");
  const cab = { bold: true, color: P.noche, fill: { color: P.tealClaro } };
  const filas = [
    [{ text: "Fuente", options: cab }, { text: "Imágenes", options: { ...cab, align: "right" } }, { text: "Cascos", options: { ...cab, align: "right" } }, { text: "Chalecos", options: { ...cab, align: "right" } }, { text: "Razón", options: { ...cab, align: "right" } }],
    ["PPE Combined Model v8", "18 521", "42 428", "6 448", "6,58 : 1"],
    ["Construction-PPE", "1 113", "1 734", "1 618", "1,07 : 1"],
    ["CHV", "1 310", "3 538", "1 784", "1,98 : 1"],
  ].map((r, i) => (i === 0 ? r : r.map((c, j) => ({ text: c.replace(/ /g, nb), options: { align: j ? "right" : "left" } }))));
  filas.push(["Corpus unificado", "20 944", "47 700", "9 850", "4,84 : 1"].map((c, j) => ({ text: c.replace(/ /g, nb), options: { bold: true, color: P.noche, align: j ? "right" : "left", fill: { color: P.tealClaro } } })));
  s.addTable(filas, { x: M, y: 1.6, w: 7.6, colW: [2.8, 1.2, 1.2, 1.2, 1.2], fontFace: "Calibri", fontSize: 13, color: P.texto, border: { type: "solid", pt: 0.75, color: P.borde }, fill: { color: P.tarjeta }, rowH: 0.42, margin: [0, 0.1, 0, 0.1], valign: "middle" });
  txt(s, "Descartado: Pictor-v3, con 1 646 cascos frente a 42 chalecos (39,2 : 1).", { x: M, y: 3.85, w: 7.6, h: 0.35, fontSize: 12, color: P.suave, italic: true });

  const x0 = 8.75, w0 = W - M - x0;
  tarjeta(s, x0, 1.6, w0, 2.5, { fill: P.ambarClaro, line: "E7CFA1" });
  txt(s, "4,84 : 1", { x: x0 + 0.35, y: 1.85, w: w0 - 0.7, h: 0.9, fontFace: "Cambria", fontSize: 48, color: P.ambarOsc });
  txt(s, "cascos por cada chaleco: el chaleco es la clase minoritaria y la más difícil", { x: x0 + 0.35, y: 2.85, w: w0 - 0.7, h: 0.9, fontSize: 14, color: P.texto });

  const ws = (W - 2 * M - 4 * 0.2) / 5, hs = ws * 0.8;
  for (let i = 0; i < 5; i++) s.addImage({ path: IMG(`muestra${i + 1}.jpg`), x: M + i * (ws + 0.2), y: 4.45, w: ws, h: hs, altText: "Muestra anotada del corpus" });
  txt(s, "Muestras de las tres fuentes con su anotación: casco en azul y chaleco en cian.", { x: M, y: 4.45 + hs + 0.08, w: 10, h: 0.3, fontSize: 11, color: P.suave });
}

// =====================================================================
// D4 · Fuga
{
  const fu = CIF.fuga;
  const s = nueva("El test del parcial tenía fuga: el 83 % de sus imágenes tenía una gemela en train o val",
    "1:10 · Al preparar el final revisamos la partición y encontramos un problema serio. Roboflow genera copias aumentadas de cada foto, y las particiones originales las repartían entre train y test. Con train intacto, el 82,8 % del test, 1 797 de 2 171 imágenes, tenía una copia exacta, una copia aumentada o una foto de la misma escena en train o val. Evaluamos los mismos pesos del parcial solo en las 374 imágenes limpias: YOLO26n baja de " + f(fu.completo.yolo26n.mAP50) + " a " + f(fu.estricto.yolo26n.mAP50) + " de mAP50, y en mAP50-95 los tres modelos quedan a menos de 0,007 entre sí. Es decir, la ventaja que presentamos en el parcial no se podía sostener con ese test.");
  const iw = 2.75;
  s.addImage({ path: IMG("gemela_test.jpg"), x: M, y: 1.65, w: iw, h: iw, altText: "Imagen de test" });
  s.addImage({ path: IMG("gemela_train.jpg"), x: M + iw + 0.2, y: 1.65, w: iw, h: iw, altText: "Su copia aumentada en train" });
  txt(s, [{ text: "Test", options: { bold: true, color: P.noche } }, { text: "  imagen evaluada", options: {} }], { x: M, y: 1.65 + iw + 0.08, w: iw, h: 0.3, fontSize: 12 });
  txt(s, [{ text: "Train", options: { bold: true, color: P.noche } }, { text: "  la misma foto, reflejada", options: {} }], { x: M + iw + 0.2, y: 1.65 + iw + 0.08, w: iw, h: 0.3, fontSize: 12 });

  const tipos = [["577", "copias exactas"], ["976", "copias aumentadas"], ["244", "fotos de la misma escena"]];
  tipos.forEach(([n, d], i) => {
    const x = M + i * 1.9;
    txt(s, n, { x, y: 4.95, w: 1.8, h: 0.55, fontFace: "Cambria", fontSize: 28, color: P.ambarOsc });
    txt(s, d, { x, y: 5.5, w: 1.8, h: 0.5, fontSize: 12 });
  });
  txt(s, "1 797 de 2 171 imágenes de test (82,8 %); en val, el 74,2 %.", { x: M, y: 6.1, w: 5.8, h: 0.35, fontSize: 13, bold: true, color: P.noche });

  const x0 = 6.75, w0 = W - M - x0;
  tarjeta(s, x0, 1.65, w0, 4.85);
  txt(s, "Los mismos pesos del parcial, evaluados de nuevo · mAP50", { x: x0 + 0.3, y: 1.8, w: w0 - 0.6, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  const mods = CIF.modelos;
  s.addChart(pres.charts.BAR, [
    { name: "Test original (2 171 imágenes)", labels: mods.map((m) => NOMBRE[m]), values: mods.map((m) => fu.completo[m].mAP50) },
    { name: "Solo imágenes sin gemela (374)", labels: mods.map((m) => NOMBRE[m]), values: mods.map((m) => fu.estricto[m].mAP50) },
  ], {
    x: x0 + 0.15, y: 2.2, w: w0 - 0.3, h: 3.4, barDir: "col", barGapWidthPct: 60, chartColors: [P.gris, P.ambar],
    valAxisMinVal: 0.75, valAxisMaxVal: 0.88, valAxisMajorUnit: 0.03, valAxisLabelFormatCode: "0.00",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", showLegend: true, legendPos: "b", ...ejes,
  });
  const d95 = Math.max(...mods.map((m) => fu.estricto[m]["mAP50-95"])) - Math.min(...mods.map((m) => fu.estricto[m]["mAP50-95"]));
  txt(s, "Sin gemelas, los tres modelos quedan a " + f(d95) + " entre sí en mAP50-95: la ventaja del parcial no se sostenía.", { x: x0 + 0.3, y: 5.7, w: w0 - 0.6, h: 0.7, fontSize: 13, color: P.teal, bold: true });
}

// =====================================================================
// D5 · Partición por grupos
{
  const s = nueva("Rehicimos la partición por grupos y la verificamos con un modelo independiente",
    "0:50 · Unimos en un mismo grupo todo lo que es copia o casi copia: md5 idéntico, hash perceptual parecido o similitud de ResNet50 de 0,88 o más, también con la imagen volteada. Después repartimos grupos enteros, 70/15/15, equilibrando clase y fuente. Quedan 14 660, 3 142 y 3 142 imágenes, con cero relaciones entre subconjuntos. Para no fiarnos de nuestro propio método, lo comprobamos con DINOv2, otro modelo: solo el 1,3 % del test supera 0,85 de similitud con train.");
  const pasos = [
    ["md5 idéntico", "el mismo archivo"],
    ["Hash perceptual", "dHash y RMS: la misma imagen recomprimida"],
    ["ResNet50 ≥ 0,88", "coseno, también con la imagen volteada"],
    ["Grupos enteros", "70 / 15 / 15, equilibrando clase y fuente"],
  ];
  const bw = 2.6, gap = (W - 2 * M - 4 * bw) / 3;
  pasos.forEach(([t, d], i) => {
    const x = M + i * (bw + gap);
    const ult = i === 3;
    tarjeta(s, x, 1.7, bw, 1.75, ult ? { fill: P.tealClaro, line: P.teal, lw: 1.25 } : {});
    circulo(s, x + 0.25, 1.92, 0.45, i + 1, ult ? P.ambar : P.teal);
    txt(s, t, { x: x + 0.25, y: 2.5, w: bw - 0.5, h: 0.35, fontSize: 15, bold: true, color: P.noche });
    txt(s, d, { x: x + 0.25, y: 2.88, w: bw - 0.5, h: 0.55, fontSize: 12 });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + bw + gap / 2 - 0.17, y: 2.43, w: 0.34, h: 0.3, fill: { color: P.ambar }, line: { color: P.ambar } });
  });
  txt(s, "Los pasos 1 a 3 unen imágenes en un mismo grupo (union-find); el paso 4 reparte grupos, nunca imágenes sueltas.", { x: M, y: 3.6, w: W - 2 * M, h: 0.35, fontSize: 12, color: P.suave, italic: true });

  const cards = [
    ["14 660 · 3 142 · 3 142", "imágenes de train · val · test; razón 4,84 : 1 en los tres"],
    ["0", "relaciones de grupo entre subconjuntos, y 0 archivos con el mismo md5"],
    ["1,3 %", "del test supera 0,85 de similitud con train+val según DINOv2, un modelo distinto"],
  ];
  const cw = (W - 2 * M - 2 * 0.3) / 3;
  cards.forEach(([n, d], i) => {
    const x = M + i * (cw + 0.3);
    tarjeta(s, x, 4.25, cw, 2.2, i === 2 ? { fill: P.noche, line: P.noche } : {});
    txt(s, n.replace(/(\d) (\d)/g, "$1" + nb + "$2"), { x: x + 0.3, y: 4.5, w: cw - 0.6, h: 0.8, fontFace: "Cambria", fontSize: i === 0 ? 24 : 40, color: i === 2 ? P.ambar : P.teal, valign: "middle" });
    txt(s, d, { x: x + 0.3, y: 5.4, w: cw - 0.6, h: 0.9, fontSize: 13, color: i === 2 ? "D5E0E4" : P.texto });
  });
}

// =====================================================================
// D6 · Protocolo
{
  const s = nueva("Tres modelos nano, un solo protocolo y " + nSemTxt + " semillas",
    "0:50 · Los tres parten de pesos COCO y se entrenan con el mismo diccionario de parámetros: 50 épocas, 640 píxeles y lote 32, en una T4 de Kaggle. Ultralytics eligió el optimizador MuSGD. YOLOv8n es la línea base. Repetimos todo con " + nSemTxt + " semillas para separar la diferencia real del azar del entrenamiento. La métrica principal es mAP50-95, y los intervalos salen de un bootstrap que remuestrea grupos de imágenes, no imágenes sueltas, porque las fotos de un mismo grupo no son independientes. Los tres modelos se evalúan con el mismo NMS; YOLO26n sin NMS queda algo por debajo.");
  const mods = [["Línea base", "YOLOv8n", "3 138 246 parámetros"], ["Intermedio", "YOLO11n", "2 605 126 parámetros"], ["Modelo evaluado", "YOLO26n", "2 534 372 parámetros, 19 % menos que la base"]];
  const cw = 2.45;
  mods.forEach(([k, n, d], i) => {
    const x = M + i * (cw + 0.2);
    const ev = i === 2;
    tarjeta(s, x, 1.65, cw, 1.85, ev ? { fill: P.tealClaro, line: P.teal, lw: 1.25 } : {});
    txt(s, k, { x: x + 0.22, y: 1.82, w: cw - 0.44, h: 0.3, fontSize: 11, bold: true, color: ev ? P.teal : P.suave });
    txt(s, n, { x: x + 0.22, y: 2.12, w: cw - 0.44, h: 0.55, fontFace: "Cambria", fontSize: 24, color: P.noche });
    txt(s, d.replace(/(\d) (\d)/g, "$1" + nb + "$2"), { x: x + 0.22, y: 2.72, w: cw - 0.44, h: 0.7, fontSize: 12 });
  });
  const chips = [["50", "épocas"], ["640", "tamaño de imagen"], ["32", "lote"], ["MuSGD", "lr0 0,01 (auto)"], ["T4", "GPU en Kaggle"], [String(nSem), "semillas por modelo"]];
  const chw = (3 * cw + 0.4 - 2 * 0.2) / 3;
  chips.forEach(([n, d], i) => {
    const x = M + (i % 3) * (chw + 0.2), y = 3.75 + Math.floor(i / 3) * 1.15;
    tarjeta(s, x, y, chw, 0.95);
    txt(s, n, { x: x + 0.2, y: y + 0.1, w: chw - 0.4, h: 0.45, fontFace: "Cambria", fontSize: 20, color: i === 5 ? P.ambarOsc : P.teal });
    txt(s, d, { x: x + 0.2, y: y + 0.55, w: chw - 0.4, h: 0.3, fontSize: 11, color: P.suave });
  });
  txt(s, "Ultralytics 8.4.226 · mismo entorno en todas las corridas · comprobado con sha1 de las listas de partición", { x: M, y: 6.15, w: 7.8, h: 0.3, fontSize: 11, color: P.suave });

  const x0 = 8.65, w0 = W - M - x0;
  const codigo = [
    "# idéntico para los tres modelos",
    "PROTOCOLO = dict(",
    "  epochs=50, imgsz=640,",
    "  batch=32, optimizer='auto',",
    "  patience=15, deterministic=True)",
    "",
    "for seed in " + JSON.stringify(semillas).replace(/,/g, ", ") + ":",
    "  for nombre in MODELOS:",
    "    YOLO(f'{nombre}.pt').train(",
    "      data=DATA, seed=seed,",
    "      **PROTOCOLO)",
  ].join("\n");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0, y: 1.65, w: w0, h: 3.05, rectRadius: 0.06, fill: { color: P.noche }, line: { color: P.noche } });
  txt(s, codigo, { x: x0 + 0.25, y: 1.85, w: w0 - 0.5, h: 2.7, fontFace: "Courier New", fontSize: 11, color: "E6EDF0" });
  const sinNms = CIF.errores["sin_nms_mAP50-95"].reduce((a, b) => a + b, 0) / nSem;
  tarjeta(s, x0, 4.9, w0, 1.8, { fill: P.ambarClaro, line: "E7CFA1" });
  txt(s, [
    { text: "Métrica principal: mAP50-95", options: { bold: true, color: P.noche, breakLine: true } },
    { text: "IC 95 % por bootstrap pareado que remuestrea grupos de imágenes (1 178 grupos en test).", options: { breakLine: true } },
    { text: "Mismo posprocesado para los tres: NMS con IoU 0,7. YOLO26n sin NMS: " + f(sinNms) + ".", options: {} },
  ], { x: x0 + 0.25, y: 5.02, w: w0 - 0.5, h: 1.6, fontSize: 12 });
}

// =====================================================================
// D7 · Resultado principal
{
  const t = CIF.tabla, B = CIF.bootstrap;
  const d268 = B["mAP50-95|yolo26n-yolov8n"], d2611 = B["mAP50-95|yolo26n-yolo11n"], d118 = B["mAP50-95|yolo11n-yolov8n"];
  const vic = CIF.victorias_raw["mAP50-95"];
  const s = nueva("YOLO26n gana en " + (vic.victorias_yolo26n === String(nSem) ? "todas las semillas" : vic.victorias_yolo26n + " de " + nSem + " semillas") + ": " + fs_(dTab("yolo26n", "yolov8n", "mAP50-95")) + " de mAP50-95 frente a la línea base",
    "1:10 · YOLO26n queda primero en " + vic.victorias_yolo26n + " de " + nSem + " semillas. Frente a la línea base gana " + f(d268[0]) + " de mAP50-95, con un intervalo del 95 % de " + f(d268[1]) + " a " + f(d268[2]) + ". Frente a YOLO11n gana " + f(d2611[0]) + ", con un intervalo de " + f(d2611[1]) + " a " + f(d2611[2]) + ". La desviación entre semillas no pasa de " + f(sdMax) + ", mucho menor que las diferencias. Es una mejora real pero modesta, de unas dos centésimas, y con un 19 % menos de parámetros que YOLOv8n.");
  const cab = { bold: true, color: P.noche, fill: { color: P.tealClaro }, align: "right" };
  const filas = [[{ text: "Modelo", options: { ...cab, align: "left" } }, { text: "mAP50-95", options: cab }, { text: "mAP50", options: cab }, { text: "AP50-95 chaleco", options: cab }]];
  CIF.modelos.forEach((m) => {
    const ev = m === "yolo26n";
    const o = { bold: ev, color: ev ? P.noche : P.texto, fill: { color: ev ? P.tealClaro : P.tarjeta } };
    const c = (met) => ({ text: f(t[m][met][0]) + " ± " + f(t[m][met][1]), options: { ...o, align: "right" } });
    filas.push([{ text: NOMBRE[m] + (m === "yolov8n" ? " (base)" : ""), options: { ...o, align: "left" } }, c("mAP50-95"), c("mAP50"), c("AP50-95_chaleco")]);
  });
  s.addTable(filas, { x: M, y: 1.65, w: 6.6, colW: [1.8, 1.6, 1.6, 1.6], fontFace: "Calibri", fontSize: 14, border: { type: "solid", pt: 0.75, color: P.borde }, rowH: 0.5, margin: [0, 0.12, 0, 0.12], valign: "middle" });
  txt(s, "Media ± desviación estándar entre " + nSemTxt + " semillas (" + semillas.join(", ") + "). Test: 3 142 imágenes, 7 155 cascos y 1 477 chalecos.", { x: M, y: 3.8, w: 6.6, h: 0.55, fontSize: 12, color: P.suave });
  tarjeta(s, M, 4.55, 6.6, 1.85, { fill: P.noche, line: P.noche });
  txt(s, fs_(dTab("yolo26n", "yolov8n", "mAP50-95")), { x: M + 0.35, y: 4.75, w: 2.6, h: 0.9, fontFace: "Cambria", fontSize: 44, color: P.ambar });
  txt(s, "mAP50-95 frente a YOLOv8n, con 19 % menos parámetros", { x: M + 0.35, y: 5.7, w: 2.7, h: 0.6, fontSize: 12, color: "D5E0E4" });
  txt(s, "≤ " + f(sdMax), { x: M + 3.5, y: 4.75, w: 2.8, h: 0.9, fontFace: "Cambria", fontSize: 44, color: "FFFFFF" });
  txt(s, "de desviación entre semillas: el azar del entrenamiento es mucho menor que la diferencia", { x: M + 3.5, y: 5.7, w: 2.85, h: 0.6, fontSize: 12, color: "D5E0E4" });

  // Diagrama de intervalos (forest plot) dibujado con formas
  const x0 = 7.6, w0 = W - M - x0, y0 = 1.65;
  tarjeta(s, x0, y0, w0, 4.75);
  txt(s, "Diferencia de mAP50-95 · IC 95 % bootstrap por grupos", { x: x0 + 0.3, y: y0 + 0.15, w: w0 - 0.6, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  const ax0 = x0 + 0.45, axW = w0 - 0.9, vmin = -0.005, vmax = 0.03;
  const X = (v) => ax0 + ((v - vmin) / (vmax - vmin)) * axW;
  const pares = [["YOLO26n − YOLOv8n", d268, P.teal], ["YOLO26n − YOLO11n", d2611, P.teal], ["YOLO11n − YOLOv8n", d118, P.suave]];
  const yA = y0 + 0.75, yB = y0 + 3.75;
  s.addShape(pres.shapes.LINE, { x: X(0), y: yA, w: 0, h: yB - yA, line: { color: P.ambar, width: 1.25, dashType: "dash" } });
  pares.forEach(([n, d, col], i) => {
    const y = yA + 0.35 + i * 0.95;
    txt(s, n + "   " + fs_(d[0]) + "  [" + f(d[1]) + " ; " + f(d[2]) + "]", { x: ax0 - 0.1, y: y - 0.05, w: axW + 0.1, h: 0.3, fontSize: 12, color: P.noche, bold: i < 2, fill: { color: P.tarjeta } });
    s.addShape(pres.shapes.LINE, { x: X(d[1]), y: y + 0.45, w: X(d[2]) - X(d[1]), h: 0, line: { color: col, width: 3 } });
    s.addShape(pres.shapes.OVAL, { x: X(d[0]) - 0.09, y: y + 0.36, w: 0.18, h: 0.18, fill: { color: col }, line: { color: "FFFFFF", width: 1 } });
  });
  s.addShape(pres.shapes.LINE, { x: ax0, y: yB, w: axW, h: 0, line: { color: P.borde, width: 1 } });
  [0, 0.01, 0.02, 0.03].forEach((v) => txt(s, f(v, 2), { x: X(v) - 0.3, y: yB + 0.05, w: 0.6, h: 0.25, fontSize: 10, color: P.suave, align: "center" }));
  txt(s, "Ningún intervalo toca el cero (línea discontinua).", { x: x0 + 0.3, y: y0 + 4.3, w: w0 - 0.6, h: 0.3, fontSize: 12, color: P.teal, bold: true });
}

// =====================================================================
// D8 · Por clase y tamaño
{
  const T = CIF.tamano, t = CIF.tabla;
  const dV = t.yolo26n["AP50-95_chaleco"][0] - t.yolov8n["AP50-95_chaleco"][0];
  const dC = t.yolo26n["AP50-95_casco"][0] - t.yolov8n["AP50-95_casco"][0];
  const vPeq = CIF.modelos.map((m) => T[m].chaleco_small);
  const s = nueva("La mejora va sobre todo al chaleco; los objetos pequeños siguen siendo el punto débil",
    "0:50 · Por clase, YOLO26n mejora el chaleco en " + f(dV) + " de AP50-95 frente a la base, y el casco solo en " + f(dC) + ". Es decir, mejora justo en la clase minoritaria. La distancia entre mAP50, de " + f(t.yolo26n.mAP50[0], 2) + ", y mAP50-95, de " + f(t.yolo26n["mAP50-95"][0], 2) + ", nos dice que el modelo encuentra el objeto pero ajusta peor la caja. Donde más fallan los tres es en los objetos pequeños: el casco pequeño se queda en " + f(T.yolo26n.casco_small, 2) + " frente a " + f(T.yolo26n.casco_large, 2) + " del grande. El chaleco pequeño sale aún más bajo, pero en test solo hay 23 y la cifra varía mucho entre semillas.");
  const cats = ["Casco pequeño", "Casco mediano", "Casco grande", "Chaleco pequeño", "Chaleco mediano", "Chaleco grande"];
  const keys = ["casco_small", "casco_medium", "casco_large", "chaleco_small", "chaleco_medium", "chaleco_large"];
  tarjeta(s, M, 1.65, 8.1, 4.8);
  txt(s, "AP50-95 por clase y tamaño de objeto (COCO) · media de " + nSemTxt + " semillas", { x: M + 0.3, y: 1.8, w: 7.5, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  s.addChart(pres.charts.BAR, CIF.modelos.map((m) => ({ name: NOMBRE[m], labels: cats, values: keys.map((k) => T[m][k]) })), {
    x: M + 0.15, y: 2.2, w: 7.8, h: 4.15, barDir: "col", barGapWidthPct: 45, chartColors: CIF.modelos.map((m) => COL_MOD[m]),
    valAxisMinVal: 0, valAxisMaxVal: 0.7, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", showValue: false, showLegend: true, legendPos: "t", ...ejes,
  });
  const x0 = 9.0, w0 = W - M - x0;
  const callouts = [
    [fs_(dV), "AP50-95 del chaleco, YOLO26n frente a YOLOv8n", P.teal, P.tarjeta],
    [fs_(dC), "AP50-95 del casco: la mejora es unas " + Math.round(dV / dC) + " veces menor", P.suave, P.tarjeta],
    [f(T.yolo26n.casco_small, 2), "AP50-95 del casco pequeño con YOLO26n (" + f(T.yolo26n.casco_large, 2) + " el grande). Chaleco pequeño: solo 23 en test", P.ambarOsc, P.ambarClaro],
  ];
  callouts.forEach(([n, d, col, fill], i) => {
    const y = 1.65 + i * 1.65;
    tarjeta(s, x0, y, w0, 1.45, { fill, line: fill === P.ambarClaro ? "E7CFA1" : P.borde });
    txt(s, n, { x: x0 + 0.3, y: y + 0.12, w: w0 - 0.6, h: 0.65, fontFace: "Cambria", fontSize: 32, color: col });
    txt(s, d, { x: x0 + 0.3, y: y + 0.8, w: w0 - 0.6, h: 0.6, fontSize: 12 });
  });
}

// =====================================================================
// D9 · Umbral y conteo
{
  const U = CIF.umbral.yolo26n;
  const s = nueva("Elegimos el umbral en validación, priorizando no dejar pasar a nadie sin EPP",
    "0:50 · No usamos el 0,25 por defecto. En validación, nunca en test, buscamos el umbral que maximiza F2, que pesa la exhaustividad cuatro veces más que la precisión, porque en obra un chaleco no detectado cuesta más que una falsa alarma. Para YOLO26n el umbral es " + f(U.tau_f2, 2) + ". Con él, la exhaustividad del chaleco sube de " + f(U.R_v_025, 2) + " a " + f(U.R_v_tau, 2) + ", a cambio de bajar la precisión de " + f(U.P_v_025, 2) + " a " + f(U.P_v_tau, 2) + ". Para contar, comparamos con las anotaciones: el error medio es de " + f(U.MAE_c_tau, 2) + " cascos por foto, frente a " + f(U.MAE_c_lb, 2) + " si siempre se predice la mediana. En conteo, los tres modelos no se distinguen de forma estable entre semillas.");
  tarjeta(s, M, 1.65, 6.0, 4.8);
  txt(s, "YOLO26n · chaleco en test, según el umbral", { x: M + 0.3, y: 1.8, w: 5.4, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  s.addChart(pres.charts.BAR, [
    { name: "τ = 0,25 (por defecto)", labels: ["Exhaustividad", "Precisión"], values: [U.R_v_025, U.P_v_025] },
    { name: "τ = " + f(U.tau_f2, 2) + " (F2, elegido en val)", labels: ["Exhaustividad", "Precisión"], values: [U.R_v_tau, U.P_v_tau] },
  ], {
    x: M + 0.15, y: 2.2, w: 5.7, h: 3.3, barDir: "col", barGapWidthPct: 55, chartColors: [P.gris, P.teal],
    valAxisMinVal: 0.4, valAxisMaxVal: 0.9, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", showLegend: true, legendPos: "b", ...ejes,
  });
  txt(s, "F2 pesa la exhaustividad 4 veces más que la precisión: un chaleco no detectado cuesta más que una falsa alarma.", { x: M + 0.3, y: 5.6, w: 5.4, h: 0.75, fontSize: 12, color: P.teal, bold: true });

  const x0 = 6.95, w0 = W - M - x0;
  tarjeta(s, x0, 1.65, w0, 4.8);
  txt(s, "Conteo por foto contra las anotaciones · error absoluto medio", { x: x0 + 0.3, y: 1.8, w: w0 - 0.6, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  s.addChart(pres.charts.BAR, [
    { name: "Línea base: siempre la mediana de train", labels: ["Cascos", "Chalecos"], values: [U.MAE_c_lb, U.MAE_v_lb] },
    { name: "YOLO26n con τ F2", labels: ["Cascos", "Chalecos"], values: [U.MAE_c_tau, U.MAE_v_tau] },
    { name: "YOLO26n con τ de mínimo error (val)", labels: ["Cascos", "Chalecos"], values: [U.MAE_c_min, U.MAE_v_min] },
  ], {
    x: x0 + 0.15, y: 2.2, w: w0 - 0.3, h: 3.3, barDir: "col", barGapWidthPct: 45, chartColors: [P.gris, P.teal, P.ambar],
    valAxisMinVal: 0, valAxisMaxVal: 1.8, valAxisMajorUnit: 0.3, valAxisLabelFormatCode: "0.0",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", showLegend: true, legendPos: "b", ...ejes,
  });
  txt(s, "En conteo los tres modelos no se distinguen de forma estable; contar pide un umbral más alto que alertar.", { x: x0 + 0.3, y: 5.6, w: w0 - 0.6, h: 0.75, fontSize: 12, color: P.ambarOsc, bold: true });
}

// =====================================================================
// D9b · Errores con τ: matriz y ejemplos del test nuevo
{
  const E = CIF.errores, mz = E.matriz_s42;
  const nd = Object.values(E.chaleco_no_detectado);
  const ndMed = nd.reduce((a, b) => a + b, 0) / nd.length;
  const pct = Math.round((100 * ndMed) / E.chalecos_test);
  const tauTxt = f(mz.tau, 2);
  const s = nueva("Con τ sobran falsas alarmas, y aún se escapan unos " + Math.round(ndMed) + " de " + E.chalecos_test.toString().replace(/\B(?=(\d{3})+(?!\d))/g, nb) + " chalecos",
    "0:40 · Así se ven los errores con el umbral elegido. En la matriz de YOLO26n, semilla 42, casco y chaleco casi no se confunden. Los errores son de dos tipos: falsas alarmas, que son muchas porque F2 prioriza no perder objetos, y objetos sin detectar: unos " + Math.round(ndMed) + " de " + E.chalecos_test + " chalecos de media, el " + pct + " %. A la derecha, dos fotos del test nuevo: un acierto y un fallo típico, un chaleco cortado por el borde de la imagen.");
  const x0 = M, w0 = 5.55;
  tarjeta(s, x0, 1.65, w0, 4.8);
  txt(s, "YOLO26n · semilla 42 · τ = " + tauTxt + " · test (filas: real)", { x: x0 + 0.3, y: 1.8, w: w0 - 0.6, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  const et = ["casco", "chaleco", "fondo"];
  const cab = { bold: true, color: P.noche, fill: { color: P.tealClaro }, align: "center" };
  const filas = [[{ text: "Real \\ Predicho", options: { ...cab, align: "left", fontSize: 11 } }, ...et.map((e) => ({ text: e, options: cab }))]];
  mz.conteos.forEach((fila, i) => {
    const tot = fila.reduce((a, b) => a + b, 0);
    filas.push([{ text: et[i], options: { ...cab, align: "left" } }, ...fila.map((v, j) => {
      if (i === 2 && j === 2) return { text: "—", options: { align: "center", color: P.gris, fill: { color: P.tarjeta } } };
      const p = v / tot, diag = i === j, fn = i === 1 && j === 2;
      const fill = diag ? P.teal : fn ? P.ambar : p > 0.15 ? P.ambarClaro : P.tarjeta;
      return { text: v.toString().replace(/\B(?=(\d{3})+(?!\d))/g, nb) + "  (" + f(p, 2) + ")", options: { align: "center", bold: diag || fn, color: diag || fn ? "FFFFFF" : P.texto, fill: { color: fill } } };
    })]);
  });
  s.addTable(filas, { x: x0 + 0.3, y: 2.3, w: w0 - 0.6, colW: [1.35, 1.2, 1.2, 1.2], fontFace: "Calibri", fontSize: 13, border: { type: "solid", pt: 0.75, color: P.borde }, rowH: 0.55, margin: [0, 0.06, 0, 0.06], valign: "middle" });
  txt(s, String(Math.round(ndMed)), { x: x0 + 0.3, y: 4.65, w: 1.5, h: 0.75, fontFace: "Cambria", fontSize: 40, color: P.ambarOsc });
  txt(s, "chalecos sin detectar de " + String(E.chalecos_test).replace(/\B(?=(\d{3})+(?!\d))/g, nb) + " (" + pct + " %), media de " + nSemTxt + " semillas; entre " + Math.min(...nd) + " y " + Math.max(...nd) + ".", { x: x0 + 1.85, y: 4.72, w: w0 - 2.15, h: 0.7, fontSize: 12 });
  txt(s, "La fila «fondo» son falsas alarmas: superan a las omisiones, el precio de priorizar la exhaustividad.", { x: x0 + 0.3, y: 5.55, w: w0 - 0.6, h: 0.75, fontSize: 12, color: P.teal, bold: true });

  const xi = x0 + w0 + 0.3, wi = W - M - xi, hi = wi * 1417 / 1978;
  s.addImage({ path: IMG("ejemplos_test_s42.png"), x: xi, y: 1.65, w: wi, h: hi, altText: "Acierto y fallo de YOLO26n en dos imágenes del test nuevo" });
  txt(s, "Dos imágenes del test por grupos (CHV). Arriba, acierto; abajo, chaleco cortado por el borde que el modelo no detecta.", { x: xi, y: 1.65 + hi + 0.08, w: wi, h: 0.5, fontSize: 11, color: P.suave });
}

// =====================================================================
// D10 · Robustez y limitaciones
{
  const S = CIF.sensibilidad;
  const bl = S.bootstrap_lejano["mAP50-95|yolo26n-yolo11n"];
  const lej = S.subconjuntos.find((x) => x.startsWith("lejano"));
  const bandas = S.subconjuntos.filter((x) => x.startsWith("banda"));
  const etq = bandas.map((b) => b.replace("banda ", "").replace(/0\.(\d\d)/g, "0,$1").replace("1.00", "1,00").replace(/, /, " – "));
  const s = nueva("El orden se mantiene en el test más alejado de train; estas son nuestras limitaciones",
    "0:50 · DINOv2 todavía muestra fotos distintas de una misma sesión entre train y test. Por eso repetimos la evaluación solo con las " + S.imagenes[lej] + " imágenes de test menos parecidas a train. Todos bajan una centésima, pero el orden se mantiene: YOLO26n supera a YOLO11n por " + f(bl.dif) + ", con un intervalo de " + f(bl.ic95[0]) + " a " + f(bl.ic95[1]) + ". Nuestras limitaciones: solo evaluamos la escala nano y dos clases, no detectamos la ausencia de EPP, no evaluamos video, y los grupos gigantes de Roboflow quedaron en train.");
  tarjeta(s, M, 1.65, 7.0, 4.8);
  txt(s, "mAP50-95 según la similitud DINOv2 de cada imagen de test con train+val", { x: M + 0.3, y: 1.8, w: 6.4, h: 0.35, fontSize: 13, bold: true, color: P.noche });
  s.addChart(pres.charts.LINE, CIF.modelos.map((m) => ({ name: NOMBRE[m], labels: etq.map((e, i) => e + "\n(" + S.imagenes[bandas[i]] + " img.)"), values: bandas.map((b) => S["mAP50-95"][b][m]) })), {
    x: M + 0.15, y: 2.2, w: 6.7, h: 3.35, chartColors: CIF.modelos.map((m) => COL_MOD[m]), lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    valAxisMinVal: 0.45, valAxisMaxVal: 0.65, valAxisMajorUnit: 0.05, valAxisLabelFormatCode: "0.00", showLegend: true, legendPos: "t", ...ejes,
  });
  txt(s, "Test «lejano» (< 0,75, " + S.imagenes[lej] + " imágenes): YOLO26n − YOLO11n = " + fs_(bl.dif) + " [" + f(bl.ic95[0]) + " ; " + f(bl.ic95[1]) + "]", { x: M + 0.3, y: 5.65, w: 6.4, h: 0.7, fontSize: 13, color: P.teal, bold: true });

  const x0 = 7.95, w0 = W - M - x0;
  txt(s, "Limitaciones", { x: x0, y: 1.65, w: w0, h: 0.4, fontFace: "Cambria", fontSize: 18, color: P.noche });
  const lim = [
    ["Fotos de una misma sesión", "quedan entre splits (≈ 5–19 % del test según el umbral); se cuantifican con la figura de la izquierda."],
    ["Grupos gigantes en train", "un grupo de 6 697 imágenes no cabe en un 15 % sin romper las proporciones."],
    ["Alcance", "solo escala nano y dos clases; no se detecta la ausencia de EPP."],
    ["Sin video", "el conteo es por foto; no se evaluó seguimiento."],
  ];
  lim.forEach(([t_, d], i) => {
    const y = 2.15 + i * 1.08;
    tarjeta(s, x0, y, w0, 0.95);
    txt(s, [{ text: t_, options: { bold: true, color: P.noche, breakLine: true } }, { text: d, options: {} }], { x: x0 + 0.25, y: y + 0.1, w: w0 - 0.5, h: 0.8, fontSize: 12 });
  });
}

// =====================================================================
// D11 · Conclusión
{
  const t = CIF.tabla, B = CIF.bootstrap;
  const d268 = [dTab("yolo26n", "yolov8n", "mAP50-95")], dV = [dTab("yolo26n", "yolov8n", "AP50-95_chaleco")];
  const s = pres.addSlide({ masterName: "OSCURO" });
  s.addNotes("0:40 · En resumen: con una partición sin fuga y " + nSemTxt + " semillas, YOLO26n supera a YOLOv8n y a YOLO11n. La mejora es de unas dos centésimas de mAP50-95, se concentra en el chaleco y lo logra con menos parámetros. Hay dos lecciones. La primera: sin partición por grupos, la cifra del parcial estaba inflada. La segunda: el umbral se elige según el coste del error. Como trabajo futuro, queremos reservar una fuente completa para la prueba, añadir clases de ausencia de EPP y contar personas en video con seguimiento. Gracias.");
  s.addText("YOLO26n es la mejor opción nano para casco y chaleco, con una ventaja real pero pequeña", { isTextBox: true, x: M, y: 0.45, w: W - 2 * M, h: 1.2, fontFace: "Cambria", fontSize: 30, color: "FFFFFF", margin: 0, valign: "top" });
  const big = [
    [fs_(d268[0]), "mAP50-95 frente a YOLOv8n, en las " + nSemTxt + " semillas"],
    [fs_(dV[0]), "AP50-95 del chaleco: la clase minoritaria es la que más gana"],
    ["19 %", "menos parámetros que la línea base"],
  ];
  const cw = (W - 2 * M - 2 * 0.4) / 3;
  big.forEach(([n, d], i) => {
    const x = M + i * (cw + 0.4);
    txt(s, n, { x, y: 1.95, w: cw, h: 0.95, fontFace: "Cambria", fontSize: 48, color: P.ambar });
    txt(s, d, { x, y: 2.95, w: cw - 0.2, h: 0.6, fontSize: 14, color: "D5E0E4" });
  });
  const colw = (W - 2 * M - 0.6) / 2;
  txt(s, "Lo que aprendimos", { x: M, y: 3.95, w: colw, h: 0.35, fontSize: 14, bold: true, color: P.ambar });
  txt(s, [
    { text: "Sin partición por grupos, el test del parcial estaba inflado: lo detectamos y lo corregimos.", options: { bullet: true, breakLine: true } },
    { text: "El umbral se elige en validación según el coste del error, no con el 0,25 por defecto.", options: { bullet: true } },
  ], { x: M, y: 4.35, w: colw, h: 1.5, fontSize: 14, color: "FFFFFF", paraSpaceAfter: 6 });
  txt(s, "Trabajo futuro", { x: M + colw + 0.6, y: 3.95, w: colw, h: 0.35, fontSize: 14, bold: true, color: P.ambar });
  txt(s, [
    { text: "Reservar una fuente completa para la prueba (generalización entre dominios).", options: { bullet: true, breakLine: true } },
    { text: "Añadir clases de ausencia de EPP (sin casco, sin chaleco).", options: { bullet: true, breakLine: true } },
    { text: "Contar en video con seguimiento (ByteTrack o BoT-SORT).", options: { bullet: true } },
  ], { x: M + colw + 0.6, y: 4.35, w: colw, h: 1.5, fontSize: 14, color: "FFFFFF", paraSpaceAfter: 6 });
  txt(s, "Demo en vivo (YOLO26n final, τ = " + f(CIF.errores.matriz_s42.tau, 2) + "): http://213.136.69.236:8090/", { x: M, y: 6.2, w: 9, h: 0.35, fontSize: 13, color: "D5E0E4" });
}

pres.writeFile({ fileName: SALIDA }).then((n) => console.log("escrito", n));
