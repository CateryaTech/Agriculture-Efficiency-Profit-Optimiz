# 🚀 Quick Start Guide - Agriculture Efficiency Profit Optimizer

Panduan cepat untuk memulai menggunakan Agricultural Efficiency Profit Optimizer.

## ⚡ 5 Menit Setup

### 1. Install Python
Pastikan Python 3.8+ sudah terinstall:
```bash
python --version  # Harus 3.8 atau lebih tinggi
```

### 2. Download & Setup
```bash
# Clone repository
git clone https://github.com/AryHHAry/Agriculture-Efficiency-Profit-Optimizer.git

# Masuk ke folder
cd Agriculture Efficiency Profit Optimizer

# Install dependencies
pip install -r requirements.txt
```

### 3. Jalankan Aplikasi
```bash
streamlit run app.py
```

### 4. Buka Browser
Otomatis terbuka di: `http://localhost:8501`

---

## 📱 Cara Menggunakan

### Langkah 1: Pilih Komoditas
Di sidebar, pilih komoditas yang akan dianalisis:
- 🌾 Padi
- 🌽 Jagung
- 🌶️ Cabai
- 🧅 Bawang Merah

### Langkah 2: Input Data Lahan
Masukkan informasi lahan Anda:
- **Luas Lahan**: Berapa hektar? (contoh: 100 ha)
- **Zona Irigasi**: Teknis / Semi Teknis / Sederhana / Tadah Hujan
- **Topografi**: Datar / Bergelombang / Curam
- **pH Tanah**: 4.0 - 9.0 (optimal: 5.5-7.0)

### Langkah 3: Input Data Produksi
Masukkan target & input produksi:
- **Yield Target**: ton/ha (contoh: 5 ton/ha untuk padi)
- **Musim Tanam**: Berapa kali dalam setahun? (1-4)
- **Pupuk**: Urea, NPK, Organik (kg/ha)
- **Pestisida/Herbisida**: kg/ha
- **Air Irigasi**: m³/ha per musim

### Langkah 4: Input Risiko Iklim
Estimasi risiko di lahan Anda:
- **Banjir**: Berapa hari per tahun?
- **Kekeringan**: Berapa hari per tahun?
- **Hama**: Persentase serangan (%)

### Langkah 5: Input Data Pasar
Masukkan informasi pasar:
- **Harga Jual**: Rp/kg (contoh: Rp 5,500/kg untuk beras)
- **Kualitas Output**: Premium / Medium / Rendah
- **Musim Panen**: Peak (panen raya) / Off-Peak
- **Jarak ke Pasar**: kilometer

### Langkah 6: Pilih Sustainability
Apakah ada sertifikasi?
- Organik
- GAP (Good Agricultural Practice)
- Fair Trade
- Tidak Ada

### Langkah 7: HITUNG!
Klik tombol **"🚀 HITUNG OPTIMASI"**

---

## 📊 Membaca Hasil

### Key Performance Indicators (KPI)
4 metrik utama akan muncul di atas:

1. **Produksi Total**
   - Total produksi dalam ton
   - Produksi per hektar

2. **Revenue**
   - Total pendapatan
   - Pendapatan per hektar

3. **Profit**
   - Keuntungan bersih
   - ROI (Return on Investment) %

4. **Sustainability Index**
   - Skor 0-100
   - Interpretasi: Merah/Kuning/Hijau

### Tab Analisis

#### 💰 Tab Profitability
- Breakdown revenue & biaya
- Margin keuntungan
- Break-even analysis
- Payback period

**Interpretasi:**
- ROI > 20%: Sangat Baik ✅
- ROI 10-20%: Baik ✅
- ROI 0-10%: Cukup ⚠️
- ROI < 0%: Rugi ❌

#### ⚡ Tab Efficiency
- Produktivitas lahan (ton/ha)
- Produktivitas tenaga kerja
- Efisiensi penggunaan air
- Efisiensi biaya

**Interpretasi:**
- Land productivity > 5 ton/ha (padi): Baik ✅
- Water use efficiency > 0.1 kg/m³: Efisien ✅

#### ♻️ Tab Sustainability
- Carbon footprint
- Water footprint
- Sustainability score
- Breakdown emisi

**Interpretasi:**
- Emisi per ton < 0.07 ton CO₂: Baik ✅
- Water footprint < 10 m³/kg: Efisien ✅
- Sustainability index > 70: Berkelanjutan ✅

