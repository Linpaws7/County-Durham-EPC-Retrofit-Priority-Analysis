# Methodology

## Analytical question

Which County Durham postcode groups contain the strongest concentration of EPC-rated E, F or G housing and the greatest modelled scope for energy-efficiency improvement?

This is a **relative EPC retrofit-priority screen**. It is not a postcode fuel-poverty rate, a household eligibility model, or a causal model.

## Unit of analysis

Domestic EPC records are reduced to the latest certificate per property identifier and aggregated to full postcodes. Postcodes with fewer than 20 retained properties are excluded to reduce unstable small-group rankings.

## Components

For postcode group `j`:

- `L_j`: share of retained properties with current EPC band E, F or G.
- `G_j`: mean valid improvement gap, calculated as potential minus current efficiency, retaining values from 0 to 100.

The relative priority score is:

`R_j = 0.80 L_j + 0.20 (G_j / max(G))`

The archived workflow used separate 0.40 weights for low EPC band and efficiency below 55. Those indicators were identical in the archived data because bands E-G corresponded to scores below 55. The public method therefore expresses the same ranking transparently as one 0.80 inefficient-stock component plus a 0.20 improvement-gap component.

## Bands

The five labels are quintiles within County Durham. "Very High" means the top fifth of retained postcode groups in this dataset; it is not an absolute national risk threshold.

## Quality controls

- Latest certificate retained per property identifier.
- Missing building reference numbers fall back to the certificate key rather than being collapsed together.
- Postcodes are normalised before grouping.
- Implausible improvement gaps below 0 or above 100 are flagged and excluded from the gap mean.
- Minimum 20 retained properties per postcode group.
- Scores constrained to the interval 0-1.
