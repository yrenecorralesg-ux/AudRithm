"""Supuestos de oferta para el MVP. Sin activación ni cobros automáticos."""
HOURLY_USD = 5.0
REFERENCE_VES_PER_USD = 935.0
PLANS = (
    dict(name='Básico', monthly_usd=20, description='Para una empresa que evalúa escenarios y compara alternativas.',
         features='Configuración con IA, casos CSV, comparación de algoritmos y verificación de hipótesis.'),
    dict(name='Avanzado', monthly_usd=50, description='Para una empresa que prepara propuestas para licitaciones.',
         features='Todo el Básico, más propuesta técnica y económica, gráficos, estimación de horas y PDF con vista previa.'),
)


def professional_rate(currency, ves_per_usd=REFERENCE_VES_PER_USD):
    return HOURLY_USD if currency=='USD' else HOURLY_USD*ves_per_usd if currency=='VES' else 0.0
