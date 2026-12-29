from codecs import BOM_UTF8

import falcon
import pytest

import addok_csv
from addok.config import config
from conftest import Client


def test_csv_endpoint(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "file.csv")}
    form = {"columns": ["street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_200
    assert "file.geocoded.csv" in resp.headers["Content-Disposition"]
    data = resp.text
    assert "latitude" in data
    assert "longitude" in data
    assert "result_label" in data
    assert "result_score" in data
    assert "result_score_next" in data
    assert data.count("Montbrun-Bocage") == 3
    assert data.count("Boulangerie Brûlé") == 1  # Make sure accents are ok.


def test_form_without_a_new_line_at_the_end(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    body = (
        b'--limit\r\nContent-Disposition: form-data; name="data"; filename="a.csv"\r\n'
        b"\r\nq\nrue des avions 31310 Montbrun-Bocage\r\n--limit--"
    )
    headers = {"Content-Type": "multipart/form-data; boundary=limit"}
    resp = client.simulate_post("/search/csv", body=body, headers=headers)
    assert resp.status == falcon.HTTP_200
    assert "street" in resp.text


def test_form_without_content_length(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    files = {"data": ("q\nrue des avions 31310 Montbrun-Bocage", "file.csv")}
    # The server knows where the form ends, as gunicorn does.
    environ = {"CONTENT_LENGTH": "", "wsgi.input_terminated": True}
    resp = client.post("/search/csv", files=files, extras=environ)
    assert resp.status == falcon.HTTP_200
    assert "street" in resp.text
    # It does not, as with addok serve.
    environ = {"CONTENT_LENGTH": ""}
    resp = client.post("/search/csv", files=files, extras=environ)
    assert resp.status == falcon.HTTP_411


def test_csv_endpoint_with_accent_in_filename(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "sœurs.médecins.csv")}
    form = {"columns": ["street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_200
    assert resp.headers["Content-Disposition"].endswith(
        "filename*=UTF-8''s%C5%93urs.m%C3%A9decins.geocoded.csv"
    )
    data = resp.text
    assert data.count("Montbrun-Bocage") == 3
    assert data.count("Boulangerie Brûlé") == 1  # Make sure accents are ok.


def test_csv_endpoint_with_housenumber(client, factory):
    factory(
        id="avions",
        name="rue des avions",
        postcode="31310",
        city="Montbrun-Bocage",
        housenumbers={"118": {"lat": 10.22334401, "lon": 12.33445501}},
    )
    content = (
        "name,housenumber,street,postcode,city\n"
        "Boulangerie Brûlé,118,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "file.csv")}
    form = {"columns": ["housenumber", "street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_200
    assert "result_housenumber" in resp.text
    assert resp.text.count("118") == 3


def test_csv_endpoint_with_invalid_encoding(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "liste.médecins.csv")}
    form = {"columns": ["street", "postcode", "city"], "encoding": "invalid"}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_400
    assert resp.json["description"] == "unknown encoding: invalid"


def test_csv_endpoint_with_no_rows(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = "name,street,postcode,city\n" ",,,"
    resp = client.post("/search/csv", files={"data": (content, "file.csv")})
    assert resp.status == falcon.HTTP_200
    assert resp.text


def test_csv_endpoint_with_empty_file(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    resp = client.post("/search/csv", files={"data": ("", "file.csv")})
    assert resp.status == falcon.HTTP_400


def test_csv_endpoint_with_bad_column(client, factory):
    content = "name,street,postcode,city\n,,,"
    resp = client.post(
        "/search/csv", files={"data": (content, "file.csv")}, data={"columns": "xxxxx"}
    )
    assert resp.status == falcon.HTTP_400


def test_csv_endpoint_with_multilines_fields(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = (
        "name,adresse\n"
        '"Boulangerie Brûlé","rue des avions\n31310\nMontbrun-Bocage"\n'
        '"Pâtisserie Crème","rue des avions\n31310\nMontbrun-Bocage"\n'
    )
    resp = client.post(
        "/search/csv",
        files={"data": (content, "file.csv")},
        data={"columns": ["adresse"]},
    )
    assert resp.status == falcon.HTTP_200
    assert "latitude" in resp.text
    assert "longitude" in resp.text
    assert "result_label" in resp.text
    assert "result_score" in resp.text
    # \n as been replaced by \r\n
    assert "rue des avions\r\n31310\r\nMontbrun-Bocage" in resp.text


def test_csv_endpoint_with_tab_as_delimiter(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = "name\tadresse\n" "Boulangerie\true des avions Montbrun"
    resp = client.post(
        "/search/csv",
        files={"data": (content, "file.csv")},
        data={"columns": ["adresse"]},
    )
    assert resp.status == falcon.HTTP_200
    assert "Boulangerie\true des avions Montbrun" in resp.text


def test_csv_endpoint_with_one_column(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    factory(name="rue des bateaux", postcode="31310", city="Montbrun-Bocage")
    content = "adresse\n" "rue des avions Montbrun\nrue des bateaux Montbrun"
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={"columns": ["adresse"]},
    )
    assert resp.status == falcon.HTTP_200
    assert resp.content.startswith(BOM_UTF8 + b"adresse;latitude;longitude")
    assert "rue des avions Montbrun" in resp.text


def test_csv_endpoint_with_one_column_and_no_columns_param(client, factory):
    factory(name="rue d'Aubervilliers", postcode="75018", city="Paris")
    factory(name="rue de Sambre-Et-Meuse", postcode="75010", city="Paris")
    content = b'Adresses\n"Rue d\xe2\x80\x99Aubervilliers, 75018 Paris"\n"Rue de Sambre-Et-Meuse, 75010 Paris"\n'
    resp = client.post("/search/csv/", files={"data": (content, "file.csv")})
    assert resp.status == falcon.HTTP_200
    assert resp.content.startswith(BOM_UTF8 + b"Adresses;latitude;longitude")
    assert "Rue d’Aubervilliers, 75018 Paris" in resp.text


@pytest.mark.parametrize(
    "data,boms",
    [
        ({}, 1),  # The default encoding, utf-8-sig, writes it.
        ({"with_bom": "true"}, 1),
        ({"encoding": "utf-8"}, 0),
        ({"encoding": "utf-8", "with_bom": "true"}, 1),
    ],
)
def test_csv_endpoint_bom(client, factory, data, boms):
    factory(name="rue des avions", city="Montbrun-Bocage")
    files = {"data": ("adresse\nrue des avions Montbrun-Bocage", "file.csv")}
    resp = client.post("/search/csv/", files=files, data=data)
    assert resp.status == falcon.HTTP_200
    assert resp.content.startswith(BOM_UTF8 * boms + b"adresse")


def test_csv_endpoint_with_not_enough_content(client, factory):
    factory(name="rue", postcode="80688", type="city")
    resp = client.post("/search/csv/", files={"data": ("q\nrue", "file.csv")})
    assert resp.status == falcon.HTTP_200
    assert "80688" in resp.text


def test_csv_endpoint_with_not_enough_content_but_delimiter(client, factory):
    factory(name="rue", postcode="80688", type="city")
    resp = client.post(
        "/search/csv/", files={"data": ("q\nrue", "file.csv")}, data={"delimiter": ","}
    )
    assert resp.status == falcon.HTTP_200
    assert "80688" in resp.text


def test_csv_reverse_endpoint(client, factory):
    factory(
        name="rue des brûlés",
        postcode="31310",
        city="Montbrun-Bocage",
        lat=10.22334401,
        lon=12.33445501,
    )
    content = "latitude,longitude\n" "10.223344,12.334455"
    resp = client.post("/reverse/csv/", files={"data": (content, "file.csv")})
    assert resp.status == falcon.HTTP_200
    assert "file.geocoded.csv" in resp.headers["Content-Disposition"]
    assert "result_latitude" in resp.text
    assert "10.22334401" in resp.text
    assert "result_longitude" in resp.text
    assert "12.33445501" in resp.text
    assert "result_label" in resp.text
    assert "result_distance" in resp.text
    assert "Montbrun-Bocage" in resp.text
    assert "rue des brûlés" in resp.text


def test_csv_endpoint_can_be_filtered(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    factory(name="rue des avions", postcode="09350", city="Fornex")
    content = "rue,code postal,ville\n" "rue des avions,31310,Montbrun-Bocage"
    # We are asking to filter by 'postcode' using the column 'code postal'.
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={"columns": ["rue"], "postcode": "code postal", "min_score": "0"},
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("31310") == 3
    assert resp.text.count("09350") == 0
    content = "rue,code postal,ville\n" "rue des avions,09350,Fornex"
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={"columns": ["rue"], "postcode": "code postal", "min_score": "0"},
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("09350") == 3
    assert resp.text.count("31310") == 0


def test_parameters_can_be_in_the_url(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    factory(name="rue des avions", postcode="09350", city="Fornex")
    resp = client.post(
        "/search/csv/",
        files={"data": ("rue,cp,note\nrue des avions,09350,x", "file.csv")},
        data={"columns": "rue"},
        query_string="postcode=cp&min_score=0",
    )
    assert "Fornex" in resp.text
    assert "Montbrun-Bocage" not in resp.text


def test_csv_endpoint_skip_empty_filter_value(client, factory):
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = "rue,code postal,ville\n" "rue des avions,,Montbrun-Bocage"
    # We are asking to filter by 'postcode' using the column 'code postal'.
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={"columns": ["rue"], "postcode": "code postal", "min_score": "0"},
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("31310") == 2


def test_filter_by_an_unknown_column(client):
    resp = client.post(
        "/search/csv/",
        files={"data": ("rue,cp\nrue des avions,31310", "file.csv")},
        data={"columns": "rue", "postcode": "code postal"},
    )
    assert resp.status == falcon.HTTP_400
    assert "code postal" in resp.json["title"]


def test_csv_endpoint_can_use_geoboost(client, factory):
    factory(
        name="rue des avions",
        postcode="31310",
        city="Montbrun-Bocage",
        lat=10.22334401,
        lon=12.33445501,
    )
    factory(
        name="rue des avions",
        postcode="59118",
        city="Wambrechies",
        lat=50.6845,
        lon=3.0480,
    )
    content = "rue,latitude,longitude\n" "rue des avions,10.22334401,12.33445501"
    # We are asking to center with 'lat' & 'lon'.
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={
            "columns": ["rue"],
            "lat": "latitude",
            "lon": "longitude",
            "min_score": "0",
        },
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("31310") == 2
    assert resp.text.count("59118") == 0
    content = "rue,latitude,longitude\n" "rue des avions,50.6845,3.0480"
    resp = client.post(
        "/search/csv/",
        files={"data": (content, "file.csv")},
        data={
            "columns": ["rue"],
            "lat": "latitude",
            "lon": "longitude",
            "min_score": "0",
        },
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("59118") == 2
    assert resp.text.count("31310") == 0


def test_csv_reverse_endpoint_can_be_filtered(client, factory):
    factory(
        id="brules",
        name="rue des brûlés",
        postcode="31310",
        city="Montbrun-Bocage",
        lat=10.22334401,
        lon=12.33445501,
        housenumbers={"118": {"lat": 10.22334401, "lon": 12.33445501}},
    )
    # First we ask for a street.
    content = "latitude,longitude,object\n" "10.223344,12.334455,street\n"
    resp = client.post(
        "/reverse/csv/", files={"data": (content, "file.csv")}, data={"type": "object"}
    )
    assert resp.status == falcon.HTTP_200
    assert resp.text.count("118") == 0
    # Now we ask for a housenumber.
    content = "latitude,longitude,object\n" "10.223344,12.334455,housenumber\n"
    resp = client.post(
        "/reverse/csv/", files={"data": (content, "file.csv")}, data={"type": "object"}
    )
    assert resp.text.count("118") == 2


def test_csv_endpoint_with_pipe_as_quote(client, factory):
    factory(name="rue", postcode="80688", type="city")
    content = "q\n" "|rue|"
    resp = client.post(
        "/search/csv/", files={"data": (content, "file.csv")}, data={"quote": "|"}
    )
    assert "|rue|" in resp.text
    assert "|city|" in resp.text


def test_query_too_large_should_raise(client, factory, monkeypatch):
    monkeypatch.setitem(config, "QUERY_MAX_LENGTH", 10)
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "file.csv")}
    form = {"columns": ["street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_413
    assert resp.json["title"] == "Query too long, 36 chars, limit is 10 (row number 1)"


def test_can_control_headers_from_config(client, factory, monkeypatch):
    monkeypatch.setitem(config, "CSV_HEADERS", ["result_label"])
    monkeypatch.setitem(config, "CSV_ENCODING", "utf-8")
    factory(name="rue des avions", postcode="31310", city="Montbrun-Bocage")
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "file.csv")}
    form = {"columns": ["street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_200
    assert "file.geocoded.csv" in resp.headers["Content-Disposition"]
    data = resp.text
    assert data == (
        "name,street,postcode,city,result_label,result_name,result_street,result_postcode,result_city,result_context\r\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage,rue des avions 31310 "
        "Montbrun-Bocage,rue des avions,,31310,Montbrun-Bocage,\r\n"
    )


def test_can_control_min_score(client, factory, monkeypatch):
    monkeypatch.setitem(config, "CSV_MIN_SCORE", 0.9)
    factory(
        name="rue des avions qui volent avec des ailes",
        postcode="31310",
        city="Montbrun-Bocage",
    )
    content = (
        "name,street,postcode,city\n"
        "Boulangerie Brûlé,rue des avions,31310,Montbrun-Bocage"
    )
    files = {"data": (content, "file.csv")}
    form = {"columns": ["street", "postcode", "city"]}
    resp = client.post("/search/csv", data=form, files=files)
    assert resp.status == falcon.HTTP_200
    assert "file.geocoded.csv" in resp.headers["Content-Disposition"]
    assert "rue des avions qui volent avec des ailes" not in resp.text
    form = {"columns": ["street", "postcode", "city"], "min_score": "0.1"}
    resp = client.post("/search/csv", data=form, files=files)
    assert "rue des avions qui volent avec des ailes" in resp.text


def test_can_control_max_size(monkeypatch):
    monkeypatch.setitem(config, "CSV_MAX_SIZE", 100)
    app = falcon.App()
    addok_csv.register_http_endpoint(app)
    client = Client(app)
    resp = client.post("/search/csv", files={"data": ("q\n" + "a" * 98, "file.csv")})
    assert resp.status == falcon.HTTP_200
    resp = client.post("/search/csv", files={"data": ("q\n" + "a" * 99, "file.csv")})
    assert resp.status == falcon.HTTP_400
    assert resp.json["description"] == "body part is too large"
