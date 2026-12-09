# Protocolo: cabezas descubiertas, gorras y anotación parcial

**Estado:** borrador para que el equipo lo apruebe. Nada de lo que describe se ha ejecutado aún, salvo el
diagnóstico de la sección 1. **Fecha:** 8 de diciembre de 2026.

**Regla que gobierna todo el documento:** cada cifra que llegue al paper o a la exposición sale de un script
versionado en este repositorio y se puede regenerar. Las cifras de la sección 1 son exploratorias: sirven para
decidir y **no se citan** en el paper hasta que las produzca `09_evaluar_escenarios.py`.

---

## 1 · Diagnóstico (exploratorio, 8 dic)

### 1.1 El modelo casi no vio cabezas sin casco

Al pasar a dos clases se descartaron las imágenes sin casco ni chaleco, y con ellas la mayoría de las cabezas
descubiertas etiquetadas:

| Fuente | Cabezas sin casco etiquetadas | En imágenes descartadas |
|---|---:|---:|
| Roboflow (`NO-Hardhat`) | 12 965 | 10 247 (79 %) |
| Construction-PPE (`no_helmet`) | 485 | 473 (98 %) |

### 1.2 Las cabezas sin casco de los datos no son calvos ni gorras

Un mosaico de 48 recortes `NO-Hardhat` al azar muestra sobre todo **rostros frontales con cabello**, muchos con
mascarilla y fuera de obra: parecen venir de un subconjunto de detección de mascarillas. Hay unas 2 gorras y
casi ningún calvo. **Recuperar esas etiquetas no basta** para enseñar «calvo ≠ casco» ni «gorra ≠ casco».

### 1.3 Roboflow nunca anota casco y chaleco en la misma foto

«Combined Model» es una fusión de subconjuntos de una sola tarea. Combinaciones de etiquetas por imagen:
14 519 solo `Hardhat`, 2 922 solo `Safety Vest`, **0 con ambos**. Visto en mosaicos: en las fotos «solo
chaleco» hay cascos visibles sin anotar, y en las fotos «solo casco» hay chalecos visibles sin anotar.

Consecuencia en la partición por grupos:

| Subconjunto | Roboflow solo casco | Roboflow solo chaleco | Anotadas en ambas clases (CPPE + CHV) |
|---|---:|---:|---:|
| train | 10 767 | 2 197 | 1 696 |
| val | 2 359 | 420 | 363 |
| test | 2 351 | 427 | **364 (11,6 %)** |

- En entrenamiento, un casco visible en una foto «solo chaleco» se aprende como fondo, y al revés.
- En la prueba, un acierto sobre un objeto no anotado cuenta como falsa alarma. Explica parte de la precisión
  baja del chaleco en Roboflow (YOLO26n: P 0,507) frente a Construction-PPE (P 0,712).
- El paper habla de «criterios de anotación heterogéneos», pero **no dice** que el 88 % de las imágenes de
  prueba está anotado solo para una clase. Es lo primero que un evaluador atento puede encontrar.
- A favor: `INFORME_AGREGADO.md` §F ya trae las métricas por fuente, y en las dos fuentes anotadas por completo
  YOLO26n sigue primero en AP50-95 global (CHV 0,533 frente a 0,520; Construction-PPE 0,428 frente a 0,423,
  con solapamiento de las desviaciones).

### 1.4 La confusión depende del encuadre

Prueba contra la demo (YOLO26n semilla 42) con 320 cabezas sin casco de imágenes descartadas:

| Alto de la cabeza | n | Casco con τ 0,13 | Casco con τ 0,40 |
|---|---:|---:|---:|
| 40–100 px | 184 | 4 % | 1 % |
| 100–250 px | 84 | 10 % | 5 % |
| > 250 px (primer plano) | 26 | 50 % | 12 % |

Con una cámara de obra el error es bajo. En un primer plano, como el de una demo con el celular, es alto.

---

## 2 · Qué hay que medir y con qué datos

Los escenarios que preocupan no existen con etiquetas fiables en el corpus. Ninguna fuente distingue a un calvo
o a una gorra, y en Roboflow «sin chaleco anotado» no significa «sin chaleco». Por eso se separan dos
conjuntos de evaluación.

### 2.1 Conjunto A · cabezas descubiertas del corpus (automático)

- **Imágenes:** las que tienen `NO-Hardhat` o `no_helmet` y quedaron **fuera** del entrenamiento.
- **Control de fuga:** se descartan las que el criterio de `04b_particion_por_grupos.py` (md5, dHash con RMS,
  coseno ResNet50 ≥ 0,88 con volteo) relaciona con alguna imagen de train o val.
