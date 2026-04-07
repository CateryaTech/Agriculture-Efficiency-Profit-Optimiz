"""
Agriculture Efficiency Profit Optimizer
Aplikasi optimasi pertanian Solo Raya dengan 5-layer framework

BUGS FIXED:
1. ✓ Skala produksi & revenue (ton vs kg conversion)
2. ✓ Model emisi (koefisien IPCC/FAO)
3. ✓ Struktur biaya lengkap
4. ✓ Model risiko realistis
5. ✓ Metrik output komprehensif
6. ✓ Validasi & sanity check
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Tuple, List

from config import (
    CROP_DEFAULTS, EMISSION_FACTORS, VALIDATION_THRESHOLDS,
    ZONA_IRIGASI_MULTIPLIER, TOPOGRAFI_MULTIPLIER, KUALITAS_OUTPUT_MULTIPLIER,
    MUSIM_PANEN_MULTIPLIER, TEKNOLOGI_MULTIPLIER, CLIMATE_THRESHOLDS,
    CERTIFICATION_BENEFITS, FINANCIAL_PARAMS, REGIONAL_PARAMS
)
from utils import (
    format_rupiah, format_angka, format_persen,
    validasi_output, interpretasi_roi, interpretasi_sustainability,
    interpretasi_efisiensi_air, interpretasi_emisi,
    hitung_sustainability_index, safe_divide, safe_percentage,
    ton_ke_kg, kg_ke_ton, generate_excel_report, generate_pdf_report
)

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Agriculture Efficiency Profit Optimizer",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CORE CALCULATION FUNCTIONS (FIXED!)
# ============================================================================

def hitung_produksi_FIXED(
    luas_ha: float,
    yield_per_ha_ton: float,
    musim_per_tahun: int,
    penalty_persen: float,
    yield_pengolahan: float,
    loss_pascapanen: float
) -> Tuple[float, float, float]:
    """
    FIXED: Perhitungan produksi dengan satuan KONSISTEN
    
    Returns:
        (produksi_kotor_ton, produksi_bersih_ton, produksi_final_ton)
    
    VALIDASI EXPECTED:
    Input: 100 ha × 5 ton/ha × 2 musim = 1000 ton
    Setelah penalty 10% = 900 ton
    Setelah yield_pengolahan 90% = 810 ton  
    Setelah loss 8% = 745.2 ton ✓
    """
    # Step 1: Produksi kotor (dalam TON, bukan kg!)
    produksi_kotor_ton = luas_ha * yield_per_ha_ton * musim_per_tahun
    
    # Step 2: Aplikasi penalty (risiko iklim, hama, dll)
    penalty_factor = 1 - (penalty_persen / 100)
    produksi_setelah_penalty_ton = produksi_kotor_ton * penalty_factor
    
    # Step 3: Yield pengolahan (misal: GKG → Beras)
    produksi_bersih_ton = produksi_setelah_penalty_ton * yield_pengolahan
    
    # Step 4: Loss pascapanen
    loss_factor = 1 - loss_pascapanen
    produksi_final_ton = produksi_bersih_ton * loss_factor
    
    return produksi_kotor_ton, produksi_bersih_ton, produksi_final_ton

def hitung_sustainability_FIXED(
    pupuk_urea_kg_ha: float,
    pupuk_npk_kg_ha: float,
    pupuk_organik_kg_ha: float,
    air_m3_ha: float,
    luas_ha: float,
    musim_per_tahun: int,
    transport_km: float,
    produksi_final_ton: float,
    teknologi: str = "Konvensional"
) -> Dict:
    """
    FIXED: Perhitungan emisi dengan koefisien IPCC/FAO
    
    VALIDASI EXPECTED:
    - 100 ha × 500 kg pupuk/ha × 0.7 kg CO₂e/kg = 35 ton CO₂
    - Transport 745 ton × 100 km × 0.062 = 4.6 ton CO₂
    - Total: ~40 ton CO₂ untuk seluruh operasi ✓
    - Emisi per ton output: 40/745 = 0.054 ton CO₂/ton produk ✓
    """
    
    # EMISI PUPUK (per musim, semua lahan)
    emisi_urea = pupuk_urea_kg_ha * luas_ha * musim_per_tahun * EMISSION_FACTORS['urea'] / 1000  # ke ton
    emisi_npk = pupuk_npk_kg_ha * luas_ha * musim_per_tahun * EMISSION_FACTORS['npk'] / 1000
    emisi_organik = pupuk_organik_kg_ha * luas_ha * musim_per_tahun * EMISSION_FACTORS['organik'] / 1000
    emisi_pupuk_total = emisi_urea + emisi_npk + emisi_organik
    
    # EMISI AIR (irigasi)
    total_air_m3 = air_m3_ha * luas_ha * musim_per_tahun
    emisi_air = total_air_m3 * EMISSION_FACTORS['air']  # sudah dalam ton
    
    # EMISI PENGOLAHAN LAHAN
    emisi_tillage = luas_ha * musim_per_tahun * EMISSION_FACTORS['tillage'] / 1000  # ke ton
    
    # EMISI TRANSPORT
    # produksi_final_ton × jarak_km × koefisien
    emisi_transport = produksi_final_ton * transport_km * EMISSION_FACTORS['transport_truck'] / 1000  # ke ton
    
    # TOTAL EMISI
    emisi_total_ton = emisi_pupuk_total + emisi_air + emisi_tillage + emisi_transport
    
    # Faktor teknologi
    tech_multiplier = TEKNOLOGI_MULTIPLIER.get(teknologi, {}).get('emisi', 1.0)
    emisi_total_ton *= tech_multiplier
    
    # EMISI PER TON PRODUK
    emisi_per_ton_produk = safe_divide(emisi_total_ton, produksi_final_ton, 0)
    
    # WATER FOOTPRINT
    water_per_kg = safe_divide(total_air_m3, produksi_final_ton * 1000, 0)  # m³ per kg
    
    return {
        'emisi_pupuk_ton': emisi_pupuk_total,
        'emisi_air_ton': emisi_air,
        'emisi_tillage_ton': emisi_tillage,
        'emisi_transport_ton': emisi_transport,
        'emisi_total_ton': emisi_total_ton,
        'emisi_per_ton_produk': emisi_per_ton_produk,
        'total_air_m3': total_air_m3,
        'water_per_kg': water_per_kg,
    }

def hitung_biaya_total_LENGKAP(
    luas_ha: float,
    musim_per_tahun: int,
    komoditas: str,
    pupuk_urea_kg_ha: float,
    pupuk_npk_kg_ha: float,
    pupuk_organik_kg_ha: float,
    pestisida_kg_ha: float,
    herbisida_kg_ha: float,
    air_m3_ha: float,
    benih_kg_ha: float,
    tenaga_kerja_hok_ha: float,
    transport_km: float,
    produksi_final_ton: float,
    sertifikasi: str = "Tidak Ada",
    teknologi: str = "Konvensional"
) -> Dict:
    """
    FIXED: Struktur biaya LENGKAP
    
    VALIDASI EXPECTED (100 ha padi):
    - Fixed: ~Rp 200 juta/tahun
    - Variable: ~Rp 15 juta/ha × 100 ha × 2 musim = Rp 3 miliar
    - Transaction: ~Rp 500 juta
    - Hidden: ~Rp 100 juta
    - Total: ~Rp 3.8 miliar ✓
    """
    
    defaults = CROP_DEFAULTS.get(komoditas, CROP_DEFAULTS['padi'])
    
    # ========================================================================
    # A. FIXED COSTS (per tahun, tidak tergantung musim)
    # ========================================================================
    
    # Sewa lahan
    sewa_lahan = defaults['sewa_lahan_ha_tahun'] * luas_ha
    
    # PBB (Pajak Bumi Bangunan)
    pbb = defaults['pbb_ha_tahun'] * luas_ha
    
    # Asuransi tanaman
    asuransi = defaults['asuransi_ha_tahun'] * luas_ha
    
    # Penyusutan alat (traktor, hand tractor, pompa, dll)
    # Asumsi: investasi alat = Rp 50 juta per 10 ha
    nilai_alat = (luas_ha / 10) * 50_000_000
    penyusutan = nilai_alat * defaults['penyusutan_persen']
    
    # Biaya sertifikasi
    biaya_sertifikasi = CERTIFICATION_BENEFITS.get(sertifikasi, {}).get('cost', 0)
    
    # Biaya administrasi (kantor, pembukuan, dll)
    biaya_admin = luas_ha * 100_000  # Rp 100k/ha/tahun
    
    TOTAL_FIXED_COST = sewa_lahan + pbb + asuransi + penyusutan + biaya_sertifikasi + biaya_admin
    
    # ========================================================================
    # B. VARIABLE COSTS (per musim)
    # ========================================================================
    
    # Benih
    biaya_benih_per_musim = benih_kg_ha * luas_ha * defaults['harga_benih']
    
    # Pupuk
    biaya_urea_per_musim = pupuk_urea_kg_ha * luas_ha * defaults['harga_urea']
    biaya_npk_per_musim = pupuk_npk_kg_ha * luas_ha * defaults['harga_npk']
    biaya_organik_per_musim = pupuk_organik_kg_ha * luas_ha * defaults['harga_organik']
    biaya_pupuk_per_musim = biaya_urea_per_musim + biaya_npk_per_musim + biaya_organik_per_musim
    
    # Pestisida & Herbisida (WAJIB!)
    biaya_pestisida_per_musim = pestisida_kg_ha * luas_ha * defaults['harga_pestisida']
    biaya_herbisida_per_musim = herbisida_kg_ha * luas_ha * defaults['harga_herbisida']
    
    # Air irigasi (jika pakai pompa)
    # Asumsi: Rp 50/m³ untuk biaya pompa
    biaya_air_per_musim = air_m3_ha * luas_ha * 50
    
    # Tenaga kerja
    biaya_tk_per_musim = tenaga_kerja_hok_ha * luas_ha * defaults['upah_hok']
    
    # BBM & Listrik (untuk mesin)
    biaya_energi_per_musim = luas_ha * 500_000  # Rp 500k/ha/musim
    
    # Plastik mulsa (jika hortikultura)
    biaya_mulsa_per_musim = 0
    if komoditas in ['cabai', 'bawang_merah']:
        biaya_mulsa_per_musim = luas_ha * 1_000_000  # Rp 1 juta/ha
    
    # Karung & packaging
    jumlah_karung = produksi_final_ton * 20  # 20 karung per ton
    biaya_packaging_per_musim = jumlah_karung * 5_000  # Rp 5k/karung
    
    # Total variable per musim
    total_variable_per_musim = (
        biaya_benih_per_musim +
        biaya_pupuk_per_musim +
        biaya_pestisida_per_musim +
        biaya_herbisida_per_musim +
        biaya_air_per_musim +
        biaya_tk_per_musim +
        biaya_energi_per_musim +
        biaya_mulsa_per_musim +
        biaya_packaging_per_musim
    )
    
    # Total variable setahun
    TOTAL_VARIABLE_COST = total_variable_per_musim * musim_per_tahun
    
    # Faktor teknologi
    tech_cost_multiplier = TEKNOLOGI_MULTIPLIER.get(teknologi, {}).get('cost', 1.0)
    TOTAL_VARIABLE_COST *= tech_cost_multiplier
    
    # ========================================================================
    # C. TRANSACTION COSTS
    # ========================================================================
    
    # Transport ke pasar
    biaya_transport = produksi_final_ton * transport_km * 500  # Rp 500/ton-km
    
    # Biaya intermediary (tengkulak)
    # Dihitung nanti dari revenue
    
    # Pungutan retribusi
    biaya_retribusi = produksi_final_ton * 1000 * 50  # Rp 50/kg
    
    TOTAL_TRANSACTION_COST = biaya_transport + biaya_retribusi
    
    # ========================================================================
    # D. HIDDEN COSTS (eksternalitas)
    # ========================================================================
    
    # Carbon price
    # (akan dihitung dari emisi)
    
    # Water scarcity penalty (jika > threshold)
    water_scarcity_cost = 0
    if air_m3_ha > 20000:  # Threshold tinggi
        excess_water = (air_m3_ha - 20000) * luas_ha * musim_per_tahun
        water_scarcity_cost = excess_water * 100  # Rp 100/m³ excess
    
    # Soil degradation cost (asumsi 2% dari revenue per tahun)
    # Akan dihitung nanti
    
    TOTAL_HIDDEN_COST = water_scarcity_cost
    
    # ========================================================================
    # TOTAL KESELURUHAN
    # ========================================================================
    
    TOTAL_COST = TOTAL_FIXED_COST + TOTAL_VARIABLE_COST + TOTAL_TRANSACTION_COST + TOTAL_HIDDEN_COST
    
    return {
        'fixed_cost': TOTAL_FIXED_COST,
        'variable_cost': TOTAL_VARIABLE_COST,
        'transaction_cost': TOTAL_TRANSACTION_COST,
        'hidden_cost': TOTAL_HIDDEN_COST,
        'total_cost': TOTAL_COST,
        # Breakdown fixed
        'sewa_lahan': sewa_lahan,
        'pbb': pbb,
        'asuransi': asuransi,
        'penyusutan': penyusutan,
        'biaya_sertifikasi': biaya_sertifikasi,
        'biaya_admin': biaya_admin,
        # Breakdown variable
        'biaya_benih': biaya_benih_per_musim * musim_per_tahun,
        'biaya_pupuk': biaya_pupuk_per_musim * musim_per_tahun,
        'biaya_pestisida': biaya_pestisida_per_musim * musim_per_tahun,
        'biaya_herbisida': biaya_herbisida_per_musim * musim_per_tahun,
        'biaya_air': biaya_air_per_musim * musim_per_tahun,
        'biaya_tk': biaya_tk_per_musim * musim_per_tahun,
        'biaya_energi': biaya_energi_per_musim * musim_per_tahun,
        'biaya_packaging': biaya_packaging_per_musim * musim_per_tahun,
        # Breakdown transaction
        'biaya_transport': biaya_transport,
        'biaya_retribusi': biaya_retribusi,
    }

def hitung_revenue(
    produksi_final_ton: float,
    harga_per_kg: float,
    kualitas: str = "Medium",
    musim_panen: str = "Peak",
    sertifikasi: str = "Tidak Ada"
) -> Dict:
    """
    Hitung revenue dengan multiplier kualitas, musim, dan sertifikasi
    
    VALIDASI EXPECTED:
    745.2 ton × 1000 kg × Rp 5,500 = Rp 4,098,600,000 (4+ miliar) ✓
    """
    # Base revenue
    produksi_kg = ton_ke_kg(produksi_final_ton)
    revenue_base = produksi_kg * harga_per_kg
    
    # Multiplier kualitas
    kualitas_mult = KUALITAS_OUTPUT_MULTIPLIER.get(kualitas, 1.0)
    
    # Multiplier musim
    musim_mult = MUSIM_PANEN_MULTIPLIER.get(musim_panen, 1.0)
    
    # Premium sertifikasi
    cert_premium = CERTIFICATION_BENEFITS.get(sertifikasi, {}).get('price_premium', 0)
    cert_mult = 1 + cert_premium
    
    # Revenue final
    revenue_final = revenue_base * kualitas_mult * musim_mult * cert_mult
    
    return {
        'revenue_base': revenue_base,
        'revenue_final': revenue_final,
        'kualitas_multiplier': kualitas_mult,
        'musim_multiplier': musim_mult,
        'cert_multiplier': cert_mult,
    }

def hitung_risiko_REALISTIS(
    banjir_hari: float,
    kekeringan_hari: float,
    hama_persen: float,
    zona_irigasi: str,
    curah_hujan_mm: float,
    ph_tanah: float,
    topografi: str
) -> Dict:
    """
    FIXED: Model risiko probabilistic (bukan linear penalty)
    """
    
    # Ambang batas GAGAL TOTAL
    if banjir_hari > CLIMATE_THRESHOLDS['banjir_kritis'] and zona_irigasi == "Tadah Hujan":
        return {
            'risk_score': 100.0,
            'risk_category': "GAGAL TOTAL",
            'penalty_persen': 100.0,
            'detail': "Banjir ekstrem pada lahan tadah hujan"
        }
    
    # PROBABILISTIC RISK (multiplicative, bukan additive!)
    # Prob_gagal = 1 - (1 - P_banjir) × (1 - P_kekeringan) × (1 - P_hama)
    
    p_banjir = min(banjir_hari / 60, 0.8)  # Max 80%
    p_kekeringan = min(kekeringan_hari / 90, 0.8)
    p_hama = hama_persen / 100
    
    risk_compound = 1 - (1 - p_banjir) * (1 - p_kekeringan) * (1 - p_hama)
    
    # FAKTOR ADAPTASI
    
    # Zona irigasi
    zona_mult = ZONA_IRIGASI_MULTIPLIER.get(zona_irigasi, {}).get('risk', 1.0)
    risk_compound *= zona_mult
    
    # Topografi
    if topografi == "Curam":
        risk_compound *= 1.2  # Lebih rentan erosi
    
    # pH tanah (buffering)
    ph_opt_min = CLIMATE_THRESHOLDS['ph_optimal_min']
    ph_opt_max = CLIMATE_THRESHOLDS['ph_optimal_max']
    if ph_opt_min <= ph_tanah <= ph_opt_max:
        risk_compound *= 0.8  # Kondisi optimal
    elif ph_tanah < 4.5 or ph_tanah > 8.5:
        risk_compound *= 1.3  # Kondisi buruk
    
    # Curah hujan
    if curah_hujan_mm < CLIMATE_THRESHOLDS['curah_hujan_min']:
        risk_compound *= 1.2
    elif curah_hujan_mm > CLIMATE_THRESHOLDS['curah_hujan_max']:
        risk_compound *= 1.15
    
    # Batasi 0-100%
    risk_compound = max(0, min(1, risk_compound))
    risk_score = risk_compound * 100
    
    # Penalty produksi (non-linear)
    # Mild risk: small penalty
    # High risk: exponential penalty
    if risk_score < 20:
        penalty = risk_score * 0.5
        category = "RENDAH"
    elif risk_score < 40:
        penalty = 10 + (risk_score - 20) * 1.0
        category = "SEDANG"
    elif risk_score < 60:
        penalty = 30 + (risk_score - 40) * 1.5
        category = "TINGGI"
    else:
        penalty = 60 + (risk_score - 60) * 2.0
        category = "SANGAT TINGGI"
    
    penalty = min(penalty, 95)  # Max 95% penalty
    
    return {
        'risk_score': risk_score,
        'risk_category': category,
        'penalty_persen': penalty,
        'p_banjir': p_banjir * 100,
        'p_kekeringan': p_kekeringan * 100,
        'p_hama': p_hama * 100,
        'detail': f"Risiko compound: {risk_score:.1f}%"
    }

# ============================================================================
# METRIK PROFITABILITY, EFFICIENCY, SUSTAINABILITY, RISK
# ============================================================================

def hitung_metrik_lengkap(
    produksi_final_ton: float,
    luas_ha: float,
    revenue: float,
    total_cost: float,
    fixed_cost: float,
    variable_cost: float,
    emisi_total_ton: float,
    total_air_m3: float,
    tenaga_kerja_hok_total: float,
    komoditas: str,
    musim_per_tahun: int
) -> Dict:
    """
    Hitung semua metrik: profitability, efficiency, sustainability, risk
    """
    
    # ========================================================================
    # PROFITABILITY METRICS
    # ========================================================================
    
    profit = revenue - total_cost
    roi = safe_percentage(profit, total_cost)
    
    # Payback period (tahun)
    annual_cashflow = revenue - variable_cost
    payback_period = safe_divide(total_cost, annual_cashflow, 999)
    
    # Profit margin
    profit_margin = safe_percentage(profit, revenue)
    
    # Break-even analysis
    defaults = CROP_DEFAULTS.get(komoditas, CROP_DEFAULTS['padi'])
    harga_per_kg = defaults['harga_per_kg']
    breakeven_produksi_kg = safe_divide(total_cost, harga_per_kg, 0)
    breakeven_yield_ha = safe_divide(kg_ke_ton(breakeven_produksi_kg), luas_ha * musim_per_tahun, 0)
    
    # Safety margin
    breakeven_revenue = breakeven_produksi_kg * harga_per_kg
    safety_margin = safe_percentage(revenue - breakeven_revenue, revenue)
    
    # ========================================================================
    # EFFICIENCY METRICS
    # ========================================================================
    
    # Cost per kg
    cost_per_kg = safe_divide(total_cost, ton_ke_kg(produksi_final_ton), 0)
    
    # Revenue per ha
    revenue_per_ha = safe_divide(revenue, luas_ha, 0)
    
    # Productivity
    land_productivity = safe_divide(produksi_final_ton, luas_ha, 0)  # ton/ha
    labor_productivity = safe_divide(produksi_final_ton, tenaga_kerja_hok_total, 0)  # ton/HOK
    
    # Resource efficiency
    water_use_efficiency = safe_divide(ton_ke_kg(produksi_final_ton), total_air_m3, 0)  # kg/m³
    
    # Fertilizer use efficiency (asumsi total pupuk)
    # Di sini bisa ditambahkan jika data pupuk tersedia
    
    # ========================================================================
    # SUSTAINABILITY METRICS
    # ========================================================================
    
    # Carbon intensity
    carbon_intensity = safe_divide(emisi_total_ton, produksi_final_ton, 0)  # ton CO₂/ton produk
    carbon_intensity_kg = carbon_intensity * 1000  # kg CO₂/ton produk
    
    # Water footprint
    water_footprint = safe_divide(total_air_m3, ton_ke_kg(produksi_final_ton), 0)  # m³/kg
    
    # Land productivity (sudah dihitung di atas)
    
    # Sustainability index
    sustainability_index = hitung_sustainability_index(
        carbon_intensity,
        water_footprint,
        land_productivity,
        komoditas
    )
    
    # ========================================================================
    # RISK METRICS
    # ========================================================================
    
    # Volatility-adjusted return (simplified)
    # Asumsi volatilitas 20% untuk pertanian
    volatility = 0.20
    sharpe_ratio = safe_divide(profit, total_cost * volatility, 0)
    
    # ========================================================================
    # RETURN DICTIONARY
    # ========================================================================
    
    return {
        # Profitability
        'profit': profit,
        'roi': roi,
        'payback_period': payback_period,
        'profit_margin': profit_margin,
        'breakeven_yield_ha': breakeven_yield_ha,
        'safety_margin': safety_margin,
        
        # Efficiency
        'cost_per_kg': cost_per_kg,
        'revenue_per_ha': revenue_per_ha,
        'land_productivity': land_productivity,
        'labor_productivity': labor_productivity,
        'water_use_efficiency': water_use_efficiency,
        
        # Sustainability
        'carbon_intensity': carbon_intensity,
        'carbon_intensity_kg': carbon_intensity_kg,
        'water_footprint': water_footprint,
        'sustainability_index': sustainability_index,
        
        # Risk
        'sharpe_ratio': sharpe_ratio,
    }

# ============================================================================
# MAIN STREAMLIT APP
# ============================================================================

def main():
    st.title("🌾 Agriculture Efficiency Profit Optimizer")
    st.markdown("### Optimasi Pertanian Solo Raya dengan Ethical AI & Sustainability Analysis")
    st.markdown("---")
    
    # Sidebar inputs
    st.sidebar.header("📊 Input Parameters")
    
    # Layer 1: Lahan & Alam
    st.sidebar.subheader("🌍 Layer A: Lahan & Alam")
    
    komoditas = st.sidebar.selectbox(
        "Komoditas",
        options=list(CROP_DEFAULTS.keys()),
        format_func=lambda x: x.replace('_', ' ').title()
    )
    
    defaults = CROP_DEFAULTS[komoditas]
    
    luas_ha = st.sidebar.number_input(
        "Luas Lahan (ha)",
        min_value=0.1,
        max_value=10000.0,
        value=100.0,
        step=0.1
    )
    
    zona_irigasi = st.sidebar.selectbox(
        "Zona Irigasi",
        options=list(ZONA_IRIGASI_MULTIPLIER.keys())
    )
    
    topografi = st.sidebar.selectbox(
        "Topografi",
        options=list(TOPOGRAFI_MULTIPLIER.keys())
    )
    
    curah_hujan_mm = st.sidebar.number_input(
        "Curah Hujan (mm/tahun)",
        min_value=500,
        max_value=5000,
        value=REGIONAL_PARAMS['curah_hujan_tahunan'],
        step=100
    )
    
    ph_tanah = st.sidebar.slider(
        "pH Tanah",
        min_value=4.0,
        max_value=9.0,
        value=6.5,
        step=0.1
    )
    
    # Layer 2: Produksi
    st.sidebar.subheader("🌱 Layer B: Produksi")
    
    yield_per_ha = st.sidebar.number_input(
        "Yield per ha (ton/ha)",
        min_value=0.1,
        max_value=50.0,
        value=float(defaults['yield_per_ha']),
        step=0.1
    )
    
    musim_per_tahun = st.sidebar.number_input(
        "Musim Tanam per Tahun",
        min_value=1,
        max_value=4,
        value=int(defaults['musim_per_tahun']),
        step=1
    )
    
    teknologi = st.sidebar.selectbox(
        "Teknologi Budidaya",
        options=list(TEKNOLOGI_MULTIPLIER.keys())
    )
    
    # Pupuk inputs
    col1, col2 = st.sidebar.columns(2)
    with col1:
        pupuk_urea = st.number_input(
            "Urea (kg/ha)",
            min_value=0,
            max_value=1000,
            value=int(defaults['pupuk_urea_kg_ha']),
            step=10
        )
    with col2:
        pupuk_npk = st.number_input(
            "NPK (kg/ha)",
            min_value=0,
            max_value=1000,
            value=int(defaults['pupuk_npk_kg_ha']),
            step=10
        )
    
    pupuk_organik = st.sidebar.number_input(
        "Pupuk Organik (kg/ha)",
        min_value=0,
        max_value=5000,
        value=int(defaults['pupuk_organik_kg_ha']),
        step=50
    )
    
    pestisida_kg_ha = st.sidebar.number_input(
        "Pestisida (kg/ha)",
        min_value=0,
        max_value=50,
        value=int(defaults['pestisida_kg_ha']),
        step=1
    )
    
    herbisida_kg_ha = st.sidebar.number_input(
        "Herbisida (kg/ha)",
        min_value=0,
        max_value=50,
        value=3,
        step=1
    )
    
    air_m3_ha = st.sidebar.number_input(
        "Air Irigasi (m³/ha/musim)",
        min_value=0,
        max_value=30000,
        value=int(defaults['air_m3_ha']),
        step=500
    )
    
    # Layer 3: Risiko
    st.sidebar.subheader("⚠️ Layer C: Risiko Iklim")
    
    banjir_hari = st.sidebar.slider(
        "Hari Banjir per Tahun",
        min_value=0,
        max_value=60,
        value=5,
        step=1
    )
    
    kekeringan_hari = st.sidebar.slider(
        "Hari Kekeringan per Tahun",
        min_value=0,
        max_value=120,
        value=10,
        step=5
    )
    
    hama_persen = st.sidebar.slider(
        "Serangan Hama (%)",
        min_value=0,
        max_value=80,
        value=5,
        step=5
    )
    
    # Layer 4: Pasar
    st.sidebar.subheader("💰 Layer D: Pasar")
    
    harga_per_kg = st.sidebar.number_input(
        "Harga Jual (Rp/kg)",
        min_value=100,
        max_value=200000,
        value=int(defaults['harga_per_kg']),
        step=100
    )
    
    kualitas_output = st.sidebar.selectbox(
        "Kualitas Output",
        options=list(KUALITAS_OUTPUT_MULTIPLIER.keys())
    )
    
    musim_panen = st.sidebar.selectbox(
        "Musim Panen",
        options=list(MUSIM_PANEN_MULTIPLIER.keys())
    )
    
    transport_km = st.sidebar.number_input(
        "Jarak Transport (km)",
        min_value=1,
        max_value=500,
        value=int(defaults['transport_km']),
        step=10
    )
    
    # Layer 5: Sustainability
    st.sidebar.subheader("♻️ Layer E: Sustainability")
    
    sertifikasi = st.sidebar.selectbox(
        "Sertifikasi",
        options=list(CERTIFICATION_BENEFITS.keys())
    )
    
    # ========================================================================
    # CALCULATION
    # ========================================================================
    
    if st.sidebar.button("🚀 HITUNG OPTIMASI", type="primary"):
        with st.spinner("Menghitung..."):
            
            # Step 1: Hitung risiko
            risk_result = hitung_risiko_REALISTIS(
                banjir_hari, kekeringan_hari, hama_persen,
                zona_irigasi, curah_hujan_mm, ph_tanah, topografi
            )
            
            penalty_persen = risk_result['penalty_persen']
            
            # Step 2: Hitung produksi
            prod_kotor, prod_bersih, prod_final = hitung_produksi_FIXED(
                luas_ha=luas_ha,
                yield_per_ha_ton=yield_per_ha,
                musim_per_tahun=musim_per_tahun,
                penalty_persen=penalty_persen,
                yield_pengolahan=defaults['yield_pengolahan'],
                loss_pascapanen=defaults['loss_pascapanen']
            )
            
            # Apply teknologi multiplier
            tech_yield_mult = TEKNOLOGI_MULTIPLIER.get(teknologi, {}).get('yield', 1.0)
            prod_final *= tech_yield_mult
            
            # Apply zona irigasi multiplier
            zona_yield_mult = ZONA_IRIGASI_MULTIPLIER.get(zona_irigasi, {}).get('yield', 1.0)
            prod_final *= zona_yield_mult
            
            # Apply topografi multiplier
            topo_yield_mult = TOPOGRAFI_MULTIPLIER.get(topografi, {}).get('yield', 1.0)
            prod_final *= topo_yield_mult
            
            # Step 3: Hitung sustainability
            sustainability_result = hitung_sustainability_FIXED(
                pupuk_urea_kg_ha=pupuk_urea,
                pupuk_npk_kg_ha=pupuk_npk,
                pupuk_organik_kg_ha=pupuk_organik,
                air_m3_ha=air_m3_ha,
                luas_ha=luas_ha,
                musim_per_tahun=musim_per_tahun,
                transport_km=transport_km,
                produksi_final_ton=prod_final,
                teknologi=teknologi
            )
            
            # Step 4: Hitung revenue
            revenue_result = hitung_revenue(
                produksi_final_ton=prod_final,
                harga_per_kg=harga_per_kg,
                kualitas=kualitas_output,
                musim_panen=musim_panen,
                sertifikasi=sertifikasi
            )
            
            revenue_final = revenue_result['revenue_final']
            
            # Step 5: Hitung biaya
            tenaga_kerja_hok_ha = defaults['tenaga_kerja_hok_ha']
            benih_kg_ha = defaults['benih_kg_ha']
            
            cost_result = hitung_biaya_total_LENGKAP(
                luas_ha=luas_ha,
                musim_per_tahun=musim_per_tahun,
                komoditas=komoditas,
                pupuk_urea_kg_ha=pupuk_urea,
                pupuk_npk_kg_ha=pupuk_npk,
                pupuk_organik_kg_ha=pupuk_organik,
                pestisida_kg_ha=pestisida_kg_ha,
                herbisida_kg_ha=herbisida_kg_ha,
                air_m3_ha=air_m3_ha,
                benih_kg_ha=benih_kg_ha,
                tenaga_kerja_hok_ha=tenaga_kerja_hok_ha,
                transport_km=transport_km,
                produksi_final_ton=prod_final,
                sertifikasi=sertifikasi,
                teknologi=teknologi
            )
            
            total_cost = cost_result['total_cost']
            
            # Add carbon price to hidden cost
            carbon_cost = sustainability_result['emisi_total_ton'] * defaults['carbon_price']
            total_cost += carbon_cost
            cost_result['hidden_cost'] += carbon_cost
            cost_result['carbon_cost'] = carbon_cost
            
            # Add intermediary cost
            intermediary_cost = revenue_final * defaults['intermediary_persen']
            total_cost += intermediary_cost
            cost_result['transaction_cost'] += intermediary_cost
            cost_result['intermediary_cost'] = intermediary_cost
            
            cost_result['total_cost'] = total_cost
            
            # Step 6: Hitung metrik lengkap
            tenaga_kerja_hok_total = tenaga_kerja_hok_ha * luas_ha * musim_per_tahun
            
            metrik = hitung_metrik_lengkap(
                produksi_final_ton=prod_final,
                luas_ha=luas_ha,
                revenue=revenue_final,
                total_cost=total_cost,
                fixed_cost=cost_result['fixed_cost'],
                variable_cost=cost_result['variable_cost'],
                emisi_total_ton=sustainability_result['emisi_total_ton'],
                total_air_m3=sustainability_result['total_air_m3'],
                tenaga_kerja_hok_total=tenaga_kerja_hok_total,
                komoditas=komoditas,
                musim_per_tahun=musim_per_tahun
            )
            
            # Step 7: Validasi output
            produksi_per_ha = prod_final / luas_ha
            
            warnings = validasi_output(
                komoditas=komoditas,
                produksi_ton=prod_final,
                produksi_per_ha=produksi_per_ha,
                revenue=revenue_final,
                total_cost=total_cost,
                emisi_total_ton=sustainability_result['emisi_total_ton'],
                emisi_per_ton=sustainability_result['emisi_per_ton_produk'],
                water_per_kg=sustainability_result['water_per_kg'],
                roi=metrik['roi'],
                luas_lahan=luas_ha
            )
            
            # ================================================================
            # DISPLAY RESULTS
            # ================================================================
            
            st.success("✅ Perhitungan selesai!")
            
            # Show warnings if any
            if warnings:
                st.warning("### ⚠️ PERINGATAN VALIDASI")
                for w in warnings:
                    st.write(w)
                st.markdown("---")
            
            # KEY METRICS (Top)
            st.subheader("📊 Key Performance Indicators")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Produksi Total",
                    f"{prod_final:,.1f} ton",
                    f"{produksi_per_ha:.2f} ton/ha"
                )
            
            with col2:
                st.metric(
                    "Revenue",
                    format_rupiah(revenue_final),
                    f"{format_rupiah(metrik['revenue_per_ha'])}/ha"
                )
            
            with col3:
                st.metric(
                    "Profit",
                    format_rupiah(metrik['profit']),
                    f"ROI: {metrik['roi']:.1f}%"
                )
            
            with col4:
                st.metric(
                    "Sustainability Index",
                    f"{metrik['sustainability_index']:.1f}",
                    interpretasi_sustainability(metrik['sustainability_index'])
                )
            
            st.markdown("---")
            
            # DETAILED TABS
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "💰 Profitability",
                "⚡ Efficiency",
                "♻️ Sustainability",
                "⚠️ Risk",
                "📈 Analytics"
            ])
            
            with tab1:
                st.subheader("Analisis Profitabilitas")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Revenue", format_rupiah(revenue_final))
                    st.metric("Total Cost", format_rupiah(total_cost))
                    st.metric("Profit", format_rupiah(metrik['profit']))
                
                with col2:
                    st.metric("ROI", format_persen(metrik['roi']))
                    st.write(interpretasi_roi(metrik['roi']))
                    st.metric("Profit Margin", format_persen(metrik['profit_margin']))
                    st.metric("Payback Period", f"{metrik['payback_period']:.1f} tahun")
                
                with col3:
                    st.metric("Break-even Yield", f"{metrik['breakeven_yield_ha']:.2f} ton/ha")
                    st.metric("Safety Margin", format_persen(metrik['safety_margin']))
                    st.metric("Cost per kg", format_rupiah(metrik['cost_per_kg']))
                
                # Cost breakdown
                st.markdown("#### Breakdown Biaya")
                
                cost_df = pd.DataFrame({
                    'Kategori': ['Fixed Cost', 'Variable Cost', 'Transaction Cost', 'Hidden Cost'],
                    'Jumlah (Rp)': [
                        cost_result['fixed_cost'],
                        cost_result['variable_cost'],
                        cost_result['transaction_cost'],
                        cost_result['hidden_cost']
                    ]
                })
                
                fig_cost = px.pie(
                    cost_df,
                    values='Jumlah (Rp)',
                    names='Kategori',
                    title='Komposisi Biaya'
                )
                st.plotly_chart(fig_cost, use_container_width=True)
            
            with tab2:
                st.subheader("Analisis Efisiensi")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Land Productivity", f"{metrik['land_productivity']:.2f} ton/ha")
                    st.metric("Labor Productivity", f"{metrik['labor_productivity']:.3f} ton/HOK")
                    st.metric("Water Use Efficiency", f"{metrik['water_use_efficiency']:.3f} kg/m³")
                
                with col2:
                    st.metric("Revenue per ha", format_rupiah(metrik['revenue_per_ha']))
                    st.metric("Cost per kg", format_rupiah(metrik['cost_per_kg']))
                    # Add more efficiency metrics
            
            with tab3:
                st.subheader("Analisis Sustainability")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Carbon Intensity", f"{sustainability_result['emisi_per_ton_produk']:.3f} ton CO₂/ton produk")
                    st.write(interpretasi_emisi(sustainability_result['emisi_per_ton_produk'], komoditas))
                    
                    st.metric("Total Emisi", f"{sustainability_result['emisi_total_ton']:.1f} ton CO₂e")
                    
                    st.metric("Water Footprint", f"{sustainability_result['water_per_kg']:.2f} m³/kg")
                    st.write(interpretasi_efisiensi_air(sustainability_result['water_per_kg'], komoditas))
                
                with col2:
                    st.metric("Sustainability Index", f"{metrik['sustainability_index']:.1f}/100")
                    st.write(interpretasi_sustainability(metrik['sustainability_index']))
                    
                    # Emission breakdown
                    st.markdown("#### Breakdown Emisi")
                    emisi_df = pd.DataFrame({
                        'Sumber': ['Pupuk', 'Air', 'Pengolahan', 'Transport'],
                        'Emisi (ton CO₂)': [
                            sustainability_result['emisi_pupuk_ton'],
                            sustainability_result['emisi_air_ton'],
                            sustainability_result['emisi_tillage_ton'],
                            sustainability_result['emisi_transport_ton']
                        ]
                    })
                    
                    fig_emisi = px.bar(emisi_df, x='Sumber', y='Emisi (ton CO₂)', title='Sumber Emisi')
                    st.plotly_chart(fig_emisi, use_container_width=True)
            
            with tab4:
                st.subheader("Analisis Risiko")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Risk Score", f"{risk_result['risk_score']:.1f}%")
                    st.metric("Risk Category", risk_result['risk_category'])
                    st.metric("Production Penalty", format_persen(risk_result['penalty_persen']))
                
                with col2:
                    st.metric("Prob. Banjir", format_persen(risk_result['p_banjir']))
                    st.metric("Prob. Kekeringan", format_persen(risk_result['p_kekeringan']))
                    st.metric("Prob. Hama", format_persen(risk_result['p_hama']))
                
                st.info(risk_result['detail'])
            
            with tab5:
                st.subheader("Advanced Analytics")
                
                # Summary table
                summary_data = {
                    'Metric': [
                        'Produksi Total (ton)',
                        'Produksi per ha (ton/ha)',
                        'Revenue (Rp)',
                        'Total Cost (Rp)',
                        'Profit (Rp)',
                        'ROI (%)',
                        'Profit Margin (%)',
                        'Break-even Yield (ton/ha)',
                        'Carbon Intensity (kg CO₂/ton)',
                        'Water Footprint (m³/kg)',
                        'Sustainability Index',
                        'Risk Score (%)',
                    ],
                    'Value': [
                        f"{prod_final:.2f}",
                        f"{produksi_per_ha:.2f}",
                        f"{revenue_final:,.0f}",
                        f"{total_cost:,.0f}",
                        f"{metrik['profit']:,.0f}",
                        f"{metrik['roi']:.2f}",
                        f"{metrik['profit_margin']:.2f}",
                        f"{metrik['breakeven_yield_ha']:.2f}",
                        f"{metrik['carbon_intensity_kg']:.1f}",
                        f"{sustainability_result['water_per_kg']:.2f}",
                        f"{metrik['sustainability_index']:.1f}",
                        f"{risk_result['risk_score']:.1f}",
                    ]
                }
                
                df_summary = pd.DataFrame(summary_data)
                st.dataframe(df_summary, use_container_width=True, hide_index=True)
                
                # Download buttons
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    csv = df_summary.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        "📥 Download Summary CSV",
                        csv,
                        "caterya_summary.csv",
                        "text/csv",
                        key='download-csv'
                    )
                
                # We need to transform summary_data from dict of lists to list of dicts for our export functions
                summary_data_list = []
                for i in range(len(summary_data['Metric'])):
                    summary_data_list.append({
                        'Metric': summary_data['Metric'][i],
                        'Value': summary_data['Value'][i]
                    })

                # Prepare data for detailed reports
                detailed_data = {
                    'summary': summary_data_list, # Need to use a list format for PDF/Excel logic
                    'costs': cost_df.to_dict('records'),
                    'sustainability': [
                        {'Metric': 'Carbon Intensity (ton CO₂/ton)', 'Value': f"{sustainability_result['emisi_per_ton_produk']:.3f}"},
                        {'Metric': 'Total Emisi (ton CO₂e)', 'Value': f"{sustainability_result['emisi_total_ton']:.1f}"},
                        {'Metric': 'Water Footprint (m³/kg)', 'Value': f"{sustainability_result['water_per_kg']:.2f}"},
                        {'Metric': 'Sustainability Index', 'Value': f"{metrik['sustainability_index']:.1f}"}
                    ]
                }

                with col2:
                    excel_data = generate_excel_report(detailed_data)
                    st.download_button(
                        "📊 Download Excel Report",
                        excel_data,
                        "agriculture_report.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key='download-excel'
                    )
                
                with col3:
                    pdf_data = generate_pdf_report(detailed_data)
                    st.download_button(
                        "📄 Download PDF Report",
                        pdf_data,
                        "agriculture_report.pdf",
                        "application/pdf",
                        key='download-pdf'
                    )

if __name__ == "__main__":
    main()
