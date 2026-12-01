"""Hipótesis explícitas y refutables; no presupone correctitud de una variante."""
def propose(variant, case, cycle):
    return dict(id=f'C{cycle}-{case}-{variant}',variant=variant,case=case,
                claim=f'{variant} satisface integridad y optimalidad para la instancia {case}',
                condition='integrity.valid AND optimality.valid',expected=True,
                generator='programático',ai_model=None)
