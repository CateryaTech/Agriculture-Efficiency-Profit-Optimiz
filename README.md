# 🌾 Agriculture Efficiency Profit Optimizer

**Aplikasi Optimasi Pertanian Solo Raya dengan 5-Layer Framework**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-FF4B4B)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

## 📋 Deskripsi

Agriculture Efficiency Profit Optimizer adalah framework decision support system untuk optimasi pertanian di Solo Raya, Jawa Tengah. Aplikasi ini mengintegrasikan analisis ekonomi, lingkungan, dan risiko dalam satu platform yang komprehensif.

### ✨ Fitur Utama

- ✅ **Perhitungan Akurat**: Menggunakan koefisien emisi IPCC/FAO dan data BPS
- 📊 **5-Layer Framework**: Lahan, Produksi, Risiko, Pasar, Sustainability
- 💰 **Analisis Profitabilitas**: ROI, Payback Period, Break-even Analysis
- ⚡ **Metrik Efisiensi**: Land, Labor, Water, dan Fertilizer productivity
- ♻️ **Sustainability Index**: Carbon footprint, Water footprint, Sustainability scoring
- ⚠️ **Model Risiko Probabilistic**: Banjir, kekeringan, hama dengan faktor adaptasi
- 📈 **Advanced Analytics**: Sensitivity analysis, Monte Carlo simulation, Scenario comparison
- 🎯 **Multi-Objective Optimization**: Pareto frontier analysis

## 🐛 Bug Fixed

### Version 2.0 - Major Fixes

1. ✓ **Skala Produksi & Revenue** 
   - Fixed: Konversi ton ↔ kg yang benar
   - Validasi: 100 ha × 5 ton/ha × 2 musim = 1000 ton → Revenue ~4 miliar ✓

2. ✓ **Model Emisi**
   - Fixed: Menggunakan koefisien IPCC/FAO yang akurat
   - Validasi: Emisi per ton produk = 0.04-0.07 ton CO₂/ton ✓

3. ✓ **Struktur Biaya Lengkap**
   - Added: Fixed cost, Variable cost, Transaction cost, Hidden cost
   - Validasi: Total cost ~3.5-4.0 miliar untuk 100 ha ✓

4. ✓ **Model Risiko Realistis**
   - Fixed: Probabilistic risk (bukan linear penalty)
   - Added: Interaksi risiko, faktor adaptasi

5. ✓ **Metrik Output Komprehensif**
   - Added: 20+ metrik profitability, efficiency, sustainability, risk

6. ✓ **Validasi & Sanity Check**
   - Added: Fungsi validasi output otomatis
   - Warning system untuk output abnormal

## 📦 Instalasi

### Prerequisites

- Python 3.8 atau lebih tinggi
- pip (Python package manager)

### Steps

