# Verificación independiente de la partición por grupos con DINOv2

**Para qué.** La partición por grupos (`04b_particion_por_grupos.py`) une imágenes usando md5, dHash/RMS y ResNet50.
Esta verificación busca, con un modelo distinto (DINOv2 ViT-S/14, autosupervisado), imágenes de val y de test que
todavía se parezcan a train. Si la partición dejara pasar copias, aparecerían aquí con similitud alta.

Se ejecutó el 3–4 dic 2026 en la laptop (CPU), con las listas `particiones_grupos/*.txt` (sha1 de test
`befa363b…`). Los scripts se guardan tal como se corrieron. Usan rutas absolutas y escriben en la carpeta actual;
el original y sus cachés están en `~/.cache/epp_vc/verificador/`.

| script | qué hace |
|---|---|
| `integ.py` | Integridad de las listas: sin repetidos, sin solapes entre splits, cubren el manifiesto, existen imágenes y etiquetas, instancias = informe |
| `md5.py` | md5 de cada archivo; busca contenido idéntico entre splits → `md5_cross.json` (vacío = ninguno) |
| `emb.py` | Embedding DINOv2 de cada imagen (224 px) y de su volteo horizontal, en bloques reanudables (`emb.log`) |
| `ana.py` | Para cada imagen de val/test, similitud coseno máxima con train (val) o con train+val (test), tomando el máximo con la versión volteada. Referencia: 3 000 imágenes de train contra el resto de train → `res.json` |
| `mos.py`, `mos2.py` | Mosaicos de parejas (imagen ↔ vecino más parecido) por rango de similitud, para inspección visual |

La similitud de cada imagen de test está en `../similitud_dinov2_test.csv`, que usa `08_sensibilidad_similitud.py`.

## Resultados

- **Integridad:** sin solapes entre splits y 0 archivos con el mismo md5 en dos splits.
- **Distribución de la similitud máxima:**

| conjunto | n | p50 | p90 | p95 | p99 | máx |
|---|---:|---:|---:|---:|---:|---:|
| test vs train+val | 3 142 | 0,674 | 0,781 | 0,806 | 0,855 | 0,951 |
| val vs train | 3 142 | 0,664 | 0,773 | 0,800 | 0,863 | 0,924 |
| train vs train (referencia, 3 000) | 3 000 | 0,880 | — | 1,000 | — | 1,000 |

  La referencia train–train es alta porque train conserva, a propósito, las copias aumentadas de Roboflow. Por eso
  dentro de train la mediana llega a 0,88. Entre splits el parecido es mucho menor: la partición separó las copias.

- **Imágenes de test por encima de cada umbral:**

| similitud ≥ | 0,90 | 0,85 | 0,82 | 0,80 | 0,75 | 0,70 |
|---|---:|---:|---:|---:|---:|---:|
| imágenes de test | 2 | 40 | 105 | 185 | 587 | 1 188 |
| % del test | 0,1 % | 1,3 % | 3,3 % | 5,9 % | 18,7 % | 37,8 % |

## Lectura de los mosaicos

Hay tres mosaicos comprimidos aquí; los originales a resolución completa están en la caché.

- `mos_test_top48_1.jpg` muestra las 24 parejas más parecidas, con similitud de 0,95 a 0,86. Solo la primera
  (0,951) es la misma foto con otro recorte. Varias más son **la misma sesión de fotos**: la misma persona o
  escena en otra toma. El resto solo comparte tema: chalecos de catálogo sobre fondo blanco, paneles solares,
  excavadoras.
- `mos_test_banda1_p90.jpg` muestra parejas alrededor del percentil 90 (≈0,78). Todavía aparecen tomas de una misma
  sesión, como el túnel y la persona del andamio, junto con escenas que solo se parecen.
- `mos_test_aleatorio_1.jpg` es una muestra al azar: en la mayoría la pareja es otra escena.

**Conclusión.** Las copias casi idénticas que quedan son muy pocas: unas 2 imágenes con similitud ≥ 0,90, y en
torno al 1–3 % si se incluyen copias muy aumentadas.

Lo que sí queda es una dependencia más débil, **fotos distintas de una misma sesión**. Se observa hasta
similitudes de ≈0,78 y puede afectar al 5–19 % del test, según el umbral. Ninguno de los tres métodos de la
partición une fotos distintas de una misma sesión, porque no son copias. Se declara como limitación y se cuantifica
con el análisis de sensibilidad (`08_sensibilidad_similitud.py`): el test «lejano» (< 0,75) excluye estas parejas.

Los porcentajes dependen del umbral y la frontera «misma sesión» se juzgó por inspección visual. Por eso el script
08 informa también por bandas, en lugar de depender de un único corte.
