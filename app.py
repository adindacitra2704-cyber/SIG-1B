"""
Peta Interaktif Keadilan Spasial & Titik Kumpul Evakuasi Banjir DKI Jakarta
UAS Sistem Informasi Geografis - Soal No. 1
Tools: Streamlit + Folium

CATATAN PENTING UNTUK MAHASISWA:
Seluruh data di bawah ini (TKE_DATA, BLANK_SPOT_GEOJSON, ZONA_BANJIR_GEOJSON,
POPULASI_RENTAN_GEOJSON) adalah DATA CONTOH/DUMMY untuk area Jakarta Utara.
GANTI dengan hasil analisis QGIS asli milikmu (export ke GeoJSON lalu load
dengan geopandas/json, atau salin langsung strukturnya) sebelum dikumpulkan,
supaya laporan mencerminkan analisis spasial yang benar-benar kamu kerjakan.
"""

import json
import streamlit as st
import folium
from streamlit_folium import st_folium
import branca.colormap as cm

# =============================================================================
# 1. KONFIGURASI HALAMAN
# =============================================================================
st.set_page_config(page_title="Peta Evakuasi Banjir DKI Jakarta", layout="wide")

# =============================================================================
# 2. DATA CONTOH (GANTI DENGAN HASIL ANALISIS QGIS ASLI)
# =============================================================================

# --- Titik Kumpul Evakuasi (TKE) ---
TKE_DATA = [
    {"nama": "TKE SDN Kelapa Gading 01", "tipe": "Sekolah", "kapasitas": 500,
     "lat": -6.1450, "lon": 106.9120},
    {"nama": "TKE Masjid Al-Ikhlas Cilincing", "tipe": "Masjid", "kapasitas": 350,
     "lat": -6.1200, "lon": 106.9350},
    {"nama": "TKE GOR Koja", "tipe": "Fasilitas Umum", "kapasitas": 800,
     "lat": -6.1180, "lon": 106.8950},
    {"nama": "TKE SMPN 12 Tanjung Priok", "tipe": "Sekolah", "kapasitas": 450,
     "lat": -6.1050, "lon": 106.8800},
]

# --- Zona Rawan Banjir (poligon biru transparan) ---
ZONA_BANJIR_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature",
         "properties": {"nama_zona": "Zona Rawan Banjir - Cilincing"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.925, -6.115], [106.945, -6.115], [106.945, -6.128],
             [106.925, -6.128], [106.925, -6.115]]]}},
        {"type": "Feature",
         "properties": {"nama_zona": "Zona Rawan Banjir - Tanjung Priok"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.870, -6.098], [106.892, -6.098], [106.892, -6.112],
             [106.870, -6.112], [106.870, -6.098]]]}},
    ]
}

# --- Blank Spot Evakuasi: RW rawan banjir TANPA TKE (poligon merah) ---
BLANK_SPOT_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature",
         "properties": {"nama_rw": "RW 08 Cilincing", "jumlah_lansia": 210,
                        "jumlah_difabel": 45, "status": "Blank Spot"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.930, -6.118], [106.940, -6.118], [106.940, -6.124],
             [106.930, -6.124], [106.930, -6.118]]]}},
        {"type": "Feature",
         "properties": {"nama_rw": "RW 05 Tanjung Priok", "jumlah_lansia": 180,
                        "jumlah_difabel": 30, "status": "Blank Spot"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.874, -6.101], [106.884, -6.101], [106.884, -6.107],
             [106.874, -6.107], [106.874, -6.101]]]}},
    ]
}

# --- Populasi Rentan: seluruh RW terkait, untuk gradasi warna (kuning->merah) ---
POPULASI_RENTAN_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature",
         "properties": {"nama_rw": "RW 08 Cilincing", "jumlah_lansia": 210,
                        "jumlah_difabel": 45, "status": "Blank Spot"},
         "geometry": BLANK_SPOT_GEOJSON["features"][0]["geometry"]},
        {"type": "Feature",
         "properties": {"nama_rw": "RW 05 Tanjung Priok", "jumlah_lansia": 180,
                        "jumlah_difabel": 30, "status": "Blank Spot"},
         "geometry": BLANK_SPOT_GEOJSON["features"][1]["geometry"]},
        {"type": "Feature",
         "properties": {"nama_rw": "RW 03 Kelapa Gading", "jumlah_lansia": 95,
                        "jumlah_difabel": 12, "status": "Terlayani"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.906, -6.140], [106.918, -6.140], [106.918, -6.150],
             [106.906, -6.150], [106.906, -6.140]]]}},
        {"type": "Feature",
         "properties": {"nama_rw": "RW 02 Koja", "jumlah_lansia": 60,
                        "jumlah_difabel": 8, "status": "Terlayani"},
         "geometry": {"type": "Polygon", "coordinates": [[
             [106.888, -6.113], [106.900, -6.113], [106.900, -6.123],
             [106.888, -6.123], [106.888, -6.113]]]}},
    ]
}

# =============================================================================
# 3. LAYOUT: JUDUL + RINGKASAN EKSEKUTIF DI SAMPING PETA
# =============================================================================
st.title("🗺️ Peta Keadilan Evakuasi Banjir DKI Jakarta")

col_map, col_info = st.columns([3, 1])

with col_info:
    st.subheader("Ringkasan Eksekutif")
    st.write(
        "Ditemukan **2 RW** di Jakarta Utara (RW 08 Cilincing dan RW 05 "
        "Tanjung Priok) yang merupakan *blank spot* evakuasi banjir — "
        "berada dalam zona rawan banjir namun tidak memiliki Titik Kumpul "
        "Evakuasi (TKE) dalam radius 1 km. Total populasi rentan (lansia "
        "dan difabel) di kedua RW tersebut mencapai **465 jiwa**. "
        "Prioritas mitigasi disarankan pada dua RW ini."
    )
    st.caption(
        "⚠️ Data pada peta ini adalah data contoh untuk keperluan demo "
        "aplikasi. Ganti dengan hasil analisis blank spot dan populasi "
        "rentan dari QGIS-mu sendiri."
    )

