# Panduan Menjalankan & Publikasi

## 1. Ganti data dummy dengan data asli
Buka `app.py`, cari bagian **DATA CONTOH** (baris ~30 ke bawah) dan ganti
`TKE_DATA`, `ZONA_BANJIR_GEOJSON`, `BLANK_SPOT_GEOJSON`, dan
`POPULASI_RENTAN_GEOJSON` dengan hasil analisis QGIS-mu:
- Export layer QGIS ke GeoJSON (Klik kanan layer → Export → Save Features As → GeoJSON)
- Buka file GeoJSON di teks editor, salin isinya ke variabel yang sesuai,
  atau load dengan `geopandas.read_file("nama_file.geojson").__geo_interface__`

## 2. Jalankan lokal untuk uji coba
```bash
pip install -r requirements.txt
streamlit run app.py
```
Buka browser ke `http://localhost:8501`.

## 3. Publikasi gratis ke Streamlit Community Cloud
1. Buat repo GitHub baru, upload `app.py` dan `requirements.txt` (dan file
   GeoJSON asli jika dipisah dari kode).
2. Buka https://share.streamlit.io → Sign in with GitHub.
3. Klik **New app** → pilih repo → pilih `app.py` sebagai main file → **Deploy**.
4. Tunggu proses build (1-3 menit) → dapat URL publik seperti
   `https://nama-app.streamlit.app`.

## 4. Deliverables yang perlu kamu siapkan sendiri
- **Live URL**: link dari Streamlit Cloud setelah deploy.
- **Screenshot**: 1 tampilan penuh peta + legenda, 1 tampilan popup RW rentan
  yang sedang diklik (klik dulu poligon RW di layer "Blank Spot Evakuasi"
  atau "Populasi Rentan").
- **Laporan Singkat (1 halaman)**: ringkasan latar belakang, tools yang
  dipilih (Streamlit + Folium) beserta alasannya, langkah kerja, dan
  kesimpulan. Bisa saya bantu buatkan drafnya kalau perlu.
