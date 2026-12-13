"""How the fitted learning rate depends on the first year of the sample."""

import pandas as pd

from .models import fit_moore, fit_wright_diff, fit_wright_levels


def learning_rate_by_start(df, min_years=8):
    """Refit from every start year up to the last year in df."""
    rows = []
    for start in df.index:
        sample = df.loc[start:]
        if len(sample) < min_years:
            break
        levels = fit_wright_levels(sample["price"], sample["experience"])
        diff = fit_wright_diff(sample["price"], sample["experience"])
        moore = fit_moore(sample["price"])
        rows.append({
            "start": int(start),
            "end": int(sample.index.max()),
            "years": len(sample),
            "lr_levels": levels["learning_rate"],
            "r2_levels": levels["r2"],
            "lr_diff": diff["learning_rate"],
            "moore_annual_change": moore["annual_change"],
        })
    return pd.DataFrame(rows)
