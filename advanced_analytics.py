"""
Agriculture Efficiency Profit Optimizer - Advanced Analytics Module
Sensitivity analysis, Monte Carlo simulation, Optimization scenarios, Comparative analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from scipy import stats
import plotly.graph_objects as go
import plotly.express as px

# ============================================================================
# SENSITIVITY ANALYSIS
# ============================================================================

def sensitivity_analysis(
    base_params: Dict,
    variables_to_test: List[str],
    calc_function,
    variation_persen: float = 20.0
) -> pd.DataFrame:
    """
    Analisis sensitivitas untuk variabel tertentu
    
    Args:
        base_params: Dictionary parameter dasar
        variables_to_test: List variabel yang akan diuji
        calc_function: Fungsi kalkulasi utama
        variation_persen: Variasi % dari nilai base
    
    Returns:
        DataFrame hasil sensitivitas
    """
    results = []
    
    for var in variables_to_test:
        if var not in base_params:
            continue
        
        base_value = base_params[var]
        
        # Test -20%, -10%, 0%, +10%, +20%
        variations = [-variation_persen, -variation_persen/2, 0, variation_persen/2, variation_persen]
        
        for var_pct in variations:
            test_params = base_params.copy()
            test_params[var] = base_value * (1 + var_pct/100)
            
            # Run calculation
            result = calc_function(**test_params)
            
            results.append({
                'variable': var,
                'variation_pct': var_pct,
                'value': test_params[var],
                'profit': result.get('profit', 0),
                'roi': result.get('roi', 0),
                'sustainability_index': result.get('sustainability_index', 0),
                'risk_score': result.get('risk_score', 0),
            })
    
    return pd.DataFrame(results)

def plot_sensitivity_tornado(sensitivity_df: pd.DataFrame, metric: str = 'profit') -> go.Figure:
    """
    Create tornado chart untuk sensitivity analysis
    """
    # Get base value (variation_pct = 0)
    base_df = sensitivity_df[sensitivity_df['variation_pct'] == 0]
    base_value = base_df[metric].mean()
    
    # Calculate ranges for each variable
    ranges = []
    for var in sensitivity_df['variable'].unique():
        var_df = sensitivity_df[sensitivity_df['variable'] == var]
        min_val = var_df[metric].min()
        max_val = var_df[metric].max()
        range_val = max_val - min_val
        
        ranges.append({
            'variable': var,
            'min': min_val,
            'max': max_val,
            'range': range_val,
            'base': base_value
        })
    
    ranges_df = pd.DataFrame(ranges).sort_values('range', ascending=True)
    
    fig = go.Figure()
    
    for idx, row in ranges_df.iterrows():
        fig.add_trace(go.Bar(
            name=row['variable'],
            y=[row['variable']],
            x=[row['max'] - row['base']],
            orientation='h',
            base=row['base'],
            marker_color='green'
        ))
        
        fig.add_trace(go.Bar(
            name=row['variable'],
            y=[row['variable']],
            x=[row['base'] - row['min']],
            orientation='h',
            base=row['min'],
            marker_color='red',
            showlegend=False
        ))
    
    fig.update_layout(
        title=f'Tornado Chart - Sensitivity Analysis ({metric})',
        xaxis_title=metric.title(),
        yaxis_title='Variable',
        barmode='overlay',
        showlegend=False
    )
    
    return fig

# ============================================================================
# MONTE CARLO SIMULATION
# ============================================================================

def monte_carlo_simulation(
    base_params: Dict,
    uncertain_vars: Dict[str, Dict],  # {var: {'dist': 'normal', 'mean': X, 'std': Y}}
    calc_function,
    n_simulations: int = 1000,
    random_seed: int = 42
) -> pd.DataFrame:
    """
    Monte Carlo simulation untuk quantify uncertainty
    
    Args:
        base_params: Dictionary parameter dasar
        uncertain_vars: Dictionary variabel uncertain dengan distribusi
        calc_function: Fungsi kalkulasi utama
        n_simulations: Jumlah simulasi
        random_seed: Random seed untuk reproducibility
    
    Returns:
        DataFrame hasil simulasi
    """
    np.random.seed(random_seed)
    
    results = []
    
    for i in range(n_simulations):
        sim_params = base_params.copy()
        
        # Sample dari distribusi
        for var, dist_params in uncertain_vars.items():
            if var not in base_params:
                continue
            
            dist_type = dist_params.get('dist', 'normal')
            
            if dist_type == 'normal':
                mean = dist_params.get('mean', base_params[var])
                std = dist_params.get('std', mean * 0.1)  # Default 10% std
                sim_params[var] = max(0, np.random.normal(mean, std))
            
            elif dist_type == 'uniform':
                low = dist_params.get('low', base_params[var] * 0.8)
                high = dist_params.get('high', base_params[var] * 1.2)
                sim_params[var] = np.random.uniform(low, high)
            
            elif dist_type == 'triangular':
                low = dist_params.get('low', base_params[var] * 0.8)
                mode = dist_params.get('mode', base_params[var])
                high = dist_params.get('high', base_params[var] * 1.2)
                sim_params[var] = np.random.triangular(low, mode, high)
        
        # Run calculation
        try:
            result = calc_function(**sim_params)
            result['simulation_id'] = i
            results.append(result)
        except Exception as e:
            print(f"Error in simulation {i}: {e}")
            continue
    
    return pd.DataFrame(results)

def analyze_monte_carlo_results(mc_df: pd.DataFrame) -> Dict:
    """
    Analisis statistik hasil Monte Carlo
    """
    metrics = ['profit', 'roi', 'sustainability_index']
    analysis = {}
    
    for metric in metrics:
        if metric not in mc_df.columns:
            continue
        
        data = mc_df[metric].dropna()
        
        analysis[metric] = {
            'mean': data.mean(),
            'median': data.median(),
            'std': data.std(),
            'min': data.min(),
            'max': data.max(),
            'p5': data.quantile(0.05),
            'p25': data.quantile(0.25),
            'p75': data.quantile(0.75),
            'p95': data.quantile(0.95),
            'cv': (data.std() / data.mean() * 100) if data.mean() != 0 else 0,
        }
    
    return analysis

def plot_monte_carlo_distribution(mc_df: pd.DataFrame, metric: str = 'profit') -> go.Figure:
    """
    Plot distribusi hasil Monte Carlo
    """
    if metric not in mc_df.columns:
        return go.Figure()
    
    data = mc_df[metric].dropna()
    
    fig = go.Figure()
    
    # Histogram
    fig.add_trace(go.Histogram(
        x=data,
        name='Distribution',
        nbinsx=50,
        marker_color='lightblue'
    ))
    
    # Add vertical lines for percentiles
    p5 = data.quantile(0.05)
    p50 = data.quantile(0.50)
    p95 = data.quantile(0.95)
    
    fig.add_vline(x=p5, line_dash="dash", line_color="red", annotation_text="P5")
    fig.add_vline(x=p50, line_dash="dash", line_color="green", annotation_text="Median")
    fig.add_vline(x=p95, line_dash="dash", line_color="red", annotation_text="P95")
    
    fig.update_layout(
        title=f'Monte Carlo Distribution - {metric.title()}',
        xaxis_title=metric.title(),
        yaxis_title='Frequency',
        showlegend=False
    )
    
    return fig

# ============================================================================
# OPTIMIZATION SCENARIOS
# ============================================================================

def generate_optimization_scenarios(
    base_params: Dict,
    komoditas: str
) -> List[Dict]:
    """
    Generate skenario optimasi untuk comparison
    
    Returns:
        List of scenario dictionaries
    """
    scenarios = []
    
    # Scenario 1: Status Quo (Base)
    scenarios.append({
        'name': 'Status Quo',
        'description': 'Kondisi saat ini tanpa perubahan',
        'params': base_params.copy(),
        'color': '#808080'
    })
    
    # Scenario 2: Intensifikasi (Increase input)
    intensif_params = base_params.copy()
    intensif_params['pupuk_urea_kg_ha'] *= 1.2
    intensif_params['pupuk_npk_kg_ha'] *= 1.2
    intensif_params['pestisida_kg_ha'] *= 1.3
    intensif_params['air_m3_ha'] *= 1.1
    scenarios.append({
        'name': 'Intensifikasi',
        'description': 'Tingkatkan input 10-30%',
        'params': intensif_params,
        'color': '#FF6B6B'
    })
    
    # Scenario 3: Organik
    organik_params = base_params.copy()
    organik_params['pupuk_urea_kg_ha'] = 0
    organik_params['pupuk_npk_kg_ha'] = 0
    organik_params['pupuk_organik_kg_ha'] *= 3
    organik_params['pestisida_kg_ha'] = 0
    organik_params['teknologi'] = 'Organik'
    organik_params['sertifikasi'] = 'Organik'
    scenarios.append({
        'name': 'Organik',
        'description': 'Full organik, zero kimia',
        'params': organik_params,
        'color': '#4ECDC4'
    })
    
    # Scenario 4: SRI (System of Rice Intensification) - jika padi
    if komoditas == 'padi':
        sri_params = base_params.copy()
        sri_params['pupuk_urea_kg_ha'] *= 0.7
        sri_params['pupuk_npk_kg_ha'] *= 0.7
        sri_params['air_m3_ha'] *= 0.5  # SRI hemat air
        sri_params['teknologi'] = 'SRI'
        scenarios.append({
            'name': 'SRI',
            'description': 'System of Rice Intensification',
            'params': sri_params,
            'color': '#95E1D3'
        })
    
    # Scenario 5: Precision Agriculture
    precision_params = base_params.copy()
    precision_params['pupuk_urea_kg_ha'] *= 0.85
    precision_params['pupuk_npk_kg_ha'] *= 0.85
    precision_params['pestisida_kg_ha'] *= 0.7
    precision_params['air_m3_ha'] *= 0.85
    precision_params['teknologi'] = 'Precision Agriculture'
    scenarios.append({
        'name': 'Precision Ag',
        'description': 'Teknologi presisi, efisiensi tinggi',
        'params': precision_params,
        'color': '#F38181'
    })
    
    # Scenario 6: Climate Smart
    climate_params = base_params.copy()
    climate_params['pupuk_organik_kg_ha'] *= 2
    climate_params['air_m3_ha'] *= 0.8
    climate_params['zona_irigasi'] = 'Teknis'  # Upgrade irigasi
    scenarios.append({
        'name': 'Climate Smart',
        'description': 'Adaptasi iklim + efisiensi',
        'params': climate_params,
        'color': '#AA96DA'
    })
    
    return scenarios

def compare_scenarios(
    scenarios: List[Dict],
    calc_function
) -> pd.DataFrame:
    """
    Compare multiple scenarios
    """
    results = []
    
    for scenario in scenarios:
        try:
            result = calc_function(**scenario['params'])
            result['scenario_name'] = scenario['name']
            result['scenario_description'] = scenario['description']
            result['color'] = scenario['color']
            results.append(result)
        except Exception as e:
            print(f"Error in scenario {scenario['name']}: {e}")
            continue
    
    return pd.DataFrame(results)

def plot_scenario_comparison(scenario_df: pd.DataFrame, metrics: List[str] = None) -> go.Figure:
    """
    Plot comparison chart untuk scenarios
    """
    if metrics is None:
        metrics = ['profit', 'roi', 'sustainability_index', 'carbon_intensity']
    
    # Normalize metrics to 0-100 scale for comparison
    normalized_df = scenario_df.copy()
    
    for metric in metrics:
        if metric not in normalized_df.columns:
            continue
        
        # For metrics where lower is better (like carbon_intensity)
        if 'carbon' in metric.lower() or 'cost' in metric.lower():
            # Invert and normalize
            max_val = normalized_df[metric].max()
            min_val = normalized_df[metric].min()
            if max_val != min_val:
                normalized_df[f'{metric}_norm'] = (1 - (normalized_df[metric] - min_val) / (max_val - min_val)) * 100
            else:
                normalized_df[f'{metric}_norm'] = 50
        else:
            # Normalize directly
            max_val = normalized_df[metric].max()
            min_val = normalized_df[metric].min()
            if max_val != min_val:
                normalized_df[f'{metric}_norm'] = (normalized_df[metric] - min_val) / (max_val - min_val) * 100
            else:
                normalized_df[f'{metric}_norm'] = 50
    
    # Create radar chart
    fig = go.Figure()
    
    metric_labels = [m.replace('_', ' ').title() for m in metrics]
    
    for idx, row in normalized_df.iterrows():
        values = [row.get(f'{m}_norm', 0) for m in metrics]
        values.append(values[0])  # Close the radar
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=metric_labels + [metric_labels[0]],
            name=row['scenario_name'],
            line_color=row.get('color', None)
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title='Scenario Comparison (Normalized)'
    )
    
    return fig

# ============================================================================
# BREAK-EVEN ANALYSIS
# ============================================================================

def breakeven_analysis(
    base_params: Dict,
    calc_function,
    variable: str = 'harga_per_kg',
    target_metric: str = 'profit',
    target_value: float = 0.0,
    search_range: Tuple[float, float] = (0.5, 2.0)
) -> Dict:
    """
    Find break-even point untuk variable tertentu
    
    Args:
        base_params: Base parameters
        calc_function: Calculation function
        variable: Variable to optimize (e.g., 'harga_per_kg')
        target_metric: Metric to reach target (e.g., 'profit')
        target_value: Target value (default 0 for break-even)
        search_range: Range multiplier untuk search (min, max)
    
    Returns:
        Dictionary dengan break-even info
    """
    base_value = base_params[variable]
    min_val = base_value * search_range[0]
    max_val = base_value * search_range[1]
    
    # Binary search
    tolerance = base_value * 0.001  # 0.1% tolerance
    
    while max_val - min_val > tolerance:
        mid_val = (min_val + max_val) / 2
        
        test_params = base_params.copy()
        test_params[variable] = mid_val
        
        try:
            result = calc_function(**test_params)
            metric_value = result.get(target_metric, 0)
            
            if metric_value < target_value:
                min_val = mid_val
            else:
                max_val = mid_val
        except:
            break
    
    breakeven_value = (min_val + max_val) / 2
    
    # Calculate at break-even point
    test_params = base_params.copy()
    test_params[variable] = breakeven_value
    breakeven_result = calc_function(**test_params)
    
    return {
        'variable': variable,
        'breakeven_value': breakeven_value,
        'base_value': base_value,
        'pct_change': ((breakeven_value - base_value) / base_value * 100),
        'breakeven_result': breakeven_result
    }

# ============================================================================
# OPTIMIZATION RECOMMENDATIONS
# ============================================================================

def generate_recommendations(
    current_result: Dict,
    scenario_results: pd.DataFrame,
    thresholds: Dict
) -> List[Dict]:
    """
    Generate actionable recommendations based on analysis
    """
    recommendations = []
    
    current_profit = current_result.get('profit', 0)
    current_roi = current_result.get('roi', 0)
    current_sustainability = current_result.get('sustainability_index', 0)
    
    # Find best scenario
    if not scenario_results.empty:
        best_profit_scenario = scenario_results.loc[scenario_results['profit'].idxmax()]
        best_sustainability_scenario = scenario_results.loc[scenario_results['sustainability_index'].idxmax()]
        
        # Recommendation 1: Profitability
        if best_profit_scenario['profit'] > current_profit * 1.1:  # 10% better
            recommendations.append({
                'priority': 'HIGH',
                'category': 'Profitability',
                'title': f"Consider '{best_profit_scenario['scenario_name']}' Approach",
                'description': f"Dapat meningkatkan profit hingga {((best_profit_scenario['profit'] - current_profit) / current_profit * 100):.1f}%",
                'impact': 'profit',
                'impact_value': best_profit_scenario['profit'] - current_profit
            })
        
        # Recommendation 2: Sustainability
        if best_sustainability_scenario['sustainability_index'] > current_sustainability + 10:
            recommendations.append({
                'priority': 'MEDIUM',
                'category': 'Sustainability',
                'title': f"Improve Sustainability with '{best_sustainability_scenario['scenario_name']}'",
                'description': f"Dapat meningkatkan sustainability index dari {current_sustainability:.1f} ke {best_sustainability_scenario['sustainability_index']:.1f}",
                'impact': 'sustainability',
                'impact_value': best_sustainability_scenario['sustainability_index'] - current_sustainability
            })
    
    # Recommendation 3: ROI threshold
    if current_roi < thresholds.get('roi_min', 10):
        recommendations.append({
            'priority': 'HIGH',
            'category': 'Profitability',
            'title': 'ROI Below Target',
            'description': f"ROI saat ini {current_roi:.1f}% di bawah target minimum {thresholds.get('roi_min', 10)}%. Pertimbangkan efisiensi biaya atau tingkatkan harga jual.",
            'impact': 'roi',
            'impact_value': thresholds.get('roi_min', 10) - current_roi
        })
    
    return recommendations

# ============================================================================
# MULTI-OBJECTIVE OPTIMIZATION
# ============================================================================

def pareto_frontier_analysis(
    scenarios_df: pd.DataFrame,
    objective1: str = 'profit',
    objective2: str = 'sustainability_index'
) -> pd.DataFrame:
    """
    Find Pareto frontier untuk multi-objective optimization
    """
    # Sort by objective1
    sorted_df = scenarios_df.sort_values(objective1, ascending=False).copy()
    
    # Find Pareto optimal solutions
    pareto_optimal = []
    max_obj2 = -np.inf
    
    for idx, row in sorted_df.iterrows():
        if row[objective2] >= max_obj2:
            pareto_optimal.append(idx)
            max_obj2 = row[objective2]
    
    sorted_df['is_pareto_optimal'] = sorted_df.index.isin(pareto_optimal)
    
    return sorted_df

def plot_pareto_frontier(
    scenarios_df: pd.DataFrame,
    objective1: str = 'profit',
    objective2: str = 'sustainability_index'
) -> go.Figure:
    """
    Plot Pareto frontier
    """
    pareto_df = pareto_frontier_analysis(scenarios_df, objective1, objective2)
    
    fig = go.Figure()
    
    # Non-Pareto points
    non_pareto = pareto_df[~pareto_df['is_pareto_optimal']]
    fig.add_trace(go.Scatter(
        x=non_pareto[objective1],
        y=non_pareto[objective2],
        mode='markers',
        name='Non-Pareto',
        marker=dict(size=10, color='lightgray'),
        text=non_pareto['scenario_name'],
        hovertemplate='<b>%{text}</b><br>' +
                      f'{objective1}: %{{x:,.0f}}<br>' +
                      f'{objective2}: %{{y:.1f}}'
    ))
    
    # Pareto optimal points
    pareto = pareto_df[pareto_df['is_pareto_optimal']]
    fig.add_trace(go.Scatter(
        x=pareto[objective1],
        y=pareto[objective2],
        mode='markers+lines',
        name='Pareto Optimal',
        marker=dict(size=15, color='red'),
        line=dict(color='red', dash='dash'),
        text=pareto['scenario_name'],
        hovertemplate='<b>%{text}</b><br>' +
                      f'{objective1}: %{{x:,.0f}}<br>' +
                      f'{objective2}: %{{y:.1f}}'
    ))
    
    fig.update_layout(
        title='Pareto Frontier Analysis',
        xaxis_title=objective1.replace('_', ' ').title(),
        yaxis_title=objective2.replace('_', ' ').title(),
        hovermode='closest'
    )
    
    return fig
