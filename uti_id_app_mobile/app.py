
import streamlit as st
import pandas as pd
from pathlib import Path
from pathlib import Path
BASE_DIR = Path(__file__).parent

def asset(rel_path: str) -> str:
    # Devuelve la ruta absoluta correcta para cualquier archivo dentro del repo
    return str((BASE_DIR / rel_path).resolve())
st.set_page_config(page_title="Identificacion (TSI/SIM/CIT/FA/LIA/ORN) - Mobile", layout="centered")
st.title("🧫 Identificacion de Enterobacterales (version movil)")

def cycler(key, options):
    import os
    idx = st.session_state.get(key, 0)
    img_path, label = options[idx]
    if not Path(img_path).is_file():
        st.error(f"No encuentro la imagen: {img_path}")
        st.stop()
    st.image(img_path, use_column_width=True)
    if st.button("Cambiar", key=f"btn_{key}"):
        idx = (idx + 1) % len(options)
    st.session_state[key] = idx
    return idx, label

tsi_opts = [
    (asset("img_tsi/TSI_A-A.png"), "A/A"),
    (asset("img_tsi/TSI_K-A.png"), "K/A"),
    (asset("img_tsi/TSI_A-AplusH2S.png"), "A/A+H2S"),
    (asset("img_tsi/TSI_K-AplusH2S.png"), "K/A+H2S"),
    (asset("img_tsi/TSI_K-K.png"), "K/K")
]

sim_opts = [
    (asset("img_sim/SIM_NEG.png"), "-/-/-"),
    (asset("img_sim/SIM_IND+.png"), "-/+/ -"),      # (luego te muestro mini fix estético)
    (asset("img_sim/SIM_H2S+.png"), "+/-/-"),
    (asset("img_sim/SIM_IND+_H2S+.png"), "+/+/ -")
]

cit_opts = [(asset("img_cit/CIT_neg.png"),"-"), (asset("img_cit/CIT_pos.png"),"+")]
fa_opts  = [(asset("img_fa/FA_neg.png"),"-"),  (asset("img_fa/FA_pos.png"),"+")]

lia_opts = [
    (asset("img_lia/LIA_POS.png"),"V"),
    (asset("img_lia/LIA_NEG.png"),"-"),
    (asset("img_lia/LIA_H2S.png"),"N"),
    (asset("img_lia/LIA_D-.png"),"D-")
]

orn_opts = [(asset("img_orn/ORN_neg.png"),"-"), (asset("img_orn/ORN_pos.png"),"+")]

st.subheader("TSI")
_, tsi_label = cycler("TSI", tsi_opts)
if tsi_label == "K/K":
    st.error("TSI K/K: no fermentador → fuera de Enterobacterales. Si hay olor frutal y pigmento verde, considerar Pseudomonas aeruginosa.")
    st.stop()

st.subheader("SIM (H2S / Indol / Movilidad)")
_, sim_label = cycler("SIM", sim_opts)

st.subheader("Citrato (CIT)")
_, cit_label = cycler("CIT", cit_opts)

st.subheader("Fenilalanina (FA)")
_, fa_label = cycler("FA", fa_opts)

st.subheader("LIA (Lisina Iron Agar)")
_, lia_label = cycler("LIA", lia_opts)

st.subheader("Ornitina (ORN)")
_, orn_label = cycler("ORN", orn_opts)

st.divider()
st.subheader("Resultado seleccionado")
out_dict = {"TSI": tsi_label, "SIM": sim_label, "CIT": cit_label, "FA": fa_label, "LIA": lia_label, "ORN": orn_label}
st.write(out_dict)

st.divider()
st.subheader("Base de identificacion")
upl = st.file_uploader("Cargar CSV (Microorganismo, TSI, SIM, CIT, FA, LIA, ORN)", type=["csv"])
if upl:
    base = pd.read_csv(upl)
elif Path("base_identificacion.csv").exists():
    base = pd.read_csv("base_identificacion.csv")   # usa tu base incluida
else:
    base = pd.read_csv("base_identificacion_template.csv")

for c in base.columns:
    if base[c].dtype == object:
        base[c] = base[c].astype(str).str.strip()

def row_match(row, sel):
    score = 0; conflicts = 0
    for k in ["TSI","SIM","CIT","FA","LIA","ORN"]:
        rv = str(row[k]).strip()
        sv = str(sel[k]).strip()
        if rv in ("V","v","VAR","Variable"):
            score += 1
        elif rv == sv:
            score += 1
        else:
            conflicts += 1
    return score, conflicts

if "Microorganismo" in base.columns:
    rows = []
    for _, r in base.iterrows():
        s, c = row_match(r, out_dict)
        rows.append([r["Microorganismo"], s, c])
    res = pd.DataFrame(rows, columns=["Microorganismo","Coincidencias","Conflictos"]).sort_values(
        by=["Conflictos","Coincidencias"], ascending=[True, False]
    )
    st.write("Candidatos ordenados:")
    st.dataframe(res, hide_index=True, use_container_width=True)
    if not res.empty and res.iloc[0]["Conflictos"]==0:
        st.success(f"Sugerencia: {res.iloc[0]['Microorganismo']} (coincidencia exacta)")
    elif not res.empty:
        st.info(f"Mejor candidato: {res.iloc[0]['Microorganismo']} (por proximidad)")
else:
    st.warning("El CSV debe contener la columna 'Microorganismo'.")
