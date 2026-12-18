from config import settings as S


def explain(observed: float, predicted: float, residual_std: float, k: float = None) -> dict:
    """Règle pédagogique : écart absolu > k x écart-type des résidus => variation inhabituelle."""
    k = S.ALERT_K if k is None else k
    gap = observed - predicted
    unusual = abs(gap) > k * residual_std if residual_std > 0 else False
    if unusual:
        sens = "plus élevée" if gap > 0 else "plus basse"
        text = (f"Valeur observée {sens} que prévu ({observed:.1f} contre {predicted:.1f}). "
                "Ce repère compare vos données à vos habitudes récentes ; ce n'est pas un diagnostic.")
    else:
        text = f"Valeur observée proche de la valeur prévue ({observed:.1f} contre {predicted:.1f})."
    return {"gap": gap, "unusual": unusual, "message": text}
