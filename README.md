# How thin stock changes a supercar asking-price comparison

**26 November 2026 | HCF-WMN-20261126-A01 | Matt Lenzie, Hypercar Finance**

The median model-level asking-price premium in Hypercar Finance's 26 November snapshot is **32.1%**. Restricting the same selection to models with at least three listed cars gives **18.1%**, across four models. That is a change in the mix of cars being compared, not evidence that prices fell.

This repository adds a reproducible sample-sensitivity analysis to the [dated Worth more than new report and its methodology](https://hypercarfinance.co.uk/market-data/worth-more-than-new/2026-11-26). It includes the frozen public aggregate, a Python calculation, validation tests and machine-readable results. It does not collect or republish dealer listings.

## What changes when we require more listings?

| Selection | Models | Listings | Models above list | Median model premium |
| --- | ---: | ---: | ---: | ---: |
| Published headline selection | 9 | 21 | 8 | +32.1% |
| Headline models with at least 2 listings | 5 | 17 | 5 | +20.8% |
| Headline models with at least 3 listings | 4 | 15 | 4 | +18.1% |
| Headline models excluding approximate list prices | 8 | 20 | 7 | +26.5% |

Four of the nine headline models have only one listing. A two-listing threshold removes those four models. A three-listing threshold also removes the Huracan STO, leaving two Porsche GT models, the Lamborghini Urus SE and the Ferrari Purosangue. No limited-run model survives that last threshold. The smaller result therefore reflects a different segment mix as well as a different minimum stock count.

The three-listing threshold is an illustrative sensitivity check, not a validated reliability rule or a replacement headline. Neither selection estimates the whole UK supercar market. The complete model membership for every scenario is recorded in [results/analysis.json](results/analysis.json).

## Units and exclusions matter

Each selected model has equal weight. The calculation takes the median of the published model-level percentage premiums; it does not weight a model by its number of listings. The 21 listings are consequently a coverage count, not the number of observations in the nine-model median. The calculation also cannot recover a median across individual cars from the model medians.

We retain the source's exclusion of the Ferrari 812 Competizione. Its single listing is marked as awaiting price confirmation and is outside the original headline. The sensitivity checks never add it back. A separate scenario removes models whose base list price is labelled approximate, while retaining all other original headline inclusion decisions.

For another composition check, the code removes each of the nine headline models in turn. The resulting eight-model medians range from 26.5% to 42.7%. This is a deterministic leave-one-model-out range. It is not a confidence interval, forecast or uncertainty estimate for a randomly sampled market.

## Reproduce the analysis

Python 3.10 or newer is sufficient. No external packages, sign-in or network calls are needed.

```sh
python3 analyse.py
python3 -m unittest -v
```

The script checks the frozen input's SHA-256 before calculating. It reconciles the source headline counts, median and segment table, and checks model premiums against the published GBP fields. It writes [the results table](results/table.md) and a JSON record of all included models. Tests cover empty selections, duplicate models, unexpected inclusion flags, inconsistent headline controls, changed price arithmetic and model weighting.

The source has a legacy metadata inconsistency: `summary.series_median_premium_pct` says 15.4, while the three rows explicitly labelled `series` have a median of 5.3, matching `summary.segments`. This analysis uses the row-level figures and leaves the original snapshot unchanged. It makes no change to the original site's data or publication history.

## Interpretation and limits

The inputs describe advertised asking prices relative to published base list prices. Options, mileage, condition, model year and stock composition can affect that comparison. Base list prices refer to each model's new price, not a common purchase date, so the premiums are not investment returns. Asking prices do not establish completed sale prices, valuations or the future amount a car will realise.

The aggregate does not establish whether every listing is a distinct vehicle or independently priced observation. We have not audited private capture records, deduplication or every dealer's underlying stock page. No loan rates, finance eligibility, lender residual values or recommended purchase decisions are derived here.

This is supporting analysis of one existing dataset, not an independent second study. Readers wanting other dated releases can use the [Hypercar Finance market-data archive](https://hypercarfinance.co.uk/market-data).

## Attribution, affiliation and reuse

Source: Hypercar Finance Market Data, *Worth more than new*, 26 November 2026. The [original public JSON](https://hypercarfinance.co.uk/data/market/worth-more-than-new-2026-11-26.json) and its attribution are preserved in `data/`. The original aggregate is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This supporting analysis adds selection thresholds, leave-one-out calculations, checks and documentation. See [LICENSE.md](LICENSE.md) for reuse terms.

Author: Matt Lenzie. Publisher: Hypercar Finance, a trading name of Lenzie Consulting Ltd. The publisher has a commercial interest in vehicle-finance enquiries. This self-published analysis is not peer reviewed and is not investment, valuation or finance advice.

