from scripts.download_tcia import select_series


def test_select_distinct_studies_and_modalities():
    rows = [
        {"SeriesInstanceUID": "3", "StudyInstanceUID": "a", "Modality": "DX"},
        {"SeriesInstanceUID": "2", "StudyInstanceUID": "a", "Modality": "CR"},
        {"SeriesInstanceUID": "1", "StudyInstanceUID": "b", "Modality": "CT"},
        {"SeriesInstanceUID": "4", "StudyInstanceUID": "c", "Modality": "DX"},
    ]
    assert [r["SeriesInstanceUID"] for r in select_series(rows, 20)] == ["2", "4"]