- **Métrica:** proporción de cabezas descubiertas a las que el modelo superpone un casco (IoU ≥ 0,3), con τ de
  F2 y con 0,25, por tamaño de la cabeza (< 32, 32–96 y > 96 px, los cortes del paper).
- **Modelos:** los tres, con las cuatro semillas y sus pesos `best.pt`. Se reporta media ± sd y bootstrap por
  grupos, como en el resto del paper.

### 2.2 Conjunto B · desafío, recolectado y anotado a mano

El único modo honesto de responder «¿confunde calvos y gorras?». Se **congela antes de pasar ningún modelo**.
No se usa para entrenar ni para elegir el umbral.

| Escenario | Con chaleco | Sin chaleco |
|---|---:|---:|
| Casco | 30 | 30 |
| Calvo | 30 | 30 |
| Cabello sin cubrir | 30 | 30 |
| Gorra o sombrero | 30 | 30 |

- **Encuadre:** la mitad en primer plano (cabeza > 96 px) y la mitad a distancia de obra.
- **Origen:** fotos propias del equipo con consentimiento de quien aparece, o imágenes con licencia que permita
  el uso (por ejemplo Pexels o Unsplash). Se registra en `desafio/fuentes.csv` el origen y la licencia de cada
  una.
- **Anotación:** cajas de casco, chaleco y cabeza descubierta, con un atributo de tipo (calvo, cabello, gorra,
  sombrero). La hace una persona y la revisa otra; se reporta el acuerdo.
- **Métricas:**
  - cabeza descubierta detectada como casco, por tipo y por encuadre;
  - exhaustividad del casco y del chaleco;
  - falsas alarmas de chaleco en las fotos «sin chaleco».
- **Limitación a declarar:** son unas 240 imágenes de un dominio distinto. Sirven para mostrar el modo de
  fallo, no para ordenar modelos con precisión.

### 2.3 Prueba anotada por completo

Se reportan en el paper, como resultado y no solo como anexo, las métricas sobre las 364 imágenes de prueba de
Construction-PPE y CHV. Ya se calculan en `06_agregar_semillas.py` (§F por fuente). Solo falta un agregado
conjunto de las dos fuentes.

---

## 3 · La solución y cómo se evaluaría

| Opción | Qué cambia | Problema principal |
|---|---|---|
| Subir τ del casco en la demo | Nada en el modelo | Baja la exhaustividad del casco. Es un ajuste de uso, no una solución |
| Tercera clase `cabeza_descubierta` con las etiquetas del corpus | Reentrenar | Las cabezas solo están anotadas en ~4 000 imágenes. En las 14 519 «solo casco» y en CHV hay cabezas descubiertas sin anotar que enseñarían lo contrario, y casi no hay calvos ni gorras (1.2) |
| Tercera clase con un conjunto anotado por completo para cabeza (por ejemplo SHWD, casco frente a cabeza) | Fuente nueva, partición por grupos de nuevo, reentrenar | Hay que verificar la licencia y la fuga. Cambian **todas** las cifras del paper |
| Dos etapas: detector + clasificador del recorte de la cabeza (casco, calvo, cabello, gorra) | Un modelo nuevo pequeño | Datos de recortes de gorras y calvos; más trabajo de ingeniería |

**Cualquier modelo nuevo** se evalúa igual que los actuales: cuatro semillas, partición por grupos sin fuga,
umbral elegido en validación y los conjuntos A, B y la prueba anotada por completo. Sus cifras entran al paper
generadas por script.

---

## 4 · Propuesta de alcance para el 12 de diciembre

1. **No reentrenar la comparación principal.** Repetirla con tres clases son 12 corridas de ~2 h en la T4, una
   partición nueva y todas las cifras del paper cambiadas a días de la defensa. El riesgo de una incoherencia
   entre código y paper es mayor que el beneficio.
2. **Medir y declarar.** Escribir `09_evaluar_escenarios.py` (conjuntos A y B y la prueba anotada por
   completo), correrlo con los 12 pesos y llevar sus cifras al paper:
   - un párrafo en Resultados;
   - la anotación parcial (88 %) y los calvos y gorras en Limitaciones;
   - una diapositiva de «peores casos».
3. **La tercera clase o las dos etapas, como trabajo futuro con el diagnóstico medido.** Si el equipo quiere
   igualmente un prototipo para la demo, se presenta solo con sus cifras del conjunto B y del script, y se
   declara en el paper.

## 5 · Decisiones del equipo

- [ ] Aprobar el alcance de §4 (o elegir reentrenar).
- [ ] Quién recolecta y quién anota el conjunto B, y para cuándo (propuesta: 9 y 10 dic).
- [ ] Confirmar que se congela el conjunto B antes de evaluarlo (fecha y commit).