# =============================================================================
# 4. MEMBUAT PETA FOLIUM
# =============================================================================
with col_map:
    m = folium.Map(location=[-6.12, 106.90], zoom_start=12,
                    tiles="CartoDB positron", control_scale=True)

    # --- Layer 1: Zona Rawan Banjir (biru transparan) ---
    fg_banjir = folium.FeatureGroup(name="Zona Rawan Banjir", show=True)
    folium.GeoJson(
        ZONA_BANJIR_GEOJSON,
        style_function=lambda x: {"fillColor": "#3186cc", "color": "#3186cc",
                                   "weight": 1, "fillOpacity": 0.35},
        tooltip=folium.GeoJsonTooltip(fields=["nama_zona"], aliases=["Zona:"]),
    ).add_to(fg_banjir)
    fg_banjir.add_to(m)

    # --- Layer 2: Blank Spot Evakuasi (merah, sangat penting) ---
    fg_blank = folium.FeatureGroup(name="Blank Spot Evakuasi", show=True)
    folium.GeoJson(
        BLANK_SPOT_GEOJSON,
        style_function=lambda x: {"fillColor": "#e31a1c", "color": "#e31a1c",
                                   "weight": 2, "fillOpacity": 0.55},
        popup=folium.GeoJsonPopup(
            fields=["nama_rw", "jumlah_lansia", "jumlah_difabel", "status"],
            aliases=["RW:", "Jumlah Lansia:", "Jumlah Difabel:", "Status:"],
        ),
    ).add_to(fg_blank)
    fg_blank.add_to(m)

    # --- Layer 3: Populasi Rentan (gradasi kuning -> merah) ---
    max_rentan = max(
        f["properties"]["jumlah_lansia"] + f["properties"]["jumlah_difabel"]
        for f in POPULASI_RENTAN_GEOJSON["features"]
    )
    colormap = cm.LinearColormap(
        colors=["#ffffb2", "#fd8d3c", "#e31a1c"],
        vmin=0, vmax=max_rentan, caption="Total Populasi Rentan (Lansia + Difabel)"
    )

    fg_rentan = folium.FeatureGroup(name="Populasi Rentan", show=False)
    for feat in POPULASI_RENTAN_GEOJSON["features"]:
        total = feat["properties"]["jumlah_lansia"] + feat["properties"]["jumlah_difabel"]
        folium.GeoJson(
            feat,
            style_function=lambda x, total=total: {
                "fillColor": colormap(total), "color": "#555555",
                "weight": 1, "fillOpacity": 0.7},
            popup=folium.GeoJsonPopup(
                fields=["nama_rw", "jumlah_lansia", "jumlah_difabel", "status"],
                aliases=["RW:", "Jumlah Lansia:", "Jumlah Difabel:", "Status:"],
            ),
        ).add_to(fg_rentan)
    fg_rentan.add_to(m)
    colormap.add_to(m)

    # --- Layer 4: Buffer 1 KM TKE (hijau transparan, zona aman jalan kaki) ---
    fg_buffer = folium.FeatureGroup(name="Buffer 1 KM TKE", show=True)
    for tke in TKE_DATA:
        folium.Circle(
            location=[tke["lat"], tke["lon"]],
            radius=1000,
            color="#2ca25f", weight=1,
            fill=True, fill_color="#2ca25f", fill_opacity=0.15,
        ).add_to(fg_buffer)
    fg_buffer.add_to(m)

    # --- Layer 5: Titik Kumpul Evakuasi (hijau, aman) ---
    fg_tke = folium.FeatureGroup(name="Titik Kumpul Evakuasi (TKE)", show=True)
    for tke in TKE_DATA:
        popup_html = (
            f"<b>{tke['nama']}</b><br>"
            f"Tipe: {tke['tipe']}<br>"
            f"Kapasitas Maksimum: {tke['kapasitas']} orang"
        )
        folium.CircleMarker(
            location=[tke["lat"], tke["lon"]],
            radius=8, color="#238b45", fill=True,
            fill_color="#41ab5d", fill_opacity=1,
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=tke["nama"],
        ).add_to(fg_tke)
    fg_tke.add_to(m)

    # --- Layer Control (checkbox on/off) ---
    folium.LayerControl(collapsed=False).add_to(m)

    # --- Legenda kustom (HTML) ---
    legend_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 9999;
                background-color: white; padding: 10px 14px; border: 2px solid #999;
                border-radius: 6px; font-size: 13px;">
        <b>Legenda</b><br>
        <span style="color:#238b45;">&#9679;</span> Titik Kumpul Evakuasi (TKE)<br>
        <span style="color:#2ca25f;">&#9632;</span> Buffer 1 KM TKE (Zona Aman)<br>
        <span style="color:#3186cc;">&#9632;</span> Zona Rawan Banjir<br>
        <span style="color:#e31a1c;">&#9632;</span> Blank Spot Evakuasi<br>
        <span style="background:linear-gradient(to right,#ffffb2,#e31a1c);
              display:inline-block; width:14px; height:10px;"></span> Populasi Rentan
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    st_folium(m, width=None, height=650)

st.caption(
    "Sumber data: analisis spasial QGIS (Zonal Statistics, Buffer, Intersect) "
    "— diolah dari data BPBD DKI Jakarta & BPS. Peta ini dipublikasikan "
    "sebagai WebGIS interaktif menggunakan Streamlit + Folium."
)
