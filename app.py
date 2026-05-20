# ================================================================
# PROYECTO: ESP8266 + Cloud — UTN INSPT
# ARCHIVO: app.py
# ================================================================


from flask import Flask, jsonify, request, render_template
app = Flask(__name__)

# ================================================================
# ESTADO GLOBAL
# ================================================================

ultimo_valor_ldr = 0

UMBRAL    = 800     # por debajo → buzzer activo
DELAY_MS  = 1000    # ms entre ciclos en la ESP8266 (tempo)
FREQ_MIN  = 200     # Hz con LDR en 0
FREQ_MAX  = 2000    # Hz con LDR en 1023


def ldr_a_frecuencia(ldr):
    ldr = max(0, min(1023, ldr))
    return int(FREQ_MIN + (ldr / 1023) * (FREQ_MAX - FREQ_MIN))


# ================================================================
# POST /datos
# ================================================================
@app.route('/datos', methods=['POST'])
def recibir_datos():
    global ultimo_valor_ldr
    datos = request.get_json()
    if not datos or 'ldr' not in datos:
        return jsonify({"error": "falta campo ldr"}), 400
    ultimo_valor_ldr = datos['ldr']
    print(f"[SENSOR] LDR={ultimo_valor_ldr}")
    return jsonify({"status": "ok", "ldr": ultimo_valor_ldr}), 200


# ================================================================
# GET /instrucciones
# Devuelve buzzer, freq, y delay_ms.
# La placa usa delay_ms en el próximo ciclo → cambia el tempo.
# ================================================================
@app.route('/instrucciones', methods=['GET'])
def dar_instrucciones():
    if ultimo_valor_ldr < UMBRAL:
        freq = ldr_a_frecuencia(ultimo_valor_ldr)
        print(f"[CTRL] LDR={ultimo_valor_ldr} → ON @ {freq}Hz  delay={DELAY_MS}ms")
        return jsonify({"buzzer": "on", "freq": freq, "delay_ms": DELAY_MS}), 200
    else:
        print(f"[CTRL] LDR={ultimo_valor_ldr} → OFF  delay={DELAY_MS}ms")
        return jsonify({"buzzer": "off", "freq": 0, "delay_ms": DELAY_MS}), 200


# ================================================================
# GET /estado
# ================================================================
@app.route('/estado', methods=['GET'])
def ver_estado():
    freq = ldr_a_frecuencia(ultimo_valor_ldr) if ultimo_valor_ldr < UMBRAL else 0
    return jsonify({
        "ldr":      ultimo_valor_ldr,
        "umbral":   UMBRAL,
        "delay_ms": DELAY_MS,
        "buzzer":   "on" if ultimo_valor_ldr < UMBRAL else "off",
        "freq":     freq,
        "freq_min": FREQ_MIN,
        "freq_max": FREQ_MAX,
        "mensaje":  "oscuro" if ultimo_valor_ldr < UMBRAL else "hay luz"
    }), 200


# ================================================================
# POST /config
# Acepta cualquier combinación de: umbral, delay_ms, freq_min, freq_max
# ================================================================
@app.route('/config', methods=['POST'])
def configurar():
    global UMBRAL, DELAY_MS, FREQ_MIN, FREQ_MAX
    datos = request.get_json()
    if not datos:
        return jsonify({"error": "body JSON vacío"}), 400

    errores = []

    if 'umbral' in datos:
        try:
            v = int(datos['umbral'])
            if not (0 <= v <= 1023): errores.append("umbral fuera de rango (0-1023)")
            else: UMBRAL = v
        except: errores.append("umbral debe ser entero")

    if 'delay_ms' in datos:
        try:
            v = int(datos['delay_ms'])
            if not (100 <= v <= 10000): errores.append("delay_ms fuera de rango (100-10000)")
            else: DELAY_MS = v
        except: errores.append("delay_ms debe ser entero")

    if 'freq_min' in datos:
        try:
            v = int(datos['freq_min'])
            if not (50 <= v <= 5000): errores.append("freq_min fuera de rango (50-5000)")
            else: FREQ_MIN = v
        except: errores.append("freq_min debe ser entero")

    if 'freq_max' in datos:
        try:
            v = int(datos['freq_max'])
            if not (50 <= v <= 5000): errores.append("freq_max fuera de rango (50-5000)")
            else: FREQ_MAX = v
        except: errores.append("freq_max debe ser entero")

    if errores:
        return jsonify({"errores": errores}), 400

    print(f"[CONFIG] umbral={UMBRAL}  delay={DELAY_MS}ms  freq={FREQ_MIN}-{FREQ_MAX}Hz")
    return jsonify({
        "status": "ok",
        "umbral": UMBRAL, "delay_ms": DELAY_MS,
        "freq_min": FREQ_MIN, "freq_max": FREQ_MAX
    }), 200
# ================================================================
# GET /  — index browser
# ================================================================

@app.route('/')
def index():
    return render_template("index.html")

# ================================================================
# GET /luz  — panel de control en el browser
# ================================================================

@app.route('/luz')
def panel_luz():
    return render_template("luz.html")
# ================================================================
# tecnofeudalismo
# ================================================================
@app.route('/feudo')
def feudo():
    return render_template("feudo.html")
# ================================================================
# enfoque tecnico
# ================================================================
@app.route('/cloud')
def cloud():
    return render_template("cloud.html")
# ================================================================
# ARRANQUE
# ================================================================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
