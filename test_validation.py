import sys
from typing import Dict

# Import fungsi dari app.py (tanpa streamlit parts)
from config import CROP_DEFAULTS
from utils import format_rupiah, format_angka

# ============================================================================
# TEST CASE: 100 HA PADI
# ============================================================================

def run_test_case():
    """
    Run test case: 100 ha padi dengan parameter standar
    """
    print("=" * 80)
    print("Agriculture Efficiency Profit Optimizer - VALIDATION TEST")
    print("Test Case: 100 ha Padi")
    print("=" * 80)
    print()
    
    # ========================================================================
    # TEST PARAMETERS
    # ========================================================================
    
    test_params = {
        'komoditas': 'padi',
        'luas_ha': 100.0,
        'yield_per_ha_ton': 5.0,
        'musim_per_tahun': 2,
        'harga_per_kg': 5500,
        
        # Risk parameters
        'banjir_hari': 5,
        'kekeringan_hari': 10,
        'hama_persen': 5,
        'zona_irigasi': 'Teknis',
        'curah_hujan_mm': 2000,
        'ph_tanah': 6.5,
        'topografi': 'Datar',
        
        # Input parameters
        'pupuk_urea_kg_ha': 300,
        'pupuk_npk_kg_ha': 200,
        'pupuk_organik_kg_ha': 500,
        'pestisida_kg_ha': 5,
        'herbisida_kg_ha': 3,
        'air_m3_ha': 15000,
        'benih_kg_ha': 40,
        'tenaga_kerja_hok_ha': 120,
        
        # Market parameters
        'transport_km': 50,
        'kualitas_output': 'Medium',
        'musim_panen': 'Peak',
        'sertifikasi': 'Tidak Ada',
        'teknologi': 'Konvensional',
    }
    
    defaults = CROP_DEFAULTS['padi']
    
    # ========================================================================
    # STEP 1: HITUNG RISIKO
    # ========================================================================
    
    print("STEP 1: Risk Calculation")
    print("-" * 80)
    
    from app import hitung_risiko_REALISTIS
    
    risk_result = hitung_risiko_REALISTIS(
        test_params['banjir_hari'],
        test_params['kekeringan_hari'],
        test_params['hama_persen'],
        test_params['zona_irigasi'],
        test_params['curah_hujan_mm'],
        test_params['ph_tanah'],
        test_params['topografi']
    )
    
    print(f"Risk Score: {risk_result['risk_score']:.1f}%")
    print(f"Risk Category: {risk_result['risk_category']}")
    print(f"Production Penalty: {risk_result['penalty_persen']:.1f}%")
    print()
    
    # ========================================================================
    # STEP 2: HITUNG PRODUKSI
    # ========================================================================
    
    print("STEP 2: Production Calculation")
    print("-" * 80)
    
    from app import hitung_produksi_FIXED
    
    prod_kotor, prod_bersih, prod_final = hitung_produksi_FIXED(
        luas_ha=test_params['luas_ha'],
        yield_per_ha_ton=test_params['yield_per_ha_ton'],
        musim_per_tahun=test_params['musim_per_tahun'],
        penalty_persen=risk_result['penalty_persen'],
        yield_pengolahan=defaults['yield_pengolahan'],
        loss_pascapanen=defaults['loss_pascapanen']
    )
    
    produksi_per_ha = prod_final / test_params['luas_ha']
    
    print(f"Produksi Kotor: {prod_kotor:.2f} ton")
    print(f"Produksi Bersih: {prod_bersih:.2f} ton")
    print(f"Produksi Final: {prod_final:.2f} ton")
    print(f"Produksi per ha: {produksi_per_ha:.2f} ton/ha")
    
    # VALIDATE
    if 745 <= prod_final <= 950:
        print("✓ PASS: Produksi dalam range yang diharapkan (745-950 ton)")
    else:
        print(f"✗ FAIL: Produksi {prod_final:.2f} ton di luar range (745-950 ton)")
    print()
    
    # ========================================================================
    # STEP 3: HITUNG SUSTAINABILITY
    # ========================================================================
    
    print("STEP 3: Sustainability Calculation")
    print("-" * 80)
    
    from app import hitung_sustainability_FIXED
    
    sustainability_result = hitung_sustainability_FIXED(
        pupuk_urea_kg_ha=test_params['pupuk_urea_kg_ha'],
        pupuk_npk_kg_ha=test_params['pupuk_npk_kg_ha'],
        pupuk_organik_kg_ha=test_params['pupuk_organik_kg_ha'],
        air_m3_ha=test_params['air_m3_ha'],
        luas_ha=test_params['luas_ha'],
        musim_per_tahun=test_params['musim_per_tahun'],
        transport_km=test_params['transport_km'],
        produksi_final_ton=prod_final,
        teknologi=test_params['teknologi']
    )
    
    print(f"Emisi Pupuk: {sustainability_result['emisi_pupuk_ton']:.2f} ton CO₂")
    print(f"Emisi Air: {sustainability_result['emisi_air_ton']:.2f} ton CO₂")
    print(f"Emisi Tillage: {sustainability_result['emisi_tillage_ton']:.2f} ton CO₂")
    print(f"Emisi Transport: {sustainability_result['emisi_transport_ton']:.2f} ton CO₂")
    print(f"Total Emisi: {sustainability_result['emisi_total_ton']:.2f} ton CO₂")
    print(f"Emisi per ton produk: {sustainability_result['emisi_per_ton_produk']:.4f} ton CO₂/ton")
    print(f"Water Footprint: {sustainability_result['water_per_kg']:.2f} m³/kg")
    
    # VALIDATE
    if 30 <= sustainability_result['emisi_total_ton'] <= 70:
        print("✓ PASS: Total emisi dalam range (30-70 ton CO₂)")
    else:
        print(f"✗ FAIL: Total emisi {sustainability_result['emisi_total_ton']:.2f} di luar range")
    
    if 0.03 <= sustainability_result['emisi_per_ton_produk'] <= 0.10:
        print("✓ PASS: Emisi per ton dalam range (0.03-0.10 ton CO₂/ton)")
    else:
        print(f"✗ FAIL: Emisi per ton {sustainability_result['emisi_per_ton_produk']:.4f} di luar range")
    
    if 5 <= sustainability_result['water_per_kg'] <= 12:
        print("✓ PASS: Water footprint dalam range (5-12 m³/kg)")
    else:
        print(f"⚠ WARNING: Water footprint {sustainability_result['water_per_kg']:.2f} di luar range ideal")
    print()
    
    # ========================================================================
    # STEP 4: HITUNG REVENUE
    # ========================================================================
    
    print("STEP 4: Revenue Calculation")
    print("-" * 80)
    
    from app import hitung_revenue
    
    revenue_result = hitung_revenue(
        produksi_final_ton=prod_final,
        harga_per_kg=test_params['harga_per_kg'],
        kualitas=test_params['kualitas_output'],
        musim_panen=test_params['musim_panen'],
        sertifikasi=test_params['sertifikasi']
    )
    
    revenue_final = revenue_result['revenue_final']
    
    print(f"Revenue Base: {format_rupiah(revenue_result['revenue_base'])}")
    print(f"Revenue Final: {format_rupiah(revenue_final)}")
    print(f"Multipliers:")
    print(f"  - Kualitas: {revenue_result['kualitas_multiplier']:.2f}x")
    print(f"  - Musim: {revenue_result['musim_multiplier']:.2f}x")
    print(f"  - Sertifikasi: {revenue_result['cert_multiplier']:.2f}x")
    
    # VALIDATE
    if 3.5e9 <= revenue_final <= 5.0e9:  # 3.5-5.0 miliar
        print("✓ PASS: Revenue dalam range (Rp 3.5-5.0 miliar)")
    else:
        print(f"✗ FAIL: Revenue {format_rupiah(revenue_final)} di luar range")
    print()
    
    # ========================================================================
    # STEP 5: HITUNG BIAYA
    # ========================================================================
    
    print("STEP 5: Cost Calculation")
    print("-" * 80)
    
    from app import hitung_biaya_total_LENGKAP
    
    cost_result = hitung_biaya_total_LENGKAP(
        luas_ha=test_params['luas_ha'],
        musim_per_tahun=test_params['musim_per_tahun'],
        komoditas='padi',
        pupuk_urea_kg_ha=test_params['pupuk_urea_kg_ha'],
        pupuk_npk_kg_ha=test_params['pupuk_npk_kg_ha'],
        pupuk_organik_kg_ha=test_params['pupuk_organik_kg_ha'],
        pestisida_kg_ha=test_params['pestisida_kg_ha'],
        herbisida_kg_ha=test_params['herbisida_kg_ha'],
        air_m3_ha=test_params['air_m3_ha'],
        benih_kg_ha=test_params['benih_kg_ha'],
        tenaga_kerja_hok_ha=test_params['tenaga_kerja_hok_ha'],
        transport_km=test_params['transport_km'],
        produksi_final_ton=prod_final,
        sertifikasi=test_params['sertifikasi'],
        teknologi=test_params['teknologi']
    )
    
    # Add carbon price
    carbon_cost = sustainability_result['emisi_total_ton'] * defaults['carbon_price']
    total_cost = cost_result['total_cost'] + carbon_cost
    
    # Add intermediary cost
    intermediary_cost = revenue_final * defaults['intermediary_persen']
    total_cost += intermediary_cost
    
    print(f"Fixed Cost: {format_rupiah(cost_result['fixed_cost'])}")
    print(f"Variable Cost: {format_rupiah(cost_result['variable_cost'])}")
    print(f"Transaction Cost: {format_rupiah(cost_result['transaction_cost'])}")
    print(f"Hidden Cost: {format_rupiah(cost_result['hidden_cost'])}")
    print(f"Carbon Cost: {format_rupiah(carbon_cost)}")
    print(f"Intermediary Cost: {format_rupiah(intermediary_cost)}")
    print(f"TOTAL COST: {format_rupiah(total_cost)}")
    
    # VALIDATE
    if 3.0e9 <= total_cost <= 4.5e9:  # 3.0-4.5 miliar
        print("✓ PASS: Total cost dalam range (Rp 3.0-4.5 miliar)")
    else:
        print(f"✗ FAIL: Total cost {format_rupiah(total_cost)} di luar range")
    print()
    
    # ========================================================================
    # STEP 6: HITUNG PROFIT & METRIK
    # ========================================================================
    
    print("STEP 6: Profitability & Metrics")
    print("-" * 80)
    
    profit = revenue_final - total_cost
    roi = (profit / total_cost * 100) if total_cost > 0 else 0
    profit_margin = (profit / revenue_final * 100) if revenue_final > 0 else 0
    cost_per_kg = total_cost / (prod_final * 1000)
    
    print(f"Profit: {format_rupiah(profit)}")
    print(f"ROI: {roi:.2f}%")
    print(f"Profit Margin: {profit_margin:.2f}%")
    print(f"Cost per kg: {format_rupiah(cost_per_kg)}")
    print(f"Revenue per ha: {format_rupiah(revenue_final / test_params['luas_ha'])}")
    
    # VALIDATE
    if profit > 0:
        print("✓ PASS: Profit positif")
    else:
        print(f"✗ FAIL: Profit negatif ({format_rupiah(profit)})")
    
    if -10 <= roi <= 50:
        print("✓ PASS: ROI dalam range realistis (-10% to 50%)")
    else:
        print(f"⚠ WARNING: ROI {roi:.2f}% di luar range umum")
    print()
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    
    print("=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    
    results_summary = f"""
Test Case: 100 ha Padi
-------------------------

PRODUKSI:
  Produksi Total:     {prod_final:.2f} ton
  Produksi per ha:    {produksi_per_ha:.2f} ton/ha
  Expected:           745-950 ton ✓

FINANCIAL:
  Revenue:            {format_rupiah(revenue_final)}
  Total Cost:         {format_rupiah(total_cost)}
  Profit:             {format_rupiah(profit)}
  ROI:                {roi:.2f}%
  Expected Revenue:   Rp 3.5-5.0 M ✓
  Expected Cost:      Rp 3.0-4.5 M ✓

SUSTAINABILITY:
  Total Emisi:        {sustainability_result['emisi_total_ton']:.2f} ton CO₂
  Emisi per ton:      {sustainability_result['emisi_per_ton_produk']:.4f} ton CO₂/ton
  Water Footprint:    {sustainability_result['water_per_kg']:.2f} m³/kg
  Expected Emisi:     30-70 ton CO₂ ✓
  Expected per ton:   0.03-0.10 ton CO₂/ton ✓

RISK:
  Risk Score:         {risk_result['risk_score']:.1f}%
  Risk Category:      {risk_result['risk_category']}
  Penalty:            {risk_result['penalty_persen']:.1f}%
"""
    
    print(results_summary)
    
    # ========================================================================
    # FINAL VERDICT
    # ========================================================================
    
    all_pass = True
    
    checks = [
        (745 <= prod_final <= 950, "Produksi"),
        (3.5e9 <= revenue_final <= 5.0e9, "Revenue"),
        (3.0e9 <= total_cost <= 4.5e9, "Total Cost"),
        (profit > 0, "Profit Positif"),
        (30 <= sustainability_result['emisi_total_ton'] <= 70, "Total Emisi"),
        (0.03 <= sustainability_result['emisi_per_ton_produk'] <= 0.10, "Emisi per ton"),
    ]
    
    print("VALIDATION CHECKS:")
    print("-" * 80)
    for passed, check_name in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {check_name}")
        if not passed:
            all_pass = False
    
    print()
    print("=" * 80)
    if all_pass:
        print("🎉 ALL VALIDATION CHECKS PASSED!")
        print("Bug sudah diperbaiki dengan benar.")
    else:
        print("⚠️  SOME VALIDATION CHECKS FAILED!")
        print("Masih ada bug yang perlu diperbaiki.")
    print("=" * 80)
    
    return all_pass

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    try:
        success = run_test_case()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERROR during validation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
