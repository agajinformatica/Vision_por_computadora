# Servicio de inferencia — despliegue

API que sirve el detector de casco y chaleco. Pensada para la **demo en vivo de la
defensa oral**, que vale 6 de los 20 puntos del examen final.

## Estado

| | |
|---|---|
| Servidor | Contabo VPS · `213.136.69.236` · Rocky Linux 9.8 |
| Ruta | `/opt/epp-yolo26` |
| Puerto | **8090** |
| Imagen | `epp-yolo26-epp-yolo26:latest` |
| Desplegado | 2026-10-09 ✅ · pesos finales el 2026-12-05 ✅ |
| Interfaz | v0.2 — visualización de cajas sobre la imagen |
| Modelo | ✅ YOLO26n semilla 42 (partición por grupos, sin fuga), τ = 0,13 |

## Endpoints

| Ruta | Qué hace |
|---|---|
| `GET /` | Interfaz de demostración: arrastrar imagen, ver detecciones dibujadas |
| `GET /salud` | Estado del servicio y si hay pesos cargados |
| `GET /docs` | Documentación interactiva de la API |
| `POST /detectar` | Recibe una imagen y un umbral opcional, devuelve detecciones en JSON |

Prueba: http://213.136.69.236:8090/salud

## La interfaz

Pensada para la **defensa oral**, donde se proyecta en aula:

- Las detecciones se dibujan sobre la imagen en un canvas, no se devuelven solo como JSON
- Ámbar para `casco`, verde azulado para `chaleco`: cálido contra frío, distinguibles sobre
  fotografías de obra, que suelen ser de tonos terrosos
- Fondo claro, porque los proyectores lavan los fondos oscuros
- **Umbral ajustable en vivo**: bajarlo hace aparecer falsos positivos y subirlo los elimina.
  Buen recurso si en la defensa preguntan por el compromiso precisión-exhaustividad
- Si no hay pesos, la barra superior lo indica y la página sigue siendo navegable

## Decisiones de diseño

- **Torch en variante CPU** (`/whl/cpu`): ~200 MB en lugar de ~2,5 GB. El servidor no
  tiene GPU, así que arrastrar CUDA sería desperdicio.
- **Carga diferida del modelo**: el contenedor arranca aunque no haya pesos. Permitió
  desplegar y validar antes de entrenar.
- **Red Docker propia** (`epp-yolo26_epp`): aislada de los 12 contenedores del stack
  de trabajo que ya corría en el servidor. No se tocó ninguno.

## Cuando haya modelo entrenado

```bash
# 1. Copiar los pesos desde donde los produjo Kaggle
scp best.pt root@213.136.69.236:/opt/epp-yolo26/pesos/

# 2. Reiniciar para que los tome
ssh root@213.136.69.236 "cd /opt/epp-yolo26 && docker compose restart"

# 3. Verificar
ssh root@213.136.69.236 "curl -s localhost:8090/salud"
```

Debe pasar a `"pesos_presentes": true`.

## Operación

```bash
cd /opt/epp-yolo26
docker compose logs -f        # ver registros
docker compose restart        # reiniciar
docker compose down           # detener y eliminar
docker compose up -d --build  # reconstruir tras cambios
```

## Nota de seguridad

El puerto 8090 está **expuesto a internet**, igual que el resto del stack del servidor.
Para un servicio de inferencia sin datos sensibles el riesgo es bajo, pero cualquiera
podría consumir CPU enviando imágenes.

Si se prefiere cerrarlo, cambiar en `docker-compose.yml`:

```yaml
ports:
  - "127.0.0.1:8090:8090"
```

y acceder por túnel SSH: `ssh -L 8090:localhost:8090 root@213.136.69.236`.

## Actualizar la demo a los pesos finales (5 dic 2026)

La demo del servidor todavía sirve los pesos del parcial (partición con fuga) con τ = 0,25. Los finales:

