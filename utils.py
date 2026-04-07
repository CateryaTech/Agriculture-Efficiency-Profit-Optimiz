import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from config import VALIDATION_THRESHOLDS, CROP_DEFAULTS

# ============================================================================
# KONVERSI SATUAN
# ============================================================================

def ton_ke_kg(ton: float) -> float:
    """Konversi ton ke kilogram"""
    return ton * 1000

def kg_ke_ton(kg: float) -> float:
    """Konversi kilogram ke ton"""
    return kg / 1000

def ha_ke_m2(ha: float) -> float:
    """Konversi hektar ke meter persegi"""
    return ha * 10000

def m2_ke_ha(m2: float) -> float:
    """Konversi meter persegi ke hektar"""
    return m2 / 10000

# ============================================================================
# FORMAT OUTPUT
# ============================================================================

def format_rupiah(angka: float) -> str:
    """Format angka menjadi format Rupiah"""
    if angka >= 1_000_000_000:  # Miliar
        return f"Rp {angka/1_000_000_000:,.2f} M"
    elif angka >= 1_000_000:  # Juta
        return f"Rp {angka/1_000_000:,.2f} Jt"
    else:
        return f"Rp {angka:,.0f}"

def format_angka(angka: float, satuan: str = "", desimal: int = 2) -> str:
    """Format angka dengan satuan"""
    if desimal == 0:
        return f"{angka:,.0f} {satuan}".strip()
    else:
        return f"{angka:,.{desimal}f} {satuan}".strip()

def format_persen(angka: float, desimal: int = 1) -> str:
    """Format angka menjadi persentase"""
    return f"{angka:.{desimal}f}%"

# ============================================================================
# VALIDASI INPUT
# ============================================================================

def validasi_input_luas(luas: float) -> Tuple[bool, str]:
    """Validasi input luas lahan"""
    if luas <= 0:
        return False, "❌ Luas lahan harus lebih dari 0"
    if luas > 10000:
        return False, "⚠️ Luas lahan sangat besar (>10,000 ha). Pastikan input benar."
    return True, "✓ Valid"

def validasi_input_yield(yield_val: float, komoditas: str) -> Tuple[bool, str]:
    """Validasi input yield per hektar"""
    thresholds = VALIDATION_THRESHOLDS.get(komoditas, {})
    y_min = thresholds.get('yield_min', 0)
    y_max = thresholds.get('yield_max', 100)
    
    if yield_val <= 0:
        return False, "❌ Yield harus lebih dari 0"
    if yield_val < y_min:
        return False, f"⚠️ Yield terlalu rendah (<{y_min} ton/ha)"
    if yield_val > y_max:
        return False, f"⚠️ Yield terlalu tinggi (>{y_max} ton/ha)"
    return True, "✓ Valid"

def validasi_input_harga(harga: float) -> Tuple[bool, str]:
    """Validasi input harga"""
    if harga <= 0:
        return False, "❌ Harga harus lebih dari 0"
    if harga < 100:
        return False, "⚠️ Harga terlalu rendah (<Rp 100/kg)"
    if harga > 1_000_000:
        return False, "⚠️ Harga sangat tinggi (>Rp 1 juta/kg)"
    return True, "✓ Valid"

def validasi_input_pupuk(pupuk_kg_ha: float) -> Tuple[bool, str]:
    """Validasi input pupuk per hektar"""
    if pupuk_kg_ha < 0:
        return False, "❌ Jumlah pupuk tidak boleh negatif"
    if pupuk_kg_ha > 2000:
        return False, "⚠️ Jumlah pupuk sangat tinggi (>2000 kg/ha)"
    return True, "✓ Valid"

def validasi_input_air(air_m3_ha: float) -> Tuple[bool, str]:
    """Validasi input air per hektar"""
    if air_m3_ha < 0:
        return False, "❌ Jumlah air tidak boleh negatif"
    if air_m3_ha > 30000:
        return False, "⚠️ Jumlah air sangat tinggi (>30,000 m³/ha)"
    return True, "✓ Valid"

# ============================================================================
# VALIDASI OUTPUT
# ============================================================================

def validasi_output(
    komoditas: str,
    produksi_ton: float,
    produksi_per_ha: float,
    revenue: float,
    total_cost: float,
    emisi_total_ton: float,
    emisi_per_ton: float,
    water_per_kg: float,
    roi: float,
    luas_lahan: float
) -> List[str]:
    """
    Validasi output untuk mendeteksi anomali
    
    Returns:
        List of warning messages (empty if all valid)
    """
    warnings = []
    thresholds = VALIDATION_THRESHOLDS.get(komoditas, {})
    
    # Check 1: Produksi per ha
    y_min = thresholds.get('yield_min', 0)
    y_max = thresholds.get('yield_max', 100)
    if produksi_per_ha < y_min:
        warnings.append(f"⚠️ Produksi per ha terlalu rendah: {produksi_per_ha:.2f} ton/ha (normal: {y_min}-{y_max})")
    if produksi_per_ha > y_max:
        warnings.append(f"⚠️ Produksi per ha terlalu tinggi: {produksi_per_ha:.2f} ton/ha (normal: {y_min}-{y_max})")
    
    # Check 2: Revenue magnitude
    expected_min_revenue = luas_lahan * y_min * 1000 * 1000  # Minimal Rp 1000/kg
    if revenue < expected_min_revenue:
        warnings.append(f"⚠️ Revenue terlalu kecil: {format_rupiah(revenue)} (expected >{format_rupiah(expected_min_revenue)})")
    
    # Check 3: Cost-revenue ratio
    if total_cost > 0:
        cost_ratio = total_cost / revenue if revenue > 0 else 999
        if cost_ratio > 1.5:
            warnings.append(f"⚠️ Biaya terlalu tinggi ({cost_ratio*100:.0f}% dari revenue)")
        if cost_ratio < 0.3:
            warnings.append(f"⚠️ Biaya terlalu rendah ({cost_ratio*100:.0f}% dari revenue) - cek kelengkapan biaya")
    
    # Check 4: Emisi intensity
    e_min = thresholds.get('emisi_per_ton_min', 0)
    e_max = thresholds.get('emisi_per_ton_max', 1)
    if emisi_per_ton < e_min:
        warnings.append(f"⚠️ Emisi per ton terlalu rendah: {emisi_per_ton:.3f} ton CO₂/ton (normal: {e_min}-{e_max})")
    if emisi_per_ton > e_max:
        warnings.append(f"⚠️ Emisi per ton terlalu tinggi: {emisi_per_ton:.3f} ton CO₂/ton (normal: {e_min}-{e_max})")
    
    # Check 5: Water footprint
    w_min = thresholds.get('water_per_kg_min', 0)
    w_max = thresholds.get('water_per_kg_max', 100)
    if water_per_kg < w_min:
        warnings.append(f"⚠️ Water footprint terlalu rendah: {water_per_kg:.2f} m³/kg (normal: {w_min}-{w_max})")
    if water_per_kg > w_max:
        warnings.append(f"⚠️ Water footprint terlalu tinggi: {water_per_kg:.2f} m³/kg (normal: {w_min}-{w_max})")
    
    # Check 6: ROI
    roi_min = thresholds.get('roi_min', -100)
    roi_max = thresholds.get('roi_max', 500)
    if roi < roi_min:
        warnings.append(f"⚠️ ROI sangat rendah: {roi:.1f}% (kerugian besar)")
    if roi > roi_max:
        warnings.append(f"⚠️ ROI sangat tinggi: {roi:.1f}% (cek perhitungan)")
    
    # Check 7: Total production sanity
    if produksi_ton > luas_lahan * 30:  # Maksimal 30 ton/ha sangat ekstrem
        warnings.append(f"⚠️ Total produksi tidak realistis: {produksi_ton:.1f} ton dari {luas_lahan:.1f} ha")
    
    return warnings

# ============================================================================
# PERHITUNGAN STATISTIK
# ============================================================================

def hitung_statistik_deskriptif(data: List[float]) -> Dict:
    """Hitung statistik deskriptif dari data"""
    arr = np.array(data)
    return {
        'mean': np.mean(arr),
        'median': np.median(arr),
        'std': np.std(arr),
        'min': np.min(arr),
        'max': np.max(arr),
        'q25': np.percentile(arr, 25),
        'q75': np.percentile(arr, 75),
    }

def hitung_koefisien_variasi(data: List[float]) -> float:
    """Hitung coefficient of variation (CV)"""
    arr = np.array(data)
    mean = np.mean(arr)
    std = np.std(arr)
    return (std / mean * 100) if mean != 0 else 0

def hitung_confidence_interval(data: List[float], confidence: float = 0.95) -> Tuple[float, float]:
    """Hitung confidence interval"""
    arr = np.array(data)
    mean = np.mean(arr)
    std = np.std(arr)
    n = len(arr)
    
    from scipy import stats
    ci = stats.t.interval(confidence, n-1, loc=mean, scale=std/np.sqrt(n))
    return ci

# ============================================================================
# NORMALISASI & SCORING
# ============================================================================

def normalisasi_min_max(value: float, min_val: float, max_val: float) -> float:
    """Normalisasi nilai ke range 0-1"""
    if max_val == min_val:
        return 0.5
    return (value - min_val) / (max_val - min_val)

def hitung_sustainability_index(
    emisi_per_ton: float,
    water_per_kg: float,
    land_productivity: float,
    komoditas: str
) -> float:
    """
    Hitung sustainability index (0-100)
    Lower emission & water = better
    Higher land productivity = better
    """
    thresholds = VALIDATION_THRESHOLDS.get(komoditas, {})
    
    # Normalize emission (inverse - lower is better)
    e_min = thresholds.get('emisi_per_ton_min', 0)
    e_max = thresholds.get('emisi_per_ton_max', 1)
    emisi_score = 1 - normalisasi_min_max(emisi_per_ton, e_min, e_max)
    emisi_score = max(0, min(1, emisi_score))
    
    # Normalize water (inverse - lower is better)
    w_min = thresholds.get('water_per_kg_min', 0)
    w_max = thresholds.get('water_per_kg_max', 100)
    water_score = 1 - normalisasi_min_max(water_per_kg, w_min, w_max)
    water_score = max(0, min(1, water_score))
    
    # Normalize land productivity (higher is better)
    y_min = thresholds.get('yield_min', 0)
    y_max = thresholds.get('yield_max', 100)
    land_score = normalisasi_min_max(land_productivity, y_min, y_max)
    land_score = max(0, min(1, land_score))
    
    # Weighted average
    index = (emisi_score * 0.35 + water_score * 0.35 + land_score * 0.30) * 100
    return round(index, 1)

# ============================================================================
# INTERPRETATION HELPERS
# ============================================================================

def interpretasi_roi(roi: float) -> str:
    """Interpretasi nilai ROI"""
    if roi < -20:
        return "🔴 Sangat Buruk (Kerugian Besar)"
    elif roi < 0:
        return "🟠 Buruk (Rugi)"
    elif roi < 10:
        return "🟡 Cukup (ROI Rendah)"
    elif roi < 20:
        return "🟢 Baik"
    elif roi < 40:
        return "🟢 Sangat Baik"
    else:
        return "🟢 Excellent (ROI Tinggi)"

def interpretasi_sustainability(index: float) -> str:
    """Interpretasi sustainability index"""
    if index < 30:
        return "🔴 Tidak Berkelanjutan"
    elif index < 50:
        return "🟠 Kurang Berkelanjutan"
    elif index < 70:
        return "🟡 Cukup Berkelanjutan"
    elif index < 85:
        return "🟢 Berkelanjutan"
    else:
        return "🟢 Sangat Berkelanjutan"

def interpretasi_efisiensi_air(water_per_kg: float, komoditas: str) -> str:
    """Interpretasi efisiensi penggunaan air"""
    thresholds = VALIDATION_THRESHOLDS.get(komoditas, {})
    w_min = thresholds.get('water_per_kg_min', 0)
    w_max = thresholds.get('water_per_kg_max', 100)
    w_mid = (w_min + w_max) / 2
    
    if water_per_kg < w_mid:
        return "🟢 Efisien"
    elif water_per_kg < w_max:
        return "🟡 Cukup Efisien"
    else:
        return "🔴 Tidak Efisien"

def interpretasi_emisi(emisi_per_ton: float, komoditas: str) -> str:
    """Interpretasi intensitas emisi"""
    thresholds = VALIDATION_THRESHOLDS.get(komoditas, {})
    e_min = thresholds.get('emisi_per_ton_min', 0)
    e_max = thresholds.get('emisi_per_ton_max', 1)
    e_mid = (e_min + e_max) / 2
    
    if emisi_per_ton < e_mid:
        return "🟢 Rendah (Baik)"
    elif emisi_per_ton < e_max:
        return "🟡 Sedang"
    else:
        return "🔴 Tinggi (Perlu Perbaikan)"

# ============================================================================
# COMPARISON HELPERS
# ============================================================================

def bandingkan_dengan_benchmark(nilai: float, benchmark: float, satuan: str = "") -> str:
    """Bandingkan nilai dengan benchmark"""
    perbedaan = ((nilai - benchmark) / benchmark * 100) if benchmark != 0 else 0
    
    if abs(perbedaan) < 5:
        return f"≈ Sama dengan benchmark ({format_angka(benchmark, satuan)})"
    elif perbedaan > 0:
        return f"↑ {abs(perbedaan):.1f}% lebih tinggi dari benchmark ({format_angka(benchmark, satuan)})"
    else:
        return f"↓ {abs(perbedaan):.1f}% lebih rendah dari benchmark ({format_angka(benchmark, satuan)})"

