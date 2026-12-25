# Data quality snapshot

Audit of `merged_housing_data_eng.csv` through 2026-11 (the snapshot may become stale as data is updated):

- 13,370 rows, 70 cities and 191 months from 2011-01 through 2026-11; 70 rows per month and no duplicate city/year/month keys.
- Both overall indices have no missing values. Their observed ranges are 95.1–108.2 for new homes and 94.2–109.3 for existing homes.
- Missing size indices: new small 1, new medium 5, new large 9, existing small 0, existing medium 10, existing large 144. These have not been imputed; their causes require source verification.
- The 26 archived `add_data/*.html` files yielded 1,820 overlapping rows. A comparison using this project's parser found no differences in index fields versus the CSV. This is not independent verification of the parser or data outside those files.

The updater rejects missing cities, duplicate cities and invalid overall indices before appending. Size-specific missing values remain allowed. The statistics calculation requires contiguous monthly observations from 2011-01 and includes the 2010-12 baseline as a peak candidate.

Run regression tests with `python3 -m unittest -v test_update_data test_compute_stats`.