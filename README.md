# addok-csv

An [addok](https://github.com/addok/addok) plugin to geocode a CSV file in one request. It adds two
endpoints to the HTTP API: one for addresses, one for coordinates.

It suits small files, up to about 10,000 rows: a file is handled by one process, in one request. For
larger files, use [addok-server](https://github.com/livingdata-co/addok-server), which shares the rows
between several processes and requires Node.js.

## Installation

    pip install addok-csv

The endpoints are available when addok starts again. There is nothing to configure.

## Geocoding addresses

Send the file to `/search/csv/`, with the names of the columns that hold the address:

    curl -F data=@addresses.csv -F columns=street -F columns=city http://localhost:7878/search/csv/

The answer is the same file, with these columns added:

| Column | Content |
|---|---|
| `latitude`, `longitude` | the position of the result |
| `result_label` | the whole address |
| `result_score` | how well it matches, from 0 to 1 |
| `result_score_next` | the score of the second result: when it is close to the first one, check the row |
| `result_type` | `housenumber`, `street`, `municipality`, etc. |
| `result_id` | the identifier of the document |
| `result_housenumber` | the housenumber that was found |
| `result_name`, `result_city`, etc. | one column for each field of the data |

They are empty when nothing was found, or nothing good enough (see `min_score`).

### Parameters

They can be in the form, as above, or in the URL. Only `data` is required.

- **data**: the file.
- **columns**: a column of the address. Repeat it for each one, in the order of an address. By default,
  all the columns are used.
- **min_score**: the results must have a higher score (default: 0.5). Lower it if the file only has the
  names of the streets, without a city or a postcode: their scores are often under 0.5.
- **lat** and **lon**: the names of the columns that hold a latitude and a longitude, to prefer the
  results that are near this point.
- **encoding**: the encoding of the file, such as `iso-8859-1` (default: `utf-8-sig`, which reads UTF-8
  with or without a BOM). The answer has the same.
- **with_bom**: with `encoding=utf-8`, `with_bom=true` adds a BOM to the answer, so that Excel reads the
  accents. The default encoding already does.
- **delimiter**: the character between the columns, if addok does not guess it.
- **quote**: the character around the values, if addok does not guess it.

### Filters

Each filter of addok is also a parameter: give it the name of the column that holds its value. For
example, if the file has the postcodes in a column `zip`:

    curl -F data=@addresses.csv -F columns=street -F columns=city -F postcode=zip http://localhost:7878/search/csv/

The filter must be in the `FILTERS` setting of addok.

## Geocoding coordinates

Send the file to `/reverse/csv/`. It must have a column `latitude` or `lat`, and a column `longitude`,
`lon`, `lng` or `long`:

    curl -F data=@points.csv http://localhost:7878/reverse/csv/

The columns added are the same, with three differences: the position is in `result_latitude` and
`result_longitude`, `result_distance` gives the distance in meters, and there is no score.

The parameters are `data`, `encoding`, `with_bom`, `delimiter`, `quote`, and the filters.

## Configuration

These settings go in the [configuration file](https://addok.readthedocs.io/en/latest/config/) of addok:

- **CSV_MAX_SIZE**: the maximum size of a file, in bytes (default: `10485760`, which is 10 MB). By
  default, gunicorn also stops a request after 30 seconds: see its `--timeout` option.
- **CSV_MIN_SCORE**: the default value of `min_score` (default: `0.5`).
- **CSV_ENCODING**: the default value of `encoding` (default: `'utf-8-sig'`).
- **CSV_EXTRA_FIELDS**: the fields of the data to add to the answer (default: all the `FIELDS`, except
  the housenumbers).
- **CSV_HEADERS** and **CSV_REVERSE_HEADERS**: the other columns to add, for addresses and for
  coordinates (default: all those described above).

## More

- [Changelog](https://github.com/addok/addok-csv/blob/main/CHANGELOG.md)
- [Documentation of addok](https://addok.readthedocs.io/en/latest/)
- Ask a question on the [forum](https://forum.geocommuns.fr/c/adresses/addok-le-geocodeur/17), in
  French or in English
- Report a problem in the [issues of addok](https://github.com/addok/addok/issues)

addok-csv is released under the MIT License.