#### ⚠️ Tab Risk
- Skor risiko total
- Kategori risiko
- Probabilitas risiko individual
- Dampak terhadap produksi

**Interpretasi:**
- Risk score < 20%: Rendah ✅
- Risk score 20-40%: Sedang ⚠️
- Risk score > 40%: Tinggi ❌

#### 📈 Tab Analytics
- Tabel summary lengkap
- Export ke CSV
- Data untuk analisis lanjutan

---

## 💡 Tips & Best Practices

### Untuk Hasil Akurat:
1. **Gunakan Data Real**: Input data aktual dari lahan Anda
2. **Cek Historical Data**: Lihat catatan musim sebelumnya
3. **Update Harga**: Gunakan harga pasar terkini
4. **Sesuaikan Musim**: Pertimbangkan musim hujan/kemarau

### Untuk Optimasi:
1. **Bandingkan Skenario**: Coba berbagai kombinasi input
2. **Perhatikan Warning**: Jika ada peringatan validasi, cek ulang input
3. **Fokus ROI**: Prioritaskan skenario dengan ROI tertinggi
4. **Sustainability**: Seimbangkan profit dengan sustainability index

### Untuk Decision Making:
1. **Jangan Hanya Lihat Profit**: Pertimbangkan juga risiko & sustainability
2. **Long-term View**: Pikirkan keberlanjutan jangka panjang
3. **Local Context**: Sesuaikan dengan kondisi lokal Anda
4. **Konsultasi Expert**: Untuk keputusan besar, konsultasi dengan ahli

---

## 🎯 Contoh Use Case

### Case Study: Petani Padi 100 Ha

**Situasi:**
- Pak Budi memiliki 100 ha sawah di Solo Raya
- Ingin meningkatkan profitabilitas
- Khawatir dengan perubahan iklim

**Input:**
```
Komoditas: Padi
Luas: 100 ha
Yield: 5 ton/ha
Musim: 2 per tahun
Zona Irigasi: Teknis
Harga: Rp 5,500/kg
Teknologi: Konvensional
```

**Output:**
```
Produksi: ~850 ton/tahun
Revenue: ~Rp 4.7 miliar
Cost: ~Rp 3.8 miliar
Profit: ~Rp 900 juta
ROI: ~24%
Sustainability: 65/100
```

**Analisis:**
✅ ROI sangat baik (24%)
✅ Profit positif
⚠️ Sustainability bisa ditingkatkan
💡 Rekomendasi: Pertimbangkan SRI untuk efisiensi air

**Action Items:**
1. Coba skenario SRI (hemat air 50%)
2. Pertimbangkan pupuk organik
3. Tingkatkan manajemen risiko iklim

---

## 🔍 Troubleshooting

### Output Tidak Masuk Akal?

#### Revenue Terlalu Kecil?
✅ Cek: Pastikan satuan sudah benar (ton, bukan kg)
✅ Cek: Harga per kg, bukan per ton
✅ Cek: Luas dalam hektar, bukan meter

#### Profit Negatif?
✅ Cek: Harga jual mencerminkan harga pasar?
✅ Cek: Biaya input tidak over-estimasi?
✅ Cek: Yield target realistis?

#### Emisi Sangat Tinggi?
✅ Cek: Input pupuk dalam kg/ha, bukan total
✅ Cek: Jarak transport realistis?

### Aplikasi Error?

#### Module Not Found
```bash
pip install -r requirements.txt --upgrade
```

#### Port Already in Use
```bash
streamlit run app.py --server.port=8502
```

#### Browser Tidak Terbuka
Manual: Buka `http://localhost:8501` di browser

---

## 📞 Butuh Bantuan?

### Dokumentasi Lengkap
Lihat: [README.md](README.md)

### Report Bug
GitHub Issues: [Link]

### Diskusi
GitHub Discussions: [Link]

### Email
Technical support: your-email@example.com

---

## 🎓 Video Tutorial (Coming Soon)

- [ ] Basic Usage (5 menit)
- [ ] Advanced Features (15 menit)
- [ ] Optimization Scenarios (10 menit)
- [ ] Case Studies (20 menit)

---

## ✅ Checklist Sebelum Mulai

- [ ] Python 3.8+ terinstall
- [ ] Dependencies terinstall
- [ ] Data lahan siap
- [ ] Harga pasar terupdate
- [ ] Target yield ditentukan

**Siap? Let's optimize your farm! 🚀**

---

**Made with ❤️ for Indonesian Farmers**
**Version 2.0 | Last Updated: 2026-01-27**
