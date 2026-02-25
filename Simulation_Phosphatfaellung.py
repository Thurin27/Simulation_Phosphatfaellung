import marimo

__generated_with = "0.19.11"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import math
    from collections import deque
    import altair as alt
    import pandas as pd

    return alt, deque, mo, np, pd


@app.cell
def _(mo):
    mo.md("""
    # Phosphatfällung mit Eisen(III)-chlorid – Einfluss der Totzeit

    In dieser Simulation wird die Dosierung von Eisen(III)-chlorid (FeCl₃) zur
    Phosphatfällung in einer Kläranlage simuliert. Ein PID-Regler steuert die
    Dosiermenge, um den Phosphat-Ablaufwert unter dem Grenzwert zu halten.

    **Das Problem:** Zwischen der Dosierstelle (Belebungsbecken) und der Messstelle
    (Ablauf Nachklärung) vergehen mehrere Stunden. Diese **Totzeit** macht die
    Regelung schwierig – der Regler sieht die Wirkung seiner Dosierung erst
    Stunden später.
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## Anlagen-Einstellungen
    """)
    return


@app.cell
def _(mo):
    sl_p_zu = mo.ui.slider(4.0, 12.0, 0.5, value=8.0, label="mg/L")
    sl_q = mo.ui.slider(100, 500, 25, value=250, label="m³/h")
    sl_p_ziel = mo.ui.slider(0.2, 1.5, 0.1, value=0.5, label="mg/L")
    sl_stoerung = mo.ui.slider(0.0, 4.0, 0.5, value=2.0, label="mg/L")
    return sl_p_ziel, sl_p_zu, sl_q, sl_stoerung


@app.cell
def _(mo, sl_p_ziel, sl_p_zu, sl_q, sl_stoerung):
    v_pzu = mo.vstack([
        mo.md("### Phosphat im Zulauf"),
        sl_p_zu, mo.md(f"**{sl_p_zu.value} mg/L**"),
    ])
    v_q = mo.vstack([
        mo.md("### Zulauf-Volumenstrom"),
        sl_q, mo.md(f"**{sl_q.value} m³/h**"),
    ])
    v_pziel = mo.vstack([
        mo.md("### Zielwert P im Ablauf"),
        sl_p_ziel, mo.md(f"**{sl_p_ziel.value} mg/L**"),
    ])
    v_stoer = mo.vstack([
        mo.md("### Zulauf-Schwankung (±)"),
        sl_stoerung, mo.md(f"**± {sl_stoerung.value} mg/L**"),
    ])
    return v_pziel, v_pzu, v_q, v_stoer


@app.cell
def _(mo, v_pziel, v_pzu, v_q, v_stoer):
    mo.hstack([v_pzu, v_q, v_pziel, v_stoer])
    return


@app.cell
def _(mo):
    mo.md("""
    ## Regler-Einstellungen
    """)
    return


@app.cell
def _(mo):
    preset_dropdown = mo.ui.dropdown(
        options={
            "Manuell (Slider verwenden)": "manual",
            "🟢 Vorsichtig (KP=1.0  KI=0.1  KD=0.05)": "gentle",
            "🟡 Ausgewogen (KP=2.0  KI=0.3  KD=0.1)": "balanced",
            "🔴 Aggressiv (KP=4.0  KI=0.8  KD=0.2)": "aggressive",
            "📏 Nur P-Regler (KP=2.0)": "p_only",
            "📏 Nur PI-Regler (KP=2.0  KI=0.3)": "pi_only",
        },
        value="Manuell (Slider verwenden)",
        label="Regler-Preset",
    )
    return (preset_dropdown,)


@app.cell
def _(mo, preset_dropdown):
    PRESETS = {
        "gentle": (1.0, 0.1, 0.05),
        "balanced": (2.0, 0.3, 0.1),
        "aggressive": (4.0, 0.8, 0.2),
        "p_only": (2.0, 0.0, 0.0),
        "pi_only": (2.0, 0.3, 0.0),
    }
    preset_info = ""
    if preset_dropdown.value in PRESETS:
        kp, ki, kd = PRESETS[preset_dropdown.value]
        preset_info = f"**Aktives Preset:** K_P = {kp}, K_I = {ki}, K_D = {kd}"
    else:
        preset_info = "**Manueller Modus** – verwenden Sie die Slider unten."
    mo.vstack([preset_dropdown, mo.md(preset_info)])
    return (PRESETS,)


