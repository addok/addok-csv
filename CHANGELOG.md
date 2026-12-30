## 1.2.0 (2026-12-30)

### Breaking changes

- Require Python 3.10 or later, and addok 1.3 or later (#[7](https://github.com/addok/addok-csv/pull/7), #[8](https://github.com/addok/addok-csv/pull/8))
- A filter on a column that is not in the file is refused, instead of being ignored (#[8](https://github.com/addok/addok-csv/pull/8))

### New features

- `CSV_MAX_SIZE` sets the maximum size of a file, 10 MB by default. It was 1 MB since 1.1.0 (#[8](https://github.com/addok/addok-csv/pull/8))

### Changes

- Fix filters: every request with a filter failed with addok 1.3.1 and later (#[8](https://github.com/addok/addok-csv/pull/8))
- The parameters can be in the URL again: since 1.1.0, only those of the form were read (#[8](https://github.com/addok/addok-csv/pull/8))
- The name of the file can have any character (#[8](https://github.com/addok/addok-csv/pull/8))
- Accept a file sent without its size, as some clients do (#[9](https://github.com/addok/addok-csv/pull/9))
- `with_bom` no longer writes the BOM twice with the default encoding (#[10](https://github.com/addok/addok-csv/pull/10))

## 1.1.0 (2022-10-22)

### New features

- `min_score`, and the `CSV_MIN_SCORE` setting, 0.5 by default: a result with a lower score is left out
- `result_score_next` gives the score of the second result (#[6](https://github.com/addok/addok-csv/pull/6))
- `CSV_EXTRA_FIELDS`, `CSV_HEADERS` and `CSV_REVERSE_HEADERS` choose the columns that are added (#[5](https://github.com/addok/addok-csv/pull/5))

### Changes

- The errors tell the encoding that failed, or the row of a search that is too long (#[2](https://github.com/addok/addok-csv/pull/2), #[4](https://github.com/addok/addok-csv/pull/4))
- Fix the filters whose value is empty (#[3](https://github.com/addok/addok-csv/pull/3))
- Fix the files that have one column
- The plugin also works with `addok serve`
- The license is now MIT, instead of WTFPL

## 1.0.1 (2017-05-12)

### Changes

- Answer with an error 400 to a wrong encoding, instead of failing ([addok#351](https://github.com/addok/addok/issues/351))

## 1.0.0 (2017-04-18)

First version, for addok 1.0.
