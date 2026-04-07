"""
Agriculture Efficiency Profit Optimizer - Configuration File
Konstanta, koefisien emisi (IPCC/FAO), dan parameter regional Solo Raya

REFERENCES:
- IPCC 2019: Agriculture, Forestry and Other Land Use (AFOLU)
- FAO 2021: Greenhouse Gas Emissions from Agriculture
- BPS Jawa Tengah 2023
- Kementan 2024: Pedoman Budidaya
"""

# ============================================================================
# KOEFISIEN EMISI (IPCC/FAO)
# ============================================================================

EMISSION_FACTORS = {
    # Pupuk (kg CO₂e per kg pupuk) - IPCC 2019
    'urea': 0.9,           # Produksi + N₂O emissions
    'npk': 0.5,            # Compound fertilizer
    'organik': 0.1,        # Kompos/manure
    'tsp': 0.4,            # Triple Super Phosphate
    'kcl': 0.3,            # Potassium Chloride
    
    # Air irigasi (ton CO₂e per m³) - FAO 2021
    'air': 0.0001,         # Energy for pumping
    
    # Transport (kg CO₂e per ton-km) - IPCC 2019
    'transport_truck': 0.062,
    'transport_motor': 0.090,
    
    # Pengolahan lahan (kg CO₂e per ha) - FAO
    'tillage': 50,         # Traktor/hand tractor
    'no_till': 10,         # Reduced tillage
    
    # Pembakaran biomass (kg CO₂e per ton biomass)
    'burning': 1600,       # Jerami/residue burning
}

# ============================================================================
# DEFAULT PARAMETERS PER KOMODITAS
# ============================================================================

CROP_DEFAULTS = {
    'padi': {
        'yield_per_ha': 5.0,           # ton/ha (GKG)
        'musim_per_tahun': 2,
        'harga_per_kg': 5500,          # Rp/kg GKP
        'yield_pengolahan': 0.63,      # GKG → Beras (63%)
        'loss_pascapanen': 0.08,       # 8% loss
        'pupuk_urea_kg_ha': 300,
        'pupuk_npk_kg_ha': 200,
        'pupuk_organik_kg_ha': 500,
        'pestisida_kg_ha': 5,
        'air_m3_ha': 15000,            # 15,000 m³/ha/musim
        'benih_kg_ha': 40,
        'harga_benih': 12000,          # Rp/kg
        'harga_urea': 2400,            # Rp/kg
        'harga_npk': 3500,
        'harga_organik': 500,
        'harga_pestisida': 85000,      # Rp/kg
        'harga_herbisida': 75000,
        'tenaga_kerja_hok_ha': 120,    # HOK/ha/musim
        'upah_hok': 75000,             # Rp/HOK
        'sewa_lahan_ha_tahun': 4000000, # Rp 4 juta/ha/tahun
        'pbb_ha_tahun': 150000,
        'asuransi_ha_tahun': 200000,
        'penyusutan_persen': 0.15,     # 15% per tahun
        'transport_km': 50,            # km ke pasar
        'intermediary_persen': 0.05,   # 5% margin tengkulak
        'carbon_price': 150000,        # Rp/ton CO₂e
    },
    'jagung': {
        'yield_per_ha': 6.0,
        'musim_per_tahun': 2,
        'harga_per_kg': 4500,
        'yield_pengolahan': 0.75,      # Pipilan kering
        'loss_pascapanen': 0.10,
        'pupuk_urea_kg_ha': 350,
        'pupuk_npk_kg_ha': 250,
        'pupuk_organik_kg_ha': 500,
        'pestisida_kg_ha': 4,
        'air_m3_ha': 8000,
        'benih_kg_ha': 25,
        'harga_benih': 15000,
        'harga_urea': 2400,
        'harga_npk': 3500,
        'harga_organik': 500,
        'harga_pestisida': 90000,
        'harga_herbisida': 75000,
        'tenaga_kerja_hok_ha': 100,
        'upah_hok': 75000,
        'sewa_lahan_ha_tahun': 3500000,
        'pbb_ha_tahun': 150000,
        'asuransi_ha_tahun': 180000,
        'penyusutan_persen': 0.15,
        'transport_km': 50,
        'intermediary_persen': 0.06,
        'carbon_price': 150000,
    },
    'cabai': {
        'yield_per_ha': 12.0,
        'musim_per_tahun': 2,
        'harga_per_kg': 35000,
        'yield_pengolahan': 0.95,
        'loss_pascapanen': 0.15,
        'pupuk_urea_kg_ha': 200,
        'pupuk_npk_kg_ha': 400,
        'pupuk_organik_kg_ha': 2000,
        'pestisida_kg_ha': 10,
        'air_m3_ha': 6000,
        'benih_kg_ha': 0.5,
        'harga_benih': 800000,
        'harga_urea': 2400,
        'harga_npk': 3500,
        'harga_organik': 500,
        'harga_pestisida': 120000,
        'harga_herbisida': 75000,
        'tenaga_kerja_hok_ha': 200,
        'upah_hok': 80000,
        'sewa_lahan_ha_tahun': 5000000,
        'pbb_ha_tahun': 150000,
        'asuransi_ha_tahun': 300000,
        'penyusutan_persen': 0.15,
        'transport_km': 30,
        'intermediary_persen': 0.15,
        'carbon_price': 150000,
    },
    'bawang_merah': {
        'yield_per_ha': 10.0,
        'musim_per_tahun': 3,
        'harga_per_kg': 28000,
        'yield_pengolahan': 0.90,
        'loss_pascapanen': 0.12,
        'pupuk_urea_kg_ha': 150,
        'pupuk_npk_kg_ha': 350,
        'pupuk_organik_kg_ha': 3000,
        'pestisida_kg_ha': 8,
        'air_m3_ha': 4000,
        'benih_kg_ha': 1200,
        'harga_benih': 45000,
        'harga_urea': 2400,
        'harga_npk': 3500,
        'harga_organik': 500,
        'harga_pestisida': 150000,
        'harga_herbisida': 75000,
        'tenaga_kerja_hok_ha': 250,
        'upah_hok': 80000,
        'sewa_lahan_ha_tahun': 6000000,
        'pbb_ha_tahun': 150000,
        'asuransi_ha_tahun': 350000,
        'penyusutan_persen': 0.15,
        'transport_km': 40,
        'intermediary_persen': 0.12,
        'carbon_price': 150000,
    }
}