@app.cell
def _(mo):
    slk_p = mo.ui.slider(0.0, 5.0, 0.1, value=2.0, label="K_P")
    slk_i = mo.ui.slider(0.0, 2.0, 0.05, value=0.3, label="K_I")
    slk_d = mo.ui.slider(0.0, 1.0, 0.05, value=0.1, label="K_D")
    return slk_d, slk_i, slk_p


@app.cell
def _(mo, preset_dropdown, slk_d, slk_i, slk_p):
    is_manual = preset_dropdown.value == "manual"
    opacity = "" if is_manual else " *(Preset aktiv – Slider inaktiv)*"
    v_kp = mo.vstack([
        mo.md(f"### $K_P$ (P-Anteil){opacity}"), slk_p, mo.md(f"**{slk_p.value}**"),
    ])
    v_ki = mo.vstack([
        mo.md(f"### $K_I$ (I-Anteil){opacity}"), slk_i, mo.md(f"**{slk_i.value}**"),
    ])
    v_kd = mo.vstack([
        mo.md(f"### $K_D$ (D-Anteil){opacity}"), slk_d, mo.md(f"**{slk_d.value}**"),
    ])
    return v_kd, v_ki, v_kp


@app.cell
def _(mo, v_kd, v_ki, v_kp):
    mo.hstack([v_kp, v_ki, v_kd])
    return


@app.cell
def _(mo):
    mo.md("""
    ## Totzeit-Einstellungen
    """)
    return


@app.cell
def _(mo):
    sl_tt_kurz = mo.ui.slider(0.5, 6.0, 0.5, value=1.0, label="h")
    sl_tt_lang = mo.ui.slider(2.0, 16.0, 0.5, value=8.0, label="h")
    return sl_tt_kurz, sl_tt_lang


@app.cell
def _(mo, sl_tt_kurz, sl_tt_lang):
    v_tt_kurz = mo.vstack([
        mo.md("### Totzeit: Messung am BB-Ablauf"),
        sl_tt_kurz, mo.md(f"**{sl_tt_kurz.value} h**"),
        mo.md("*(kurzer Weg: Dosierung → Ende Belebung)*"),
    ])
    v_tt_lang = mo.vstack([
        mo.md("### Totzeit: Messung im NK-Ablauf"),
        sl_tt_lang, mo.md(f"**{sl_tt_lang.value} h**"),
        mo.md("*(langer Weg: Dosierung → Ablauf Nachklärung)*"),
    ])
    return v_tt_kurz, v_tt_lang


@app.cell
def _(mo, v_tt_kurz, v_tt_lang):
    mo.hstack([v_tt_kurz, v_tt_lang])
    return


@app.cell
def _(mo):
    sl_tend = mo.ui.slider(12, 72, 6, value=48, label="h")
    return (sl_tend,)


@app.cell
def _(mo, sl_tend):
    mo.vstack([mo.md("### Simulationsdauer"), sl_tend, mo.md(f"**{sl_tend.value} h**")])
    return