# ============================================================================
# ERROR HANDLING
# ============================================================================

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Pembagian aman dengan penanganan division by zero"""
    if denominator == 0 or denominator is None:
        return default
    return numerator / denominator

def safe_percentage(part: float, whole: float) -> float:
    """Hitung persentase dengan aman"""
    if whole == 0 or whole is None:
        return 0.0
    return (part / whole) * 100

# ============================================================================
# DATA EXPORT HELPERS
# ============================================================================

def prepare_export_data(results: Dict) -> pd.DataFrame:
    """Siapkan data untuk export ke CSV/Excel"""
    data = {
        'Metric': [],
        'Value': [],
        'Unit': []
    }
    
    for key, value in results.items():
        data['Metric'].append(key.replace('_', ' ').title())
        if isinstance(value, (int, float)):
            data['Value'].append(value)
            data['Unit'].append('')
        else:
            data['Value'].append(str(value))
            data['Unit'].append('')
    
    return pd.DataFrame(data)

def sanitize_text_for_pdf(text: str) -> str:
    """
    Sanitize text to be compatible with standard FPDF fonts (Latin-1).
    Replaces common problematic characters and removes others.
    """
    if not isinstance(text, str):
        text = str(text)
    
    # Common replacements for agriculture app
    replacements = {
        '₂': '2',
        '¹': '1',
        '²': '2',
        '³': '3',
        '⁴': '4',
        '⁵': '5',
        '⁶': '6',
        '⁷': '7',
        '⁸': '8',
        '⁹': '9',
        '⁰': '0',
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    # Fallback: encode to latin-1 and ignore what can't be encoded
    return text.encode('latin-1', 'replace').decode('latin-1').replace('?', '')

def generate_excel_report(all_data: Dict) -> bytes:
    """
    Generates an Excel report from analysis results.
    all_data should contain: summary_data, cost_data, sustainability_data, risk_data
    """
    import io
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        # 1. Summary Sheet
        if 'summary' in all_data:
            df_summary = pd.DataFrame(all_data['summary'])
            df_summary.to_excel(writer, sheet_name='Ringkasan Analisa', index=False)
            
            # Formatting
            workbook = writer.book
            worksheet = writer.sheets['Ringkasan Analisa']
            header_format = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1})
            for col_num, value in enumerate(df_summary.columns.values):
                worksheet.write(0, col_num, value, header_format)
                worksheet.set_column(col_num, col_num, 25)

        # 2. Cost Breakdown Sheet
        if 'costs' in all_data:
            df_costs = pd.DataFrame(all_data['costs'])
            df_costs.to_excel(writer, sheet_name='Breakdown Biaya', index=False)
            worksheet = writer.sheets['Breakdown Biaya']
            for col_num, value in enumerate(df_costs.columns.values):
                worksheet.set_column(col_num, col_num, 20)

        # 3. Sustainability Sheet
        if 'sustainability' in all_data:
            df_sust = pd.DataFrame(all_data['sustainability'])
            df_sust.to_excel(writer, sheet_name='Sustainability', index=False)
            worksheet = writer.sheets['Sustainability']
            for col_num, value in enumerate(df_sust.columns.values):
                worksheet.set_column(col_num, col_num, 25)

    return output.getvalue()

def generate_pdf_report(all_data: Dict) -> bytes:
    """
    Generates a PDF report from analysis results using fpdf2.
    """
    from fpdf import FPDF
    
    class PDF(FPDF):
        def header(self):
            self.set_font('helvetica', 'B', 15)
            self.cell(0, 10, 'Agriculture Efficiency Profit Optimizer Report', border=True, ln=1, align='C')
            self.ln(5)

        def footer(self):
            self.set_y(-15)
            self.set_font('helvetica', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("helvetica", size=12)

    # 1. Summary Section
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "1. Ringkasan Analisa", ln=True)
    pdf.set_font("helvetica", size=10)
    
    if 'summary' in all_data:
        for row in all_data['summary']:
            pdf.cell(80, 8, sanitize_text_for_pdf(row['Metric']), border=1)
            pdf.cell(0, 8, sanitize_text_for_pdf(row['Value']), border=1, ln=True)
    pdf.ln(5)

    # 2. Cost Breakdown
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "2. Breakdown Biaya", ln=True)
    pdf.set_font("helvetica", size=10)
    
    if 'costs' in all_data:
        for row in all_data['costs']:
            pdf.cell(80, 8, sanitize_text_for_pdf(row.get('Kategori', 'N/A')), border=1)
            pdf.cell(0, 8, sanitize_text_for_pdf(row.get('Jumlah (Rp)', '0')), border=1, ln=True)
    pdf.ln(5)

    # 3. Sustainability
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "3. Sustainability", ln=True)
    pdf.set_font("helvetica", size=10)
    
    if 'sustainability' in all_data:
        for row in all_data['sustainability']:
            pdf.cell(80, 8, sanitize_text_for_pdf(row.get('Metric', 'N/A')), border=1)
            pdf.cell(0, 8, sanitize_text_for_pdf(row.get('Value', '0')), border=1, ln=True)

    return bytes(pdf.output())

# ============================================================================
# UI HELPERS
# ============================================================================

def tampilkan_metrik(label: str, nilai: float, satuan: str = "", delta: Optional[float] = None):
    """Tampilkan metrik dengan format yang konsisten"""
    if delta is not None:
        print(f"{label}: {nilai:,.2f} {satuan} (Δ {delta:+.2f} {satuan})")
    else:
        print(f"{label}: {nilai:,.2f} {satuan}")

def create_color_scale(value: float, min_val: float, max_val: float, good_is_low: bool = False) -> str:
    """Create color based on value position in range"""
    normalized = normalisasi_min_max(value, min_val, max_val)
    
    if good_is_low:
        normalized = 1 - normalized
    
    if normalized < 0.33:
        return '#EF5350'  # Red
    elif normalized < 0.67:
        return '#FFA726'  # Orange
    else:
        return '#66BB6A'  # Green