1. **Clone repository**
```bash
git clone https://github.com/AryHHAry/Agriculture-Efficiency-Profit-Optimizer.git
cd Agriculture Efficiency Profit Optimizer
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run aplikasi**
```bash
streamlit run app.py
```

4. **Buka browser**
```
http://localhost:8501
```

## 🚀 Cara Penggunaan

### Input Parameters

#### Layer A: Lahan & Alam
- **Komoditas**: Padi, Jagung, Cabai, Bawang Merah
- **Luas Lahan**: Area pertanian (ha)
- **Zona Irigasi**: Teknis, Semi Teknis, Sederhana, Tadah Hujan
- **Topografi**: Datar, Bergelombang, Curam
- **Curah Hujan**: mm/tahun
- **pH Tanah**: 4.0 - 9.0

#### Layer B: Produksi
- **Yield per ha**: Produktivitas lahan (ton/ha)
- **Musim Tanam**: Jumlah musim per tahun (1-4)
- **Teknologi**: Konvensional, SRI, Organik, Precision Agriculture
- **Pupuk**: Urea, NPK, Organik (kg/ha)
- **Pestisida & Herbisida**: kg/ha
- **Air Irigasi**: m³/ha/musim

#### Layer C: Risiko Iklim
- **Banjir**: Hari per tahun
- **Kekeringan**: Hari per tahun
- **Hama**: Persentase serangan

#### Layer D: Pasar
- **Harga Jual**: Rp/kg
- **Kualitas Output**: Premium, Medium, Rendah
- **Musim Panen**: Peak, Off-Peak
- **Jarak Transport**: km ke pasar

#### Layer E: Sustainability
- **Sertifikasi**: Organik, GAP, Fair Trade, Tidak Ada

### Output Results

#### Key Performance Indicators (KPI)
- **Produksi Total**: ton & ton/ha
- **Revenue**: Total & per ha
- **Profit**: Amount & ROI %
- **Sustainability Index**: 0-100 score

#### Detailed Analytics
1. **Profitability Tab**
   - Revenue, Cost breakdown, Profit
   - ROI, Profit Margin, Payback Period
   - Break-even Analysis, Safety Margin

2. **Efficiency Tab**
   - Land Productivity (ton/ha)
   - Labor Productivity (ton/HOK)
   - Water Use Efficiency (kg/m³)
   - Revenue & Cost per ha

3. **Sustainability Tab**
   - Carbon Intensity (ton CO₂/ton produk)
   - Total Emissions breakdown
   - Water Footprint (m³/kg)
   - Sustainability Index & Interpretation

4. **Risk Tab**
   - Risk Score (%)
   - Risk Category (Rendah/Sedang/Tinggi/Sangat Tinggi)
   - Production Penalty
   - Individual risk probabilities

5. **Analytics Tab**
   - Summary table semua metrik
   - Export to CSV functionality

## 📊 Validasi Test Case

### Input (100 ha Padi)
- Luas: 100 ha
- Yield: 5 ton/ha
- Musim: 2 per tahun
- Harga: Rp 5,500/kg
- Penalty: 10%
- Pupuk: Urea 300 kg/ha, NPK 200 kg/ha

### Expected Output ✓
- **Produksi**: 745-750 ton
- **Revenue**: Rp 4.0-4.1 miliar
- **Total Cost**: Rp 3.5-4.0 miliar
- **Profit**: Rp 100-500 juta
- **ROI**: 5-15%
- **Emisi Total**: 30-50 ton CO₂
- **Emisi per ton**: 0.04-0.07 ton CO₂/ton produk
- **Water Footprint**: 7-10 m³/kg

## 📚 Referensi & Sumber Data

### Koefisien Emisi
- IPCC 2019: Agriculture, Forestry and Other Land Use (AFOLU)
- FAO 2021: Greenhouse Gas Emissions from Agriculture

### Data Produksi & Harga
- BPS Jawa Tengah 2023: Statistik Pertanian
- Kementan 2024: Pedoman Budidaya Tanaman Pangan

### Regional Parameters
- Solo Raya, Jawa Tengah
- Curah hujan: ~2000 mm/tahun
- Suhu rata-rata: 27°C

## 🛠️ Struktur File

```
Agriculture Efficiency Profit Optimizer/
│
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration & constants
├── utils.py                    # Utility functions
├── advanced_analytics.py       # Analytics module
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
│
├── data/                       # (Optional) Data folder
│   ├── regional_params.json
│   └── crop_defaults.json
│
└── docs/                       # (Optional) Additional docs
    ├── methodology.md
    └── references.md
```

## 🔧 Advanced Features

### Sensitivity Analysis
Analisis sensitivitas untuk menguji dampak perubahan parameter terhadap output.

### Monte Carlo Simulation
Simulasi probabilistic untuk quantify uncertainty dalam hasil.

### Scenario Comparison
Bandingkan berbagai skenario budidaya:
- Status Quo
- Intensifikasi
- Organik
- SRI (System of Rice Intensification)
- Precision Agriculture
- Climate Smart

### Pareto Frontier Analysis
Multi-objective optimization untuk mencari trade-off optimal antara profit dan sustainability.

## ⚠️ Disclaimer

Aplikasi ini adalah **decision support tool**, bukan pengganti konsultasi profesional. Hasil perhitungan merupakan estimasi berdasarkan model matematika dan asumsi yang digunakan. Untuk keputusan investasi atau kebijakan, sebaiknya dikonsultasikan dengan ahli pertanian dan ekonom.

## 📝 License

MIT License - Lihat file [LICENSE](LICENSE) untuk detail.

## 👥 Contributors

- **Ary H** - Initial work & Bug Fixes

## 📧 Contact

Untuk pertanyaan atau feedback:
- GitHub: [@AryHHAry](https://github.com/AryHHAry)
- Email: [<aryhharyanto@proton.me>]

## 🙏 Acknowledgments

- IPCC & FAO untuk data koefisien emisi
- BPS Jawa Tengah untuk data regional
- Kementan untuk pedoman budidaya
- Streamlit community untuk framework yang luar biasa

---

**Made with ❤️ for sustainable agriculture in Solo Raya**
