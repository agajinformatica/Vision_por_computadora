"""Texto nuevo de la v4. Recibe las variables de armar_v4.py (todas calculadas desde agregado.json y demás
salidas del código) y devuelve los párrafos, las tablas y el registro de cifras usadas.

Las frases que dependen del sentido de un resultado (sube/baja, el IC incluye o no el cero) se eligen
con la cifra, nunca a mano.
"""


def construir(g):
    n1, n3, pct, ent, ms3, media, ic_pp = g['n1'], g['n3'], g['pct'], g['ent'], g['ms3'], g['media'], g['ic_pp']
    NB = g['NB']
    cif = {}

    def reg(k, v):
        cif[k] = v
        return v

    def pp(x):            # diferencia de tasas en puntos porcentuales
        return n1(100 * x)

    def excluye_cero(d):
        return d['ic95'][0] > 0 or d['ic95'][1] < 0

    # ── Cifras ───────────────────────────────────────────────────────────────────────────────────
    th, ta, tc = media(g['theta']), media(g['tau_alto']), media(g['theta_cl'])
    reg('theta_media', th); reg('tau_alto_media', ta); reg('theta_clasico_media', tc)
    trc, trs, vac, vas = (media(g[k]) for k in ('tr_c', 'tr_s', 'va_c', 'va_s'))
    reg('train_casco', trc); reg('train_sin', trs); reg('val_casco', vac); reg('val_sin', vas)
    G = g['GRUP']
    hw = g['AGG'].get('hardware', 'CPU')            # 10_agregar_verificador.py exige el mismo en las 4 semillas
    hw = 'CPU' if hw == 'CPU' else f'GPU {hw}'

    cab_sin, cab_con, cab_alto = reg('cab_sin', g['cab_sin']), reg('cab_con', g['cab_con']), reg('cab_alto', g['cab_alto'])
    dcs, dca = g['d_con_sin'], g['d_con_alto']
    reg('dif_con_sin', dcs); reg('dif_con_alto', dca)
    cls = g['cls']

    def fila_cls(metodo):
        return (media(cls(metodo, lambda m: m['exactitud'])), media(cls(metodo, lambda m: m['macro_F1'])),
                media(cls(metodo, lambda m: m['por_clase']['sin_casco']['P'])),
                media(cls(metodo, lambda m: m['por_clase']['sin_casco']['R'])),
                media(cls(metodo, lambda m: m['por_clase']['casco']['R'])))

    F = {m: reg(f'tabla5/{m}', fila_cls(m)) for m, _ in g['METODOS']}
    # clase mayoritaria del ENTRENAMIENTO = «casco» (3 : 1) = no descartar nada = el detector solo.
    # Su exactitud es n_casco / n en cada conjunto (no m['exactitud_mayoritaria'], que es la clase más frecuente
    # de cada conjunto y en la prueba de SH17 es «sin casco»).
    siempre_casco = lambda m: m['por_clase']['casco']['n'] / m['n']
    may_exac = reg('mayoritaria_exactitud', media(cls('verificador', siempre_casco)))
    may_exac_val = reg('mayoritaria_exactitud_val', media(cls('verificador', siempre_casco, val=True)))
    ver_exac_val = reg('verificador_exactitud_val', media(cls('verificador', lambda m: m['exactitud'], val=True)))
    may_f1 = reg('mayoritaria_macroF1', media(cls('verificador', g['macro_may'])))
    n_c = media(cls('verificador', lambda m: m['por_clase']['casco']['n']))
    n_s = media(cls('verificador', lambda m: m['por_clase']['sin_casco']['n']))
    reg('cand_casco', n_c); reg('cand_sin', n_s)
    v_f1, cl_f1, al_f1 = F['verificador'][1], F['HOG + reg. logística (clásica)'][1], F['subir τ (alto)'][1]

    # ── 2.6 Método ───────────────────────────────────────────────────────────────────────────────
    metodo = [
        (f'En la demostración del sistema, el detector tomaba por casco algunas cabezas descubiertas (calvas, con '
         f'gorra o con sombrero), sobre todo en primer plano. El corpus no permite medir este error, porque no anota la '
         f'cabeza descubierta. Además, PPE Combined Model es una unión de subconjuntos de una sola tarea, y el '
         f'{n1(g["pct_parcial"])}{NB}% de las imágenes de prueba tiene anotada solo una de las dos clases '
         f'(sección 4). Para corregirlo sin reentrenar el detector, y por tanto sin alterar los resultados de las '
         f'secciones 3.1 a 3.6, se añadió una segunda etapa. Cada caja de casco con confianza de al menos 0,05 se '
         f'recorta como un cuadrado de 1,6 veces su lado mayor, se lleva a 128{NB}×{NB}128 píxeles. Un clasificador '
         f'YOLO26n-cls preentrenado en ImageNet decide entonces entre «casco» y «sin casco», y la caja se descarta si la '
         f'probabilidad de «sin casco» es al menos θ. Se entrenó un verificador por cada semilla del detector, con '
         f'la misma semilla (hasta 30 épocas, {hw}, Ultralytics 8.4.226).'),
        (f'Los recortes de entrenamiento se obtuvieron con las predicciones del detector de cada semilla. En el '
         f'corpus solo se tomaron como «casco» los candidatos con IoU de al menos 0,5 con un casco anotado, porque un '
         f'candidato sin pareja puede ser un casco que no se anotó. Los ejemplos «sin casco» proceden de SH17 [12], '
         f'que anota cabezas y cascos en todas sus fotos. Allí, un candidato con IoU de al menos 0,3 con un casco es '
         f'«casco», y uno cuyo centro cae dentro de una cabeza sin casco es «sin casco». Se añadieron además los '
         f'cascos anotados y la mitad superior de las cabezas descubiertas anotadas. SH17 se partió por grupos con el mismo '
         f'criterio que el corpus ({ent(G["imagenes"])} fotos en {ent(G["grupos"])} grupos). La prueba son los '
         f'grupos contenidos por completo en su validación oficial ({ent(G["por_split"]["test"])} fotos), que '
         f'ningún modelo vio. El resto se repartió por grupos entre entrenamiento y validación, y los grupos de más de '
         f'{G["tam_max_val"]} fotos (uno de ellos encadenado, de {ent(max(G["grupos_grandes_a_train"]))}) se asignaron a '
         f'entrenamiento. En entrenamiento se limitó la proporción a tres recortes de casco por cada uno sin casco '
         f'({ent(trc)} y {ent(trs)} de media por semilla). La validación conserva la proporción natural '
         f'({ent(vac)} y {ent(vas)}, {n1(vac / vas)}{NB}:{NB}1).'),
        (f'El umbral θ se eligió en validación, sobre los candidatos con confianza de al menos τ, con un coste '
         f'fijado antes de ver resultados: el menor θ que descarta como mucho el 1{NB}% de los cascos reales (θ medio de '
         f'{n3(th)}). El error más grave es aceptar una cabeza descubierta, porque da una falsa impresión de '
         f'cumplimiento. Pero descartar un casco real genera una falsa alarma de incumplimiento, y un sistema que '
         f'alarma sin motivo termina ignorándose. Por eso se acota la pérdida de cascos y, dentro de ese límite, se '
         f'descarta el máximo de cabezas. El '
         f'verificador se compara con tres líneas base: la clase mayoritaria del entrenamiento («casco»), es decir, no '
         f'descartar nada, que es lo que hace el detector solo; subir τ del casco hasta perder en validación los mismos cascos (τ medio de '
         f'{n3(ta)}); y una técnica clásica, HOG con regresión logística sobre los mismos recortes y con el mismo '
         f'coste. En la prueba de SH17 se mide la clasificación de los candidatos (exactitud, macro-F1, precisión y '
         f'exhaustividad por clase) y la proporción de cabezas descubiertas que contienen el centro de un casco '
         f'predicho con τ, por tamaño de la cabeza. El coste se mide en el corpus. Este último se calcula con las mismas '
         f'predicciones de la sección 3: sin verificador se reproducen exactamente los TP, FP y FN, el conteo y el AP '
         f'por tamaño publicados. Los intervalos de SH17 remuestrean sus grupos (bootstrap, 1{NB}000 réplicas, '
         f'mismos índices para todas las semillas).'),
    ]

    # ── Tabla 5: clasificación de candidatos (prueba SH17) ───────────────────────────────────────
    cab5 = ['Regla de descarte', 'Exactitud', 'Macro-F1', 'Precisión sin casco', 'Exhaust. sin casco', 'Exhaust. casco']
    filas5 = [['Clase mayoritaria: siempre «casco» (detector solo)', n3(may_exac), n3(may_f1), 'n. a.', n3(0.0), n3(1.0)]]
    for m, nombre in g['METODOS']:
        filas5.append([nombre] + [n3(x) for x in F[m]])
    mejor_f1 = max(range(len(filas5)), key=lambda i: float(filas5[i][2].replace(',', '.')))
    tabla5 = (cab5, filas5, [2475, 1250, 1250, 1400, 1400, 1300], {(mejor_f1, 2)})
    tabla5_leyenda = (f'Clasificación de los candidatos «casco» del detector en la prueba de SH17 '
                      f'({ent(G["por_split"]["test"])} fotos de grupos no vistos), con τ: media de cuatro semillas '
                      f'(de media, {ent(n_c)} cascos reales y {ent(n_s)} cabezas sin casco por semilla). Las tres '
                      f'reglas de descarte usan un umbral elegido en validación con el mismo coste (perder como mucho '
                      f'el 1{NB}% de los cascos). En negrita, el mejor macro-F1. n. a.: no aplica, porque esa regla nunca predice '
                      f'«sin casco».')

    import numpy as _np
    Msum = _np.sum(cls('verificador', lambda m: m['matriz']), 0).tolist()      # filas real, columnas predicho
    reg('matriz_sh17_suma', Msum)
    resultados = []
    comp = 'superior' if v_f1 > max(cl_f1, al_f1) else 'no superior'
    resultados.append(
        f'Entre los candidatos de la prueba de SH17 predominan las cabezas descubiertas, de modo que decir siempre '
        f'«casco», la clase mayoritaria del entrenamiento y lo que hace el detector solo, acierta solo en el '
        f'{pct(may_exac)} de los candidatos, con un macro-F1 de {n3(may_f1)}, porque no reconoce ninguna cabeza '
        f'descubierta (Tabla 5). El verificador obtuvo un macro-F1 de {n3(v_f1)}, {comp} al de la técnica clásica '
        f'({n3(cl_f1)}) y al de subir τ ({n3(al_f1)}): descartó el {pct(F["verificador"][3])} de las cabezas sin '
        f'casco y conservó el {pct(F["verificador"][4])} de los cascos, frente al '
        f'{pct(F["HOG + reg. logística (clásica)"][3])} y el {pct(F["subir τ (alto)"][3])} de cabezas descartadas '
        f'por las otras dos reglas. Sumando las cuatro semillas, la matriz de confusión del verificador fue: de '
        f'{ent(Msum[0][0] + Msum[0][1])} candidatos que eran cascos, conservó {ent(Msum[0][0])} y descartó '
        f'{ent(Msum[0][1])}. De {ent(Msum[1][0] + Msum[1][1])} cabezas sin casco, descartó {ent(Msum[1][1])} y '
        f'aceptó {ent(Msum[1][0])} como casco.')

    # ── Tabla 6: efecto sobre la detección ───────────────────────────────────────────────────────
    def tasa(nombre, tam, c):
        return media(g['e2'](nombre, tam, c))

    CAB, EXH = g['CAB'], g['EXH']
    filas6 = []
    for etiqueta, tam in (('todas', 'todas'), ('alto ≥ 96 px', '>=96'), ('alto de 32 a 96 px', '32-96'), ('alto < 32 px', '<32')):
        v = [tasa(CAB, tam, c) for c in ('sin', 'con', 'alto')]
        reg(f'tabla6/cabezas/{tam}', v)
        filas6.append([f'SH17 · cabezas descubiertas tomadas por casco, {etiqueta} (%)'] + [n1(100 * x) for x in v])
    v = [tasa(EXH, 'todas', c) for c in ('sin', 'con', 'alto')]
    reg('tabla6/exh_sh17', v)
    filas6.append(['SH17 · exhaustividad del casco'] + [n3(x) for x in v])
    for etiqueta, clave in (('Corpus · precisión del casco', 'P casco'), ('Corpus · exhaustividad del casco', 'R casco'),
                            ('Corpus · F2 del casco', 'F2 casco'), ('Corpus · MAE del conteo de cascos', 'MAE conteo casco'),
                            ('Corpus · exhaustividad del chaleco (control)', 'R chaleco (control)')):
        v = [media(g['e1'](clave, c)) for c in ('sin', 'con', 'alto')]
        reg(f'tabla6/{clave}', v)
        filas6.append([etiqueta] + [n3(x) for x in v])
    ap = [media(g['AGG']['E1/AP/casco/all']['AP50-95'][c]) for c in ('sin', 'con')]
    reg('tabla6/AP50-95 casco', ap)
    filas6.append(['Corpus · AP50-95 del casco'] + [n3(x) for x in ap] + ['n. a.'])
    tabla6 = (['Métrica (con τ)', 'Sin verificador', 'Con verificador', 'Subir τ'], filas6, [4575, 1500, 1500, 1500], set())
    tabla6_leyenda = (f'Efecto de la segunda etapa sobre la detección: prueba de SH17 ({ent(g["n_cab"])} cabezas '
                      f'descubiertas y {ent(g["n_casco_e2"])} cascos anotados) y prueba por grupos del corpus '
                      f'({ent(g["N_E1"])} imágenes). Media de cuatro semillas. Una cabeza se cuenta como tomada por '
                      f'casco si contiene el centro de un casco predicho; el alto se mide con la imagen llevada a 640 '
                      f'píxeles. El AP no se calcula con el umbral alto (n. a.) porque recorta la curva.')

    sig = excluye_cero(dcs)
    resultados.append(
        f'En la prueba de SH17, el detector solo tomó por casco el {pct(cab_sin)} de las cabezas descubiertas. Con '
        f'el verificador, la proporción fue del {pct(cab_con)} (diferencia de {pp(dcs["dif_media"])} puntos; IC 95{NB}% '
        f'{ic_pp(dcs["ic95"])}){"" if sig else ", una diferencia que no se distingue del azar del muestreo"}. Subir '
        f'τ al mismo coste las dejó en el {pct(cab_alto)} (diferencia del verificador frente a esa regla: '
        f'{pp(dca["dif_media"])} puntos; IC 95{NB}% {ic_pp(dca["ic95"])}). En las cabezas de al menos 96 píxeles de '
        f'alto, las de primer plano en las que se observó el fallo, la proporción pasó del '
        f'{pct(tasa(CAB, ">=96", "sin"))} al {pct(tasa(CAB, ">=96", "con"))}, y en las menores de 32 píxeles, del '
        f'{pct(tasa(CAB, "<32", "sin"))} al {pct(tasa(CAB, "<32", "con"))} (Tabla 6).')

    tp_d = g['tp_sin'] - g['tp_con']
    fp_d = g['fp_sin'] - g['fp_con']
    reg('corpus_tp_perdidos', tp_d); reg('corpus_fp_quitados', fp_d)
    resultados.append(
        f'En la prueba por grupos del corpus, donde casi todas las cajas de casco son cascos reales, el verificador '
        f'descartó de media {ent(tp_d)} de {ent(g["tp_sin"])} cascos bien detectados y {ent(fp_d)} de '
        f'{ent(g["fp_sin"])} falsos positivos: la exhaustividad del casco pasó de {n3(g["r_sin"])} a {n3(g["r_con"])}, '
        f'el F2 de {n3(g["f2_sin"])} a {n3(g["f2_con"])}, el AP50-95 de {n3(g["ap_sin"])} a {n3(g["ap_con"])} y el '
        f'error absoluto medio del conteo de {n3(g["mae_sin"])} a {n3(g["mae_con"])} cascos por imagen. El chaleco '
        f'no pasa por el verificador y su exhaustividad no cambia ({n3(g["rch_sin"])}). En las '
        f'{ent(g["N_COMPLETA"])} imágenes de prueba con las dos clases anotadas, la precisión del casco pasó de '
        f'{n3(g["pc_sin"])} a {n3(g["pc_con"])}. La Figura 4 muestra el compromiso entre cascos y cabezas '
        f'descartados en validación para las tres reglas, y la Figura 5, los peores casos del verificador.')

    fig4_leyenda = ('Compromiso en validación entre cascos reales descartados y cabezas sin casco descartadas, para '
                    'el verificador (variando θ), subir τ del detector y HOG con regresión logística. Una línea por '
                    'semilla; el punto marca el θ elegido con el coste fijado (línea discontinua, 1 %).')
    th42 = reg('theta_s42', g['U']['42']['theta'])
    fig5_leyenda = (f'Peores casos del verificador en la prueba de SH17 (semilla 42, θ{NB}={NB}{n3(th42)}). (a) '
                    f'Cascos reales con la probabilidad de «sin casco» (p) más alta, descartados. (b) Cabezas '
                    f'anotadas como descubiertas con la p más baja, aceptadas como casco. Bajo cada recorte, p y la '
                    f'confianza del detector. Varias cabezas de (b) llevan un casco que SH17 no anotó (ruido de '
                    f'anotación, ver Limitaciones).')

    # ── 2.7 / 3.8 Conjunto de desafío (16_evaluar_externo.py → 10_agregar_verificador.py) ─────────
    AGG = g['AGG']
    C = AGG['E3_conjunto']
    VH = C['verificacion_humana']
    nf = reg('e3_fotos', AGG['E3_fotos'])
    esc_ = C['fotos_por_escenario']
    caj = C['cajas']
    reg('e3_conjunto', C)
    assert C['descartadas'] == 1, C['descartadas']                       # el texto dice «una foto»
    total_vh = VH['cajas_revisadas'] + VH['faltaban']
    acuerdo = reg('e3_acuerdo_humano', VH['cajas_bien'] / total_vh)
    assert abs(acuerdo - VH['acuerdo']) < 1e-3 and VH['borrar'] == 0 and VH['mover'] == 0, VH
    corregidas = reg('e3_fraccion_corregida', (C['borradas'] + C['cambiadas']) / C['propuestas'])
    cerca = C['umbral_cerca']

    def e3(nombre, sub, c):
        return media(AGG[f'E3/{nombre}/{sub}'][c])

    def e3n(nombre, sub):
        return AGG[f'E3/{nombre}/{sub}']['n']

    def e3d(nombre, sub, par):
        return AGG[f'E3/{nombre}/{sub}/{par}']

    CABE, CASD, CHAD, FSC = ('cabezas tomadas por casco', 'cascos detectados', 'chalecos detectados',
                             'fotos sin chaleco con chaleco predicho')
    e3_sin, e3_con, e3_alto = (reg(f'e3_cab_{c}', e3(CABE, 'todas', c)) for c in ('sin', 'con', 'alto'))
    e3_dcs = reg('e3_dif_con_sin', e3d(CABE, 'todas', 'con-sin'))
    e3_dca = reg('e3_dif_con_alto', e3d(CABE, 'todas', 'con-alto'))
    e3_exh = [reg(f'e3_cascos_{c}', e3(CASD, 'todas', c)) for c in ('sin', 'con', 'alto')]
    e3_dexh = reg('e3_dif_cascos', e3d(CASD, 'todas', 'con-sin'))
    e3_ch = [e3(CHAD, 'todas', c) for c in ('sin', 'con', 'alto')]
    assert max(e3_ch) - min(e3_ch) < 1e-12, e3_ch                     # el chaleco no pasa por el verificador
    reg('e3_chalecos', e3_ch[0])
    e3_fa = [e3(FSC, 'todas', c) for c in ('sin', 'con', 'alto')]
    assert max(e3_fa) - min(e3_fa) < 1e-12, e3_fa
    reg('e3_falsa_alarma_chaleco', e3_fa[0])
    assert esc_['calvo'] + esc_['cabello'] + esc_['gorra'] + esc_['sombrero'] + esc_['casco'] == nf

    metodo_e3 = [
        (f'Para medir el error en los escenarios donde se observó, se reunió un conjunto de desafío propio de '
         f'{ent(nf)} fotografías de Wikimedia Commons, todas con licencia Creative Commons o de dominio público. Las '
         f'fotos se eligieron a mano por escenario: {esc_["calvo"]} con la cabeza calva, {esc_["cabello"]} con '
         f'cabello, {esc_["gorra"]} con gorra, {esc_["sombrero"]} con sombrero y {esc_["casco"]} con casco. En '
         f'{C["fotos_con_chaleco"]} de ellas aparece además un chaleco. Se anotaron tres clases: casco, chaleco y '
         f'cabeza descubierta ({ent(caj["casco"])}, {ent(caj["chaleco"])} y {ent(caj["cabeza_descubierta"])} cajas). '
         f'Un casco de ciclista o de moto, una capucha o un gorro cuentan como cabeza descubierta, porque no son un '
         f'casco de obra. Una foto se considera de primer plano si su cabeza más alta ocupa al menos el '
         f'{round(100 * cerca)}{NB}% del alto de la imagen ({C["fotos_por_encuadre"]["cerca"]} fotos), y lejana en '
         f'caso contrario ({C["fotos_por_encuadre"]["lejos"]}).'),
        (f'Las cajas iniciales se propusieron de forma automática, con el detector de la semilla 42 y un detector de '
         f'personas preentrenado en COCO. Después se revisaron foto por foto con asistencia de IA, mediante un modelo '
         f'de visión distinto del detector y del verificador y con reglas de anotación escritas de antemano. De '
         f'{ent(C["propuestas"])} cajas propuestas se borraron {ent(C["borradas"])}, se corrigieron '
         f'{ent(C["cambiadas"])} y se añadieron {ent(C["anadidas"])}, y se descartó una foto que era una pintura. '
         f'Para comprobar esa revisión, antes de aplicarla se eligió al azar una muestra de {VH["fotos"]} fotos, que '
         f'un miembro del equipo revisó a mano. No hubo que borrar ni mover ninguna de sus {VH["cajas_revisadas"]} '
         f'cajas y faltaba una, que se añadió: un acuerdo de {VH["cajas_bien"]} sobre {total_vh} cajas '
         f'({pct(acuerdo)}).'),
        (f'El conjunto no se usó para entrenar ni para elegir umbrales. Se evalúan los cuatro verificadores ya '
         f'entrenados, cada uno con su θ y con el τ de su detector. Para descartar copias, todas las fotos se '
         f'compararon con las del corpus mediante md5 y dHash. El control marcó {AGG["E3_fuga_marcas_revisadas"]} '
         f'fotos con un dHash a 8 bits o menos de alguna imagen del corpus, y la inspección visual confirmó que '
         f'ninguna era una copia. Se mide la proporción de cabezas descubiertas tomadas por casco, con la misma regla '
         f'que en SH17, la proporción de cascos y chalecos detectados (IoU de al menos 0,5) y la de fotos sin chaleco '
         f'en las que se predijo alguno. Los intervalos remuestrean fotos (bootstrap, 1{NB}000 réplicas, mismos '
         f'índices para todas las semillas).'),
    ]

    NOMBRE_ESC = {'calvo': 'la cabeza calva', 'cabello': 'cabello', 'gorra': 'gorra', 'sombrero': 'sombrero'}
    ART_ESC = {'calvo': 'la cabeza calva', 'cabello': 'el cabello', 'gorra': 'la gorra', 'sombrero': 'el sombrero'}
    orden = sorted(NOMBRE_ESC, key=lambda e: -e3(CABE, e, 'sin'))
    todos_bajan = all(excluye_cero(e3d(CABE, e, 'con-sin')) and e3d(CABE, e, 'con-sin')['dif_media'] < 0
                      for e in NOMBRE_ESC)
    peor = max(NOMBRE_ESC, key=lambda e: e3(CABE, e, 'con'))
    for e in NOMBRE_ESC:
        reg(f'e3_cab/{e}', [e3(CABE, e, c) for c in ('sin', 'con', 'alto')])
    lista = ', '.join(f'del {pct(e3(CABE, e, "sin"))} con {NOMBRE_ESC[e]}' for e in orden[:-1])
    lista += f' y del {pct(e3(CABE, orden[-1], "sin"))} con {NOMBRE_ESC[orden[-1]]}'
    resultados_e3 = [
        (f'En el conjunto de desafío, el detector solo tomó por casco el {pct(e3_sin)} de las '
         f'{ent(e3n(CABE, "todas"))} cabezas descubiertas. Con el verificador, la proporción bajó al {pct(e3_con)} '
         f'(diferencia de {pp(e3_dcs["dif_media"])} puntos; IC 95{NB}% {ic_pp(e3_dcs["ic95"])}), mientras que subir τ '
         f'al mismo coste la dejó en el {pct(e3_alto)} (Tabla 7). Sin verificador, la proporción fue {lista}. '
         + ('El verificador la redujo en los cuatro escenarios, con intervalos que excluyen el cero, '
            if todos_bajan else 'El verificador no la redujo de forma clara en todos los escenarios, ')
         + f'y {ART_ESC[peor]} siguió siendo el '
           f'caso más difícil ({pct(e3(CABE, peor, "con"))}). En las fotos de primer plano la proporción pasó del '
           f'{pct(e3(CABE, "encuadre cerca", "sin"))} al {pct(e3(CABE, "encuadre cerca", "con"))}, y en las lejanas, '
           f'del {pct(e3(CABE, "encuadre lejos", "sin"))} al {pct(e3(CABE, "encuadre lejos", "con"))}.'),
        (f'El coste en cascos también apareció en este conjunto. De los {ent(e3n(CASD, "todas"))} cascos anotados, el '
         f'detector solo encontró el {pct(e3_exh[0])} y, con el verificador, el {pct(e3_exh[1])} (diferencia de '
         f'{pp(e3_dexh["dif_media"])} puntos; IC 95{NB}% {ic_pp(e3_dexh["ic95"])}). El chaleco no pasa por el '
         f'verificador, y se detectó el {pct(e3_ch[0])} de los {ent(e3n(CHAD, "todas"))} chalecos en las tres '
         f'condiciones. Sin embargo, en el {pct(e3_fa[0])} de las {ent(e3n(FSC, "todas"))} fotos sin chaleco se '
         f'predijo al menos uno, un error que esta segunda etapa no corrige.'),
    ]

    filas7 = []
    for etiqueta, sub in (('todas', 'todas'), ('cabeza calva', 'calvo'), ('con cabello', 'cabello'),
                          ('con gorra', 'gorra'), ('con sombrero', 'sombrero'), ('en fotos con casco', 'casco'),
                          ('primer plano', 'encuadre cerca'), ('fotos lejanas', 'encuadre lejos')):
        v = [e3(CABE, sub, c) for c in ('sin', 'con', 'alto')]
        reg(f'tabla7/cabezas/{sub}', v)
        filas7.append([f'Cabezas descubiertas tomadas por casco, {etiqueta}', ent(e3n(CABE, sub))]
                      + [n1(100 * x) for x in v])
    for etiqueta, nombre in (('Cascos detectados', CASD), ('Chalecos detectados', CHAD),
                             ('Fotos sin chaleco con chaleco predicho', FSC)):
        v = [e3(nombre, 'todas', c) for c in ('sin', 'con', 'alto')]
        reg(f'tabla7/{nombre}', v)
        filas7.append([etiqueta, ent(e3n(nombre, 'todas'))] + [n1(100 * x) for x in v])
    tabla7 = (['Métrica en el conjunto de desafío (%)', 'n', 'Sin verificador', 'Con verificador', 'Subir τ'],
              filas7, [4275, 800, 1333, 1333, 1334], set())
    tabla7_leyenda = (f'Conjunto de desafío ({ent(nf)} fotos de Wikimedia Commons que no se usaron para entrenar ni '
                      f'para elegir umbrales). Media de los cuatro verificadores, cada uno con su θ y con el τ de su '
                      f'detector. n: cabezas, cascos, chalecos o fotos evaluados. Primer plano: la cabeza más alta '
                      f'ocupa al menos el {round(100 * cerca)}{NB}% del alto de la foto. Un casco o un chaleco cuenta '
                      f'como detectado con IoU de al menos 0,5.')

    # ── Discusión ────────────────────────────────────────────────────────────────────────────────
    mejor_que_alto = excluye_cero(dca) and dca['dif_media'] < 0
    e3_mejor_que_alto = excluye_cero(e3_dca) and e3_dca['dif_media'] < 0
    d_exh = reg('dif_exh_sh17', g['e2d'](g['EXH'], 'todas', 'con-sin'))
    discusion = (
        f'El verificador ataca un error que las métricas del corpus no ven: una cabeza descubierta tomada por casco '
        f'da una falsa impresión de cumplimiento, y el corpus no anota esas cabezas. En SH17, una fuente que el detector '
        f'no vio, la segunda etapa redujo esas confusiones del {pct(cab_sin)} al {pct(cab_con)}, con un coste fijado '
        f'de antemano en validación y medido en el corpus (exhaustividad del casco de {n3(g["r_sin"])} a '
        f'{n3(g["r_con"])}). En el conjunto de desafío, formado con los escenarios en que se observó el fallo, '
        f'bajaron del {pct(e3_sin)} al {pct(e3_con)}. '
        + ('Que lo haga mejor que subir τ al mismo coste, en los dos conjuntos, indica que la confianza del detector '
           'no separa bien una cabeza de un casco: hace falta mirar el recorte. '
           if mejor_que_alto and e3_mejor_que_alto else
           'Frente a subir τ al mismo coste, la ventaja no se distingue del azar del muestreo, de modo que con estos '
           'datos no puede afirmarse que el recorte aporte más que un umbral más exigente. ')
        + f'En las dos fuentes externas el coste fue mayor que el fijado. La exhaustividad de los '
          f'{ent(g["n_casco_e2"])} cascos anotados de SH17 bajó de {n3(g["exh_sin"])} a {n3(g["exh_con"])} (diferencia '
          f'de {pp(d_exh["dif_media"])} puntos; IC 95{NB}% {ic_pp(d_exh["ic95"])}), y la de los '
          f'{ent(e3n(CASD, "todas"))} del conjunto de desafío, de {n3(e3_exh[0])} a {n3(e3_exh[1])}. Ocurre porque θ se '
          f'calibró con cascos que son casi todos del corpus. En una obra '
          f'concreta, θ debería fijarse con datos de esa obra. '
          f'La exactitud por sí sola engañaría: en validación, donde predominan los cascos, decir siempre «casco» ya '
          f'alcanza {n3(may_exac_val)} (el verificador, {n3(ver_exac_val)}) sin reconocer ninguna cabeza '
          f'descubierta, y en SH17 la misma regla cae a {n3(may_exac)}. Por eso se reportan el macro-F1 y la '
          f'exhaustividad de cada clase.')

    # ── Reemplazos en párrafos existentes ─────────────────────────────────────────────────────────
    # Las partes fijas que vienen de la v3 no pueden traer cifras nuevas: solo_v3() lo comprueba.
    def solo_v3(k, fijo):
        nuevas = set(g['cifras'](fijo)) - set(g['cifras'](g['texto'](g['ELS'][k])))
        assert not nuevas, (k, nuevas)
        return fijo

    resumen_viejo = g['texto'](g['ELS'][7])
    resumen_nuevo = solo_v3(7, (
        'El uso inadecuado de casco y chaleco de seguridad se asocia con lesiones graves en construcción, y su '
        'verificación manual es intermitente y costosa. Se evaluó YOLO26n, variante nano de YOLO26, para detectar '
        'ambos equipos en imágenes de obra. Una revisión sistemática en Scopus (158 registros, 75 estudios incluidos) '
        'situó el estudio en la literatura. Se unificaron 20 944 imágenes de tres datasets públicos en dos clases. La '
        'partición distribuida mezclaba copias aumentadas y escenas repetidas entre entrenamiento y prueba (82,8 % de '
        'las imágenes de prueba), y se construyó una partición por grupos sin esa fuga. Se comparó YOLO26n '
        'con YOLOv8n (línea base) y YOLO11n bajo el mismo protocolo, con cuatro semillas por modelo. En la prueba '
        '(3 142 imágenes), YOLO26n obtuvo un mAP50-95 de 0,505 ± 0,002, frente a 0,486 ± 0,001 de YOLOv8n '
        '(diferencia de 0,019; IC 95 % [0,014; 0,024]) y 0,493 ± 0,002 de YOLO11n, con 19 % menos parámetros que la '
        'línea base. La mejora se concentró en el chaleco.')) + (
        f' Un verificador de segunda etapa redujo las cabezas descubiertas tomadas por casco del {pct(cab_sin)} al '
        f'{pct(cab_con)} en SH17 y del {pct(e3_sin)} al {pct(e3_con)} en un conjunto de desafío propio.')
    palabras = len(resumen_nuevo.split())
    assert 150 <= palabras <= 200, palabras

    intro_viejo = '; y (iv) un protocolo reproducible con datasets públicos.'
    intro_nuevo = ('; (iv) un verificador de segunda etapa que reduce las cabezas descubiertas tomadas por casco sin '
                   'reentrenar el detector, evaluado en SH17 y en un conjunto de desafío propio; y (v) un protocolo '
                   'reproducible con datasets públicos.')

    lim_viejo = ('En cuanto a la validez externa, la prueba está dominada por una fuente (2 778 de 3 142 imágenes), las '
                 'tres fuentes tienen criterios de anotación heterogéneos, dos de ellas sin revisión por pares, el '
                 'redimensionamiento cuadrado deforma las imágenes con otras relaciones de aspecto, solo se evaluó la '
                 'escala nano y no se evaluó video ni generalización a una fuente no vista.')
    lim_nuevo = (
        solo_v3(63, 'En cuanto a la validez externa, la prueba está dominada por una fuente (2 778 de 3 142 imágenes) y '
                    'las tres fuentes tienen criterios de anotación heterogéneos, dos de ellas sin revisión por pares. ')
        + f'La mayor anota una sola clase por foto: el {n1(g["pct_parcial"])}{NB}% de las imágenes de prueba tiene '
          f'solo una clase anotada y apenas {ent(g["N_COMPLETA"])} tienen las dos. Por eso, un casco o un chaleco '
          f'presente pero no anotado cuenta como falso positivo, y la precisión está subestimada. '
        + solo_v3(63, 'Además, el redimensionamiento cuadrado deforma las imágenes con otras relaciones de aspecto, solo '
                      'se evaluó la escala nano y no se evaluó video. La generalización a fuentes no vistas solo se '
                      'midió con el verificador, ')
        + 'en SH17 y en el conjunto de desafío. '
        + f'Este último es pequeño ({ent(nf)} fotos), procede de Wikimedia Commons y no de obras concretas, y sus cajas '
          f'iniciales las propuso el propio detector. Eso pudo acercar la anotación a lo que el detector ya predice, '
          f'aunque se corrigió el {pct(corregidas)} de las cajas propuestas y la muestra revisada a mano coincidió en '
          f'el {pct(acuerdo)}. Un sesgo así subestimaría el beneficio del verificador, porque una cabeza que el '
          f'detector tomó por casco y quedó anotada como casco no contaría como error. También SH17 omite algunos '
          f'cascos en su anotación. La caja de la cabeza sí incluye el casco cuando está anotado (mediana del '
          f'{n1(100 * g["GEOM"]["fraccion_del_casco_dentro_de_su_cabeza"]["50"])}{NB}% del casco dentro de la cabeza), '
          f'pero un casco sin anotar convierte esa cabeza en «descubierta» (Figura 5). Eso añade ruido a los recortes '
          f'de entrenamiento y hace que la proporción de cabezas tomadas por casco medida en SH17 sea una cota '
          f'superior.')

    concl_viejo = 'Como trabajo futuro se propone'
    concl_nuevo = (f'Un verificador de segunda etapa, sin reentrenar el detector, redujo las cabezas descubiertas '
                   f'tomadas por casco del {pct(cab_sin)} al {pct(cab_con)} en SH17 y del {pct(e3_sin)} al '
                   f'{pct(e3_con)} en el conjunto de desafío. A cambio, la exhaustividad del casco en el corpus bajó de '
                   f'{n3(g["r_sin"])} a {n3(g["r_con"])}. Como trabajo futuro se propone')
    concl_viejo2 = 'e incorporar etiquetas de ausencia de EPP para auditar el cumplimiento.'
    concl_nuevo2 = 'e incorporar etiquetas de ausencia de EPP, con fotos de obras reales, para auditar el cumplimiento.'

    ia_viejo = g['texto'](g['ELS'][66])
    ia_nuevo = solo_v3(66, (
        'Durante la preparación de este trabajo, entre octubre y diciembre de 2026, el equipo utilizó el asistente '
        'Claude (Anthropic), en modo Cowork y mediante Claude Code. Lo empleó para ejecutar y documentar la revisión '
        'sistemática en Scopus, verificar los metadatos de las referencias y generar código para el experimento. '
        'También lo usó como apoyo en la auditoría de la partición, la construcción de la partición por grupos, el '
        'análisis de las cuatro semillas, el verificador de cabezas descubiertas y la revisión asistida de las cajas '
        'del conjunto de desafío, así como para ajustar el manuscrito a la plantilla del curso y revisar su redacción. '
        'Las referencias se gestionaron en Zotero y se verificaron contra Crossref. El equipo revisó y asume la '
        'responsabilidad de todo el contenido.'))

    reemplazos = {7: ([resumen_viejo], [resumen_nuevo]), 16: ([intro_viejo], [intro_nuevo]),
                  63: ([lim_viejo], [lim_nuevo]),
                  64: ([concl_viejo, concl_viejo2], [concl_nuevo, concl_nuevo2]), 66: ([ia_viejo], [ia_nuevo])}

    return {'metodo': metodo, 'resultados': resultados, 'tabla5': tabla5, 'tabla5_leyenda': tabla5_leyenda,
            'tabla6': tabla6, 'tabla6_leyenda': tabla6_leyenda, 'fig4_leyenda': fig4_leyenda,
            'fig5_leyenda': fig5_leyenda, 'discusion': discusion, 'reemplazos': reemplazos,
            'metodo_e3': metodo_e3, 'resultados_e3': resultados_e3, 'tabla7': tabla7,
            'tabla7_leyenda': tabla7_leyenda, 'cifras': cif, 'palabras_resumen': palabras}