- **Pesos:** `resultados_semillas/semilla_42/yolo26n_best.pt`, ya copiado a `pesos/best.pt`. Entre las cuatro
  semillas se eligió por **validación** (mAP50-95 en val: 0,508; las otras, 0,506, 0,507 y 0,502), nunca por
  test. Los pesos antiguos quedan en `pesos/best_parcial_con_fuga.pt` (no se suben).
- **Umbral:** `UMBRAL: "0.13"` en `docker-compose.yml`, el τ que maximiza el F2 medio en validación para esos
  pesos. La barra de la página permite moverlo en vivo.

```bash
# desde experimento/despliegue
scp pesos/best.pt docker-compose.yml root@213.136.69.236:/opt/epp-yolo26/
ssh root@213.136.69.236 "cd /opt/epp-yolo26 && mv best.pt pesos/best.pt && docker compose up -d"
ssh root@213.136.69.236 "curl -s localhost:8090/salud"   # debe mostrar "umbral": 0.13
```

`docker compose up -d` (no `restart`) es necesario para que tome el nuevo `UMBRAL` del compose.

**Hecho el 5 dic 2026.** `/salud` responde `"umbral": 0.13` y el sha256 de `pesos/best.pt` en el servidor
coincide con el local (`9fa2f262…496b`). Prueba externa de `POST /detectar` (campo `imagen`): la primera
consulta tarda ≈ 12 s porque el modelo se carga en ese momento; las siguientes, ≈ 150 ms. **Antes de la
defensa, abrir la página y enviar una foto** para que el modelo ya esté cargado.
Lo anterior quedó en `/opt/epp-yolo26/respaldo_parcial/` (pesos y compose del parcial); para volver:
copiarlos a su sitio y `docker compose up -d`.

**Deslizador corregido y reconstruido (5 dic 2026).** Iba de 5 en 5 y redondeaba τ = 0,13 a 0,15; ahora
`step="1"`. La reconstrucción (`docker compose up -d --build`, ≈ 6 min) instaló Ultralytics 8.4.227 porque el
Dockerfile no fija versiones. Se comprobó que da las mismas detecciones que 8.4.226 (la del entrenamiento) en
local; la imagen de octubre, más antigua, añadía cajas de casco duplicadas de baja confianza. El `app.py`
anterior quedó en `respaldo_parcial/`.

## Verificador de cabeza (segunda etapa) — integrado en local, NO desplegado (9 dic 2026)

`app.py` carga, si existen, `pesos/verificador.pt` y `pesos/verificador.json`. Cada caja «casco» se recorta
igual que en el entrenamiento (cuadrado de 1,6 × el lado mayor, 128 px) y se descarta si p(sin casco) ≥ θ.
El detector y el chaleco no cambian. La página dibuja en gris punteado las cajas descartadas, y la respuesta de
`/detectar` trae `verificador: {activo, theta, descartadas}`. Para comparar, el formulario acepta
`verificar=false`.

- **Pesos:** `resultados_verificador/semilla_42/verificador_s42.pt` (misma semilla que `best.pt`), copiado como
  `pesos/verificador.pt` (sha256 `6dfa5a18…`).
- **θ = 0,311076:** `umbral.theta` de `resultados_verificador_s42.json`, elegido en validación (perder como
  mucho el 1 % de los cascos reales). Está en `pesos/verificador.json`.
- **Prueba local:** `ejemplo1.jpeg` conserva su casco; un calvo y una gorra del conjunto de desafío, que el
  detector solo tomaba por casco, se descartan (p ≥ 0,98).

Para subirlo al servidor (decisión del equipo; no se ha hecho):

```bash
# desde experimento/despliegue
scp app.py root@213.136.69.236:/opt/epp-yolo26/
scp pesos/verificador.pt pesos/verificador.json root@213.136.69.236:/opt/epp-yolo26/pesos/
ssh root@213.136.69.236 "cd /opt/epp-yolo26 && docker compose up -d --build"
ssh root@213.136.69.236 "curl -s localhost:8090/salud"   # debe mostrar "verificador": {"theta": 0.311076, ...}
```

Sin esos dos archivos la app funciona igual que antes (verificador inactivo).