# ============================================================================
# THRESHOLD VALIDASI
# ============================================================================

VALIDATION_THRESHOLDS = {
    'padi': {
        'yield_min': 0.5,       # ton/ha minimum
        'yield_max': 12.0,      # ton/ha maximum
        'emisi_per_ton_min': 0.02,   # ton CO₂/ton produk
        'emisi_per_ton_max': 0.15,
        'water_per_kg_min': 2.0,     # m³/kg
        'water_per_kg_max': 15.0,
        'cost_per_kg_min': 2000,     # Rp/kg
        'cost_per_kg_max': 8000,
        'roi_min': -50,              # %
        'roi_max': 100,
    },
    'jagung': {
        'yield_min': 0.5,
        'yield_max': 15.0,
        'emisi_per_ton_min': 0.01,
        'emisi_per_ton_max': 0.12,
        'water_per_kg_min': 1.0,
        'water_per_kg_max': 10.0,
        'cost_per_kg_min': 1500,
        'cost_per_kg_max': 6000,
        'roi_min': -50,
        'roi_max': 150,
    },
    'cabai': {
        'yield_min': 2.0,
        'yield_max': 25.0,
        'emisi_per_ton_min': 0.05,
        'emisi_per_ton_max': 0.30,
        'water_per_kg_min': 0.5,
        'water_per_kg_max': 8.0,
        'cost_per_kg_min': 5000,
        'cost_per_kg_max': 25000,
        'roi_min': -50,
        'roi_max': 200,
    },
    'bawang_merah': {
        'yield_min': 2.0,
        'yield_max': 20.0,
        'emisi_per_ton_min': 0.03,
        'emisi_per_ton_max': 0.25,
        'water_per_kg_min': 0.3,
        'water_per_kg_max': 6.0,
        'cost_per_kg_min': 8000,
        'cost_per_kg_max': 30000,
        'roi_min': -50,
        'roi_max': 250,
    }
}