@app.cell
def _(alt, deque, mo, np, pd):
    # ── Feste Modellparameter ──
    T_F = 0.5
    BETA_MAX = 5.0
    BETA_MIN = 0.0
    DY_MAX = 2.0
    TAU_FAELLUNG = 0.3
    GRENZWERT = 1.0

    def simulate(
        k_p, k_i, k_d,
        p_zu, q_zu, p_ziel,
        stoerung_amplitude,
        tt_kurz, tt_lang,
        t_end, dt=0.02,
    ):
        n_steps = int(t_end / dt)
        t_vals = np.arange(0, t_end, dt)

        p_zu_vals = []
        p_mess_kurz = []
        p_mess_lang = []
        beta_kurz_vals = []
        beta_lang_vals = []

        class PIDState:
            def __init__(self):
                self.integral = 0.0
                self.prev_error = 0.0
                self.prev_d = 0.0

            def compute(self, error, dt_step):
                P = k_p * error
                self.integral += error * dt_step
                I = k_i * self.integral
                if dt_step > 0:
                    raw_d = (error - self.prev_error) / dt_step
                    alpha = dt_step / (T_F + dt_step) if T_F > 0 else 1
                    d_f = self.prev_d + alpha * (raw_d - self.prev_d)
                    self.prev_d = d_f
                else:
                    d_f = 0
                D = k_d * d_f
                self.prev_error = error
                return P + I + D

            def anti_windup(self, was_clamped, error, dt_step):
                if was_clamped:
                    self.integral -= error * dt_step

        regler_kurz = PIDState()
        regler_lang = PIDState()

        buf_steps_kurz = max(1, int(tt_kurz / dt))
        buf_steps_lang = max(1, int(tt_lang / dt))
        p_buffer_kurz = deque([p_ziel] * (buf_steps_kurz + 1), maxlen=buf_steps_kurz + 1)
        p_buffer_lang = deque([p_ziel] * (buf_steps_lang + 1), maxlen=buf_steps_lang + 1)
        p_ab_kurz = p_ziel
        p_ab_lang = p_ziel
        beta_kurz = 1.5
        beta_lang = 1.5

        for i in range(n_steps):
            t = t_vals[i]
            stoerung = stoerung_amplitude * (
                0.7 * np.sin(2 * np.pi * t / 24)
                + 0.3 * np.sin(2 * np.pi * t / 6 + 1)
            )
            p_zu_aktuell = max(1.0, p_zu + stoerung)
            p_gemessen_kurz = p_buffer_kurz[0]
            p_gemessen_lang = p_buffer_lang[0]
            error_kurz = p_gemessen_kurz - p_ziel
            error_lang = p_gemessen_lang - p_ziel

            # Regler kurz
            y_kurz = regler_kurz.compute(error_kurz, dt)
            beta_raw_kurz = 1.5 + y_kurz
            db = beta_raw_kurz - beta_kurz
            max_db = DY_MAX * dt
            if abs(db) > max_db:
                beta_raw_kurz = beta_kurz + max_db * (1 if db > 0 else -1)
            beta_clamped_kurz = max(BETA_MIN, min(beta_raw_kurz, BETA_MAX))
            clamped = abs(beta_raw_kurz - beta_clamped_kurz) > 1e-9
            regler_kurz.anti_windup(clamped, error_kurz, dt)
            beta_kurz = beta_clamped_kurz

            # Regler lang
            y_lang = regler_lang.compute(error_lang, dt)
            beta_raw_lang = 1.5 + y_lang
            db = beta_raw_lang - beta_lang
            if abs(db) > max_db:
                beta_raw_lang = beta_lang + max_db * (1 if db > 0 else -1)
            beta_clamped_lang = max(BETA_MIN, min(beta_raw_lang, BETA_MAX))
            clamped = abs(beta_raw_lang - beta_clamped_lang) > 1e-9
            regler_lang.anti_windup(clamped, error_lang, dt)
            beta_lang = beta_clamped_lang

            # Fällungsmodell
            p_eq_kurz = p_zu_aktuell / (1 + 3 * beta_kurz**2)
            p_eq_lang = p_zu_aktuell / (1 + 3 * beta_lang**2)
            dp_kurz = (p_eq_kurz - p_ab_kurz) / TAU_FAELLUNG * dt
            dp_lang = (p_eq_lang - p_ab_lang) / TAU_FAELLUNG * dt
            p_ab_kurz = max(0, p_ab_kurz + dp_kurz)
            p_ab_lang = max(0, p_ab_lang + dp_lang)
            p_buffer_kurz.append(p_ab_kurz)
            p_buffer_lang.append(p_ab_lang)

            p_zu_vals.append(p_zu_aktuell)
            p_mess_kurz.append(p_gemessen_kurz)
            p_mess_lang.append(p_gemessen_lang)
            beta_kurz_vals.append(beta_kurz)
            beta_lang_vals.append(beta_lang)

        # ── Downsampling (500 Punkte reichen für flüssige Darstellung) ──
        step = max(1, n_steps // 500)
        idx = range(0, n_steps, step)

        data = pd.DataFrame({
            "Zeit (h)": [round(t_vals[i], 2) for i in idx],
            "P Zulauf": [round(p_zu_vals[i], 2) for i in idx],
            "P kurze Totzeit": [round(p_mess_kurz[i], 3) for i in idx],
            "P lange Totzeit": [round(p_mess_lang[i], 3) for i in idx],
            "β kurze Totzeit": [round(beta_kurz_vals[i], 3) for i in idx],
            "β lange Totzeit": [round(beta_lang_vals[i], 3) for i in idx],
        })

        # Extra columns for red exceedance area
        data["P_kurz_clip"] = data["P kurze Totzeit"].clip(lower=GRENZWERT)
        data["P_lang_clip"] = data["P lange Totzeit"].clip(lower=GRENZWERT)
        data["GW"] = GRENZWERT

        # ═══════════════════════════════════════════════════════
        # Farben
        # ═══════════════════════════════════════════════════════
        COL_KURZ = "#2ca02c"
        COL_LANG = "#d62728"
        COL_ZU = "#7f7f7f"
        COL_ZIEL = "#1f77b4"
        COL_GRENZ = "#ff7f0e"

        # ═══════════════════════════════════════════════════════
        # Shared crosshair selection
        # ═══════════════════════════════════════════════════════
        nearest = alt.selection_point(
            nearest=True,
            on="pointerover",
            fields=["Zeit (h)"],
            empty=False,
        )

        # Helper: invisible selector layer (captures hover on any chart)
        def make_selector(df):
            return (
                alt.Chart(df)
                .mark_point(opacity=0)
                .encode(x="Zeit (h):Q")
                .add_params(nearest)
            )

        # Helper: vertical cursor rule
        def make_vrule(df):
            return (
                alt.Chart(df)
                .mark_rule(color="#aaa", strokeWidth=1, strokeDash=[4, 3])
                .encode(x="Zeit (h):Q")
                .transform_filter(nearest)
            )

        # ═══════════════════════════════════════════════════════
        # Chart A: Zulauf-Phosphat
        # ═══════════════════════════════════════════════════════
        zulauf_line = (
            alt.Chart(data)
            .mark_line(strokeWidth=2, color=COL_ZU, strokeDash=[5, 3])
            .encode(
                x=alt.X("Zeit (h):Q", title=""),
                y=alt.Y("P Zulauf:Q", title="P Zulauf (mg/L)",
                         scale=alt.Scale(domain=[
                             max(0, p_zu - stoerung_amplitude - 1),
                             p_zu + stoerung_amplitude + 1])),
            )
        )

        zulauf_tooltip = (
            alt.Chart(data)
            .mark_circle(size=70, color=COL_ZU)
            .encode(
                x="Zeit (h):Q",
                y="P Zulauf:Q",
                tooltip=[
                    alt.Tooltip("Zeit (h):Q", title="Zeit", format=".1f"),
                    alt.Tooltip("P Zulauf:Q", title="P Zulauf (mg/L)", format=".1f"),
                ],
                opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
            )
        )

        chart_a = alt.layer(
            zulauf_line, make_selector(data), make_vrule(data), zulauf_tooltip
        ).properties(width=750, height=110, title="Phosphat im Zulauf (Störgröße)")

        # ═══════════════════════════════════════════════════════
        # Chart B: Ablauf-Phosphat mit roter Überschreitungsfläche
        # ═══════════════════════════════════════════════════════
        y_max_ablauf = max(
            data["P kurze Totzeit"].max(),
            data["P lange Totzeit"].max(),
            GRENZWERT + 0.3,
        ) * 1.15

        y_scale_ablauf = alt.Scale(domain=[0, y_max_ablauf])

        ablauf_lines = (
            alt.Chart(data)
            .transform_fold(
                ["P kurze Totzeit", "P lange Totzeit"],
                as_=["Messstelle", "P Ablauf (mg/L)"],
            )
            .mark_line(strokeWidth=2)
            .encode(
                x=alt.X("Zeit (h):Q", title=""),
                y=alt.Y("P Ablauf (mg/L):Q", title="P Ablauf (mg/L)",
                         scale=y_scale_ablauf),
                color=alt.Color("Messstelle:N",
                    scale=alt.Scale(
                        domain=["P kurze Totzeit", "P lange Totzeit"],
                        range=[COL_KURZ, COL_LANG]),
                    legend=alt.Legend(title=None, orient="top")),
            )
        )

        # Red exceedance areas via transform_filter + transform_calculate
        area_lang = (
            alt.Chart(data)
            .transform_filter(alt.datum["P lange Totzeit"] > GRENZWERT)
            .mark_area(opacity=0.18, color=COL_LANG, interpolate="monotone")
            .encode(
                x="Zeit (h):Q",
                y=alt.Y("P_lang_clip:Q", scale=y_scale_ablauf),
                y2="GW:Q",
            )
        )

        area_kurz = (
            alt.Chart(data)
            .transform_filter(alt.datum["P kurze Totzeit"] > GRENZWERT)
            .mark_area(opacity=0.12, color=COL_KURZ, interpolate="monotone")
            .encode(
                x="Zeit (h):Q",
                y=alt.Y("P_kurz_clip:Q", scale=y_scale_ablauf),
                y2="GW:Q",
            )
        )

        # Grenzwert-Linie
        rule_grenz = (
            alt.Chart(pd.DataFrame({"y": [GRENZWERT]}))
            .mark_rule(color=COL_GRENZ, strokeDash=[3, 3], strokeWidth=1.5)
            .encode(y="y:Q")
        )
        txt_grenz = (
            alt.Chart(pd.DataFrame({
                "x": [t_end * 0.02], "y": [GRENZWERT + y_max_ablauf * 0.04],
                "t": [f"Grenzwert {GRENZWERT} mg/L"]}))
            .mark_text(color=COL_GRENZ, fontSize=10, align="left")
            .encode(x="x:Q", y="y:Q", text="t:N")
        )

        # Zielwert-Linie
        rule_ziel = (
            alt.Chart(pd.DataFrame({"y": [p_ziel]}))
            .mark_rule(color=COL_ZIEL, strokeDash=[6, 4], strokeWidth=2)
            .encode(y="y:Q")
        )
        txt_ziel = (
            alt.Chart(pd.DataFrame({
                "x": [t_end * 0.02], "y": [p_ziel + y_max_ablauf * 0.04],
                "t": [f"Zielwert {p_ziel} mg/L"]}))
            .mark_text(color=COL_ZIEL, fontSize=11, fontWeight="bold", align="left")
            .encode(x="x:Q", y="y:Q", text="t:N")
        )

        # Tooltip points for ablauf
        ablauf_tooltips = (
            alt.Chart(data)
            .transform_fold(
                ["P kurze Totzeit", "P lange Totzeit"],
                as_=["Messstelle", "P Ablauf (mg/L)"],
            )
            .mark_circle(size=70)
            .encode(
                x="Zeit (h):Q",
                y="P Ablauf (mg/L):Q",
                color=alt.Color("Messstelle:N",
                    scale=alt.Scale(
                        domain=["P kurze Totzeit", "P lange Totzeit"],
                        range=[COL_KURZ, COL_LANG]),
                    legend=None),
                tooltip=[
                    alt.Tooltip("Zeit (h):Q", title="Zeit", format=".1f"),
                    alt.Tooltip("Messstelle:N", title="Messstelle"),
                    alt.Tooltip("P Ablauf (mg/L):Q", title="P (mg/L)", format=".3f"),
                ],
                opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
            )
        )

        chart_b = alt.layer(
            area_lang, area_kurz,
            ablauf_lines,
            rule_grenz, txt_grenz, rule_ziel, txt_ziel,
            make_selector(data), make_vrule(data),
            ablauf_tooltips,
        ).properties(width=750, height=260, title="Phosphat im Ablauf (Vergleich Messstellen)")

        # ═══════════════════════════════════════════════════════
        # Chart C: Dosierverhältnis β
        # ═══════════════════════════════════════════════════════
        beta_lines = (
            alt.Chart(data)
            .transform_fold(
                ["β kurze Totzeit", "β lange Totzeit"],
                as_=["Regelung", "β"],
            )
            .mark_line(strokeWidth=2)
            .encode(
                x=alt.X("Zeit (h):Q", title="Zeit (h)"),
                y=alt.Y("β:Q", title="Dosierverhältnis β (mol Fe / mol P)",
                         scale=alt.Scale(domain=[0, BETA_MAX + 0.5])),
                color=alt.Color("Regelung:N",
                    scale=alt.Scale(
                        domain=["β kurze Totzeit", "β lange Totzeit"],
                        range=[COL_KURZ, COL_LANG]),
                    legend=alt.Legend(title=None, orient="top")),
            )
        )

        beta_tooltips = (
            alt.Chart(data)
            .transform_fold(
                ["β kurze Totzeit", "β lange Totzeit"],
                as_=["Regelung", "β"],
            )
            .mark_circle(size=70)
            .encode(
                x="Zeit (h):Q",
                y="β:Q",
                color=alt.Color("Regelung:N",
                    scale=alt.Scale(
                        domain=["β kurze Totzeit", "β lange Totzeit"],
                        range=[COL_KURZ, COL_LANG]),
                    legend=None),
                tooltip=[
                    alt.Tooltip("Zeit (h):Q", title="Zeit", format=".1f"),
                    alt.Tooltip("Regelung:N", title="Regelung"),
                    alt.Tooltip("β:Q", title="β", format=".2f"),
                ],
                opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
            )
        )

        chart_c = alt.layer(
            beta_lines,
            make_selector(data), make_vrule(data),
            beta_tooltips,
        ).properties(width=750, height=200, title="FeCl₃-Dosierung (Stellgröße)")

        # ═══════════════════════════════════════════════════════
        # Combined chart
        # ═══════════════════════════════════════════════════════
        combined_chart = (
            alt.vconcat(chart_a, chart_b, chart_c)
            .resolve_scale(x="shared")
            .configure_title(fontSize=14, anchor="start")
        )

        # ═══════════════════════════════════════════════════════
        # Statistik + Ampel
        # ═══════════════════════════════════════════════════════
        start_idx = n_steps // 4
        vals_kurz = [p_mess_kurz[i] for i in range(start_idx, n_steps)]
        vals_lang = [p_mess_lang[i] for i in range(start_idx, n_steps)]
        beta_k = [beta_kurz_vals[i] for i in range(start_idx, n_steps)]
        beta_l = [beta_lang_vals[i] for i in range(start_idx, n_steps)]

        pct_kurz = 100 * sum(1 for v in vals_kurz if v > GRENZWERT) / len(vals_kurz)
        pct_lang = 100 * sum(1 for v in vals_lang if v > GRENZWERT) / len(vals_lang)

        def ampel(pct):
            if pct <= 0.1:
                return "🟢", "#d4edda", "#155724"
            elif pct <= 5.0:
                return "🟡", "#fff3cd", "#856404"
            else:
                return "🔴", "#f8d7da", "#721c24"

        amp_k, bg_k, fg_k = ampel(pct_kurz)
        amp_l, bg_l, fg_l = ampel(pct_lang)

        ampel_html = f"""
    <div style="display: flex; gap: 24px; margin: 12px 0;">
      <div style="flex:1; background:{bg_k}; border-radius:10px; padding:16px; text-align:center;">
    <div style="font-size:2.2em;">{amp_k}</div>
    <div style="font-weight:bold; color:{fg_k}; font-size:1.1em;">Kurze Totzeit ({tt_kurz} h)</div>
    <div style="color:{fg_k};">Überschreitungen: <strong>{pct_kurz:.1f} %</strong></div>
    <div style="color:{fg_k};">Ø P = {np.mean(vals_kurz):.2f} mg/L &nbsp;|&nbsp; Max = {np.max(vals_kurz):.2f} mg/L</div>
    <div style="color:{fg_k};">Ø β = {np.mean(beta_k):.2f}</div>
      </div>
      <div style="flex:1; background:{bg_l}; border-radius:10px; padding:16px; text-align:center;">
    <div style="font-size:2.2em;">{amp_l}</div>
    <div style="font-weight:bold; color:{fg_l}; font-size:1.1em;">Lange Totzeit ({tt_lang} h)</div>
    <div style="color:{fg_l};">Überschreitungen: <strong>{pct_lang:.1f} %</strong></div>
    <div style="color:{fg_l};">Ø P = {np.mean(vals_lang):.2f} mg/L &nbsp;|&nbsp; Max = {np.max(vals_lang):.2f} mg/L</div>
    <div style="color:{fg_l};">Ø β = {np.mean(beta_l):.2f}</div>
      </div>
    </div>
    """

        stats_md = mo.md(f"""
    ### Detaillierte Kennwerte

    | Kennwert | Messung am BB-Ablauf ({tt_kurz} h) | Messung im NK-Ablauf ({tt_lang} h) |
    |---|---|---|
    | Ø Ablauf-Phosphat | {np.mean(vals_kurz):.2f} mg/L | {np.mean(vals_lang):.2f} mg/L |
    | Max. Ablauf-Phosphat | {np.max(vals_kurz):.2f} mg/L | {np.max(vals_lang):.2f} mg/L |
    | Standardabweichung | {np.std(vals_kurz):.3f} mg/L | {np.std(vals_lang):.3f} mg/L |
    | Grenzwert-Überschreitungen | {pct_kurz:.1f} % | {pct_lang:.1f} % |
    | Ø Dosierung β | {np.mean(beta_k):.2f} | {np.mean(beta_l):.2f} |
    | Ø FeCl₃-Verbrauch | ≈ **{np.mean(beta_k) * p_zu * q_zu / 1000:.1f} kg Fe/h** | ≈ **{np.mean(beta_l) * p_zu * q_zu / 1000:.1f} kg Fe/h** |

    *Auswertung ab {t_end * 0.25:.0f} h (Einschwingphase ausgenommen)*
        """)

        return mo.vstack([
            combined_chart,
            mo.Html(ampel_html),
            stats_md,
        ])

    return (simulate,)


@app.cell
def _(
    PRESETS,
    preset_dropdown,
    simulate,
    sl_p_ziel,
    sl_p_zu,
    sl_q,
    sl_stoerung,
    sl_tend,
    sl_tt_kurz,
    sl_tt_lang,
    slk_d,
    slk_i,
    slk_p,
):
    # Resolve K_P, K_I, K_D: preset overrides sliders
    if preset_dropdown.value in PRESETS:
        _kp, _ki, _kd = PRESETS[preset_dropdown.value]
    else:
        _kp, _ki, _kd = slk_p.value, slk_i.value, slk_d.value

    result = simulate(
        k_p=_kp,
        k_i=_ki,
        k_d=_kd,
        p_zu=sl_p_zu.value,
        q_zu=sl_q.value,
        p_ziel=sl_p_ziel.value,
        stoerung_amplitude=sl_stoerung.value,
        tt_kurz=sl_tt_kurz.value,
        tt_lang=sl_tt_lang.value,
        t_end=sl_tend.value,
    )
    return (result,)


@app.cell
def _(mo):
    mo.md("""
    ## Ergebnisse der Simulation
    """)
    return


@app.cell
def _(result):
    result
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ### Hintergrund: Phosphatfällung mit FeCl₃

    **Reaktion:** Fe³⁺ + PO₄³⁻ → FePO₄↓ (Eisenphosphat, fällt als Schlamm aus)

    **Dosierverhältnis β:** Gibt an, wie viel Mol Eisen pro Mol Phosphor dosiert wird.
    In der Praxis liegt β typischerweise zwischen 1,5 und 2,5. Ein höheres β entfernt mehr
    Phosphat, verbraucht aber auch mehr Fällmittel und erzeugt mehr Schlamm.

    **Totzeit:** Die Zeit zwischen Dosierung und Messung der Wirkung. Je weiter die
    Messstelle von der Dosierstelle entfernt ist, desto größer die Totzeit:

    | Messstelle | Typische Totzeit |
    |---|---|
    | Ende Belebungsbecken | 1–6 h |
    | Ablauf Nachklärung | 6–16 h |

    **Warum ist Totzeit ein Problem?**
    Der Regler reagiert auf einen Messwert, der die Situation von *vor mehreren Stunden* zeigt.
    Inzwischen hat sich die Zulaufbelastung möglicherweise schon wieder geändert.
    Das führt zu Überdosierung und Unterdosierung im Wechsel (Schwingungen).
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### Hinweise zur Bedienung

    | Parameter | Wirkung |
    |---|---|
    | **$K_P$ erhöhen** | Stärkere Reaktion auf Abweichung, aber mehr Schwingneigung bei großer Totzeit |
    | **$K_I$ erhöhen** | Beseitigt bleibende Abweichung, bei großer Totzeit gefährlich (Aufschaukeln) |
    | **$K_D$ erhöhen** | Dämpft Schwingungen, bei Totzeit oft wenig wirksam |
    | **Totzeit erhöhen** | Regelung wird instabiler – gleiche Reglerparameter können bei kurzer Totzeit stabil und bei langer Totzeit instabil sein |
    | **Zulauf-Schwankung** | Simuliert den Tagesgang der Phosphatbelastung |

    **Tipp:** Starten Sie mit einem Preset, um die Grundlagen zu verstehen.
    Wechseln Sie dann auf „Manuell" und variieren Sie die Reglerparameter systematisch.
    """)
    return


if __name__ == "__main__":
    app.run()
