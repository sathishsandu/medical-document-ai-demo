from medextract.scoring import score

ROW = {"id": "x", "medication": "Aspirin", "dose": "81 mg", "frequency": "once daily",
       "start_date": "2026-03-02", "prescriber": "Dr. Owen Castellan", "page": 1}


def test_perfect_match_with_different_spelling():
    result = score([ROW], [{**ROW, "frequency": "QD", "dose": "81mg", "start_date": "03/02/2026"}])
    assert (result["correct_fields"], result["total_fields"], result["mistakes"]) == (6, 6, [])


def test_wrong_page_costs_one_field():
    result = score([ROW], [{**ROW, "page": 2}])
    assert result["correct_fields"] == 5
    assert result["mistakes"][0]["field"] == "page"


def test_missed_row_costs_all_fields():
    result = score([ROW], [])
    assert (result["found_rows"], result["correct_fields"]) == (0, 0)


def test_extra_row_is_reported():
    result = score([ROW], [ROW, {**ROW, "id": "y", "medication": "Warfarin"}])
    assert result["extra_rows"] == 1
    assert result["correct_fields"] == 6


def test_guessing_a_blank_field_is_wrong():
    result = score([{**ROW, "dose": None}], [ROW])
    assert result["correct_by_field"]["dose"] == 0


def test_two_doses_on_one_page_pair_with_their_own_rows():
    old, new = {**ROW, "dose": "25 mg"}, {**ROW, "dose": "50 mg"}
    assert score([old, new], [new, old])["correct_fields"] == 12