# ============================================================================
# REGIONAL PARAMETERS - SOLO RAYA, JAWA TENGAH
# ============================================================================

REGIONAL_PARAMS = {
    'curah_hujan_tahunan': 2000,    # mm/tahun
    'suhu_rata_rata': 27,            # °C
    'kelembaban': 75,                # %
    'zona_waktu': 'WIB',
    'elevasi_rata': 100,             # mdpl
    'luas_total_ha': 5000,           # Total area Solo Raya
    'jarak_pasar_utama': 15,         # km ke pasar
    'infrastruktur_skor': 8,         # 1-10
    'akses_kredit': 0.7,             # 70% petani akses kredit
    'akses_penyuluhan': 0.6,         # 60% akses penyuluhan
}

# ============================================================================
# MULTIPLIER FAKTOR
# ============================================================================

ZONA_IRIGASI_MULTIPLIER = {
    'Teknis': {'yield': 1.0, 'risk': 0.5},
    'Semi Teknis': {'yield': 0.9, 'risk': 0.7},
    'Sederhana': {'yield': 0.8, 'risk': 0.85},
    'Tadah Hujan': {'yield': 0.6, 'risk': 1.2},
}

TOPOGRAFI_MULTIPLIER = {
    'Datar': {'cost': 1.0, 'yield': 1.0},
    'Bergelombang': {'cost': 1.1, 'yield': 0.95},
    'Curam': {'cost': 1.3, 'yield': 0.8},
}

KUALITAS_OUTPUT_MULTIPLIER = {
    'Premium': 1.3,
    'Medium': 1.0,
    'Rendah': 0.7,
}

MUSIM_PANEN_MULTIPLIER = {
    'Peak': 0.9,      # Harga turun saat panen raya
    'Off-Peak': 1.1,  # Harga naik saat paceklik
}

TEKNOLOGI_MULTIPLIER = {
    'Konvensional': {'yield': 1.0, 'cost': 1.0, 'emisi': 1.0},
    'SRI': {'yield': 1.15, 'cost': 1.1, 'emisi': 0.7},  # System of Rice Intensification
    'Organik': {'yield': 0.8, 'cost': 1.3, 'emisi': 0.5},
    'Precision Agriculture': {'yield': 1.2, 'cost': 1.4, 'emisi': 0.8},
}

# ============================================================================
# CLIMATE RISK PARAMETERS
# ============================================================================

CLIMATE_THRESHOLDS = {
    'banjir_kritis': 30,       # hari/tahun
    'kekeringan_kritis': 60,   # hari/tahun
    'hama_kritis': 40,         # % serangan
    'curah_hujan_min': 1500,   # mm untuk padi
    'curah_hujan_max': 3000,
    'ph_optimal_min': 5.5,
    'ph_optimal_max': 7.0,
}

# ============================================================================
# DISCOUNT RATE & NPV PARAMETERS
# ============================================================================

FINANCIAL_PARAMS = {
    'discount_rate': 0.10,     # 10% per tahun
    'inflation_rate': 0.05,    # 5% per tahun
    'loan_interest': 0.12,     # 12% per tahun
    'tax_rate': 0.01,          # 1% pajak pertanian
}

# ============================================================================
# SUSTAINABILITY CERTIFICATION
# ============================================================================

CERTIFICATION_BENEFITS = {
    'Organik': {'price_premium': 0.3, 'cost': 5000000},  # 30% premium, 5 juta biaya
    'GAP': {'price_premium': 0.1, 'cost': 2000000},
    'Fair Trade': {'price_premium': 0.15, 'cost': 3000000},
    'Tidak Ada': {'price_premium': 0.0, 'cost': 0},
}

# ============================================================================
# UI SETTINGS
# ============================================================================

UI_CONFIG = {
    'primary_color': '#2E7D32',
    'secondary_color': '#FFA726',
    'warning_color': '#EF5350',
    'success_color': '#66BB6A',
    'chart_colors': ['#2E7D32', '#66BB6A', '#81C784', '#A5D6A7', '#C8E6C9'],
}
