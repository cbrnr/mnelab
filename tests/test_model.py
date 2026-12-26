# © MNELAB developers
#
# License: BSD (3-clause)

import math
from pathlib import Path

import mne
import numpy as np
import pytest
from edfio import Edf, EdfSignal
from mne import Annotations

from mnelab.dialogs.rename_channels import RenameChannelsDialog
from mnelab.model import InvalidAnnotationsError, Model
from mnelab.utils import resample_with_nan


@pytest.fixture(scope="module")
def edf_files(tmp_path_factory):
    """Generate .edf files for testing purposes."""
    fs = 256
    signals = [
        np.linspace(-1, 1, 12 * fs),
        np.linspace(-10, -15, 12 * fs),
        np.linspace(10, 15, 12 * fs),
    ]
    paths = []
    for i, signal_data in enumerate(signals):
        path = tmp_path_factory.mktemp("data") / f"sample_{i}.edf"
        Edf([EdfSignal(signal_data, sampling_frequency=fs, label="EEG")]).write(path)
        paths.append(path)
    return paths


@pytest.mark.parametrize("duplicate_data", [True, False])
def test_append_data(edf_files, duplicate_data):
    """Test append_data method."""

    model = Model()
    for file in edf_files:
        model.load(file)

    data = [d["data"].get_data()[0] for d in model.data]

    assert len(model.data) == len(edf_files), (
        "Number of data sets in model is not equal to number of files after loading"
    )

    idx_list = [1, 2]  # data sets to append
    model.index = 0  # set current data set
    if duplicate_data:  # adjust for index change if duplicated
        model.duplicate_data()
        idx_list = [idx + 1 if idx >= model.index else idx for idx in idx_list]

    model.append_data(idx_list)

    assert (
        len(model.data) == len(edf_files) + 1 if duplicate_data else len(edf_files)
    ), "Number of data sets in model is not equal to number of files after appending"

    assert model.current["name"].endswith("(appended)"), (
        "Name of appended data set does not match expected name"
    )

    assert len(model.current["data"].times) == sum(len(d) for d in data), (
        "Length of appended data set does not match expected length"
    )

    appended_data = model.current["data"].get_data()[0]

    assert math.isclose(appended_data[0], data[0][0], rel_tol=1e-12), (
        "Value at index 0 is incorrect"
    )

    assert math.isclose(
        appended_data[(idx := len(data[0]) - 1)], data[0][-1], rel_tol=1e-12
    ), f"Value at index {idx} is incorrect"

    assert math.isclose(
        appended_data[(idx := len(data[0]))], data[1][0], rel_tol=1e-12
    ), f"Value at index {idx} is incorrect"

    assert math.isclose(
        appended_data[(idx := len(data[0]) + len(data[1]) - 1)],
        data[1][-1],
        rel_tol=1e-12,
    ), f"Value at index {idx} is incorrect"

    assert math.isclose(
        appended_data[(idx := len(data[0]) + len(data[1]))], data[2][0], rel_tol=1e-12
    ), f"Value at index {idx} is incorrect"

    assert math.isclose(appended_data[-1], data[2][-1], rel_tol=1e-12), (
        "Value at last index is incorrect"
    )


@pytest.mark.parametrize("epochs", [False, True])
def test_append_data_events(tmp_path, epochs):
    """Test that events are appended and that the history gives the same result."""
    model = Model()
    for i in range(3):
        signal = np.zeros((1, 1000))
        signal[0, [200, 700]] = 1  # events are at the only non-zero samples
        raw = mne.io.RawArray(signal, mne.create_info(["Cz"], 100, "eeg"))
        raw.save(tmp_path / f"{i}_raw.fif")
        model.load(tmp_path / f"{i}_raw.fif")
        if i < 2:  # the last data set has no events
            model.set_events(np.array([[200, 0, 1], [700, 0, 2]]), row_ids=[0, 1])
        model.crop(1, 9)
        if epochs:
            model.set_events(np.array([[200, 0, 1], [700, 0, 2]]))
            model.epoch_data([1, 2], tmin=0, tmax=0.5, baseline=None)
    model.index = 0
    model.append_data([1, 2])

    data, events = model.current["data"], model.current["events"]
    if epochs:
        assert len(data) == 6
        np.testing.assert_array_equal(events, data.events)
        assert model.history[-1] == (
            "data = mne.concatenate_epochs([data, datasets[1], datasets[2]])"
        )
    else:
        assert events[:, 2].tolist() == [1, 2, 1, 2]
        samples = events[:, 0] - data.first_samp
        np.testing.assert_array_equal(data.get_data()[0, samples], 1)
        namespace = {}
        history = [*model.history[:-1], "data = datasets[0]", model.history[-1]]
        exec("\n".join(history), namespace)  # noqa: S102
        np.testing.assert_array_equal(namespace["data"].events, events)
        np.testing.assert_array_equal(namespace["data"].get_data(), data.get_data())


def test_history_syntax_is_validated():
    """Invalid history syntax raises an error during tests."""
    model = Model()

    with pytest.raises(SyntaxError):
        model.history.append("data = (")


@pytest.fixture
def model_with_data(edf_files):
    """Model with a single EDF file loaded."""
    model = Model()
    model.load(edf_files[0])
    return model


@pytest.mark.parametrize(
    ("method", "where", "argument", "expected_name", "history_mapping"),
    [
        (
            "Strip characters",
            "from beginning",
            "EE",
            "G",
            "lambda name: name.lstrip('EE')",
        ),
        (
            "Strip characters",
            "from end",
            "G",
            "EE",
            "lambda name: name.rstrip('G')",
        ),
        (
            "Delete characters",
            "from beginning",
            1,
            "EG",
            "lambda name: name[1:]",
        ),
        (
            "Delete characters",
            "from end",
            1,
            "EE",
            "lambda name: name[:-1]",
        ),
    ],
)
def test_rename_channels_history(
    model_with_data,
    qtbot,
    method,
    where,
    argument,
    expected_name,
    history_mapping,
):
    """Batch channel renaming records a compact, reproducible callable."""
    dialog = RenameChannelsDialog(
        None, model_with_data.current["data"].info["ch_names"]
    )
    qtbot.addWidget(dialog)
    dialog.method.setCurrentText(method)
    dialog.where.setCurrentText(where)
    if method == "Strip characters":
        dialog.strip_chars.setText(argument)
    else:
        dialog.slice_num.setValue(argument)
    dialog.update_preview()

    assert dialog.new_names == [expected_name]
    assert callable(dialog.mapping)

    model_with_data.rename_channels(dialog.mapping, dialog.history_mapping)

    assert model_with_data.current["data"].info["ch_names"] == [expected_name]
    history = model_with_data.history[-1]
    assert history == f"mne.rename_channels(data.info, {history_mapping})"

    data = mne.io.RawArray(np.zeros((1, 10)), mne.create_info(["EEG"], 10))
    exec(history, {"data": data, "mne": mne})  # noqa: S102
    assert data.info["ch_names"] == [expected_name]


def _write_annotations_csv(path, rows, header=True):
    """Write a CSV annotation file."""
    with open(path, "w") as f:
        if header:
            f.write("type,onset,duration\n")
        f.writelines(",".join(str(v) for v in row) + "\n" for row in rows)


def test_import_annotations_basic(model_with_data, tmp_path):
    """Imported annotations are added to the data."""
    csv = tmp_path / "annots.csv"
    _write_annotations_csv(csv, [("BAD", 1.0, 0.5), ("BAD", 5.0, 1.0)])
    model_with_data.import_annotations(csv)
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 2
    assert list(annots.description) == ["BAD", "BAD"]
    np.testing.assert_allclose(annots.onset, [1.0, 5.0])
    np.testing.assert_allclose(annots.duration, [0.5, 1.0])


def test_import_annotations_merges_with_existing(model_with_data, tmp_path):
    """Imported annotations are appended to already-existing annotations."""
    model_with_data.current["data"].set_annotations(
        Annotations([2.0], [0.25], ["EXISTING"])
    )
    csv = tmp_path / "annots.csv"
    _write_annotations_csv(csv, [("NEW", 10.0, 1.0)])
    model_with_data.import_annotations(csv)
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 2
    assert "EXISTING" in annots.description
    assert "NEW" in annots.description


def test_import_annotations_filter_by_type(model_with_data, tmp_path):
    """Only annotation types listed in `types` are imported."""
    csv = tmp_path / "annots.csv"
    _write_annotations_csv(csv, [("BAD", 1.0, 0.5), ("GOOD", 5.0, 1.0)])
    model_with_data.import_annotations(csv, types=["BAD"])
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 1
    assert annots.description[0] == "BAD"


@pytest.mark.parametrize(
    "rows",
    [
        pytest.param([("BAD", "abc", "xyz")], id="non_numeric_values"),
        pytest.param([("BAD", 9999.0, 1.0)], id="outside_range"),
    ],
)
def test_import_annotations_invalid_input(model_with_data, tmp_path, rows):
    """Invalid CSV content raises InvalidAnnotationsError."""
    csv = tmp_path / "bad.csv"
    _write_annotations_csv(csv, rows)
    with pytest.raises(InvalidAnnotationsError):
        model_with_data.import_annotations(csv)


def test_import_annotations_binary_file(model_with_data, tmp_path):
    """A binary file raises InvalidAnnotationsError."""
    binary = tmp_path / "binary.csv"
    binary.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xff\xfe")
    with pytest.raises(InvalidAnnotationsError):
        model_with_data.import_annotations(binary)


def test_import_annotations_invalid_header(model_with_data, tmp_path):
    """A file without the expected CSV header raises InvalidAnnotationsError."""
    csv = tmp_path / "bad_header.csv"
    csv.write_text("afsklasdjfkasdikfkasdjklfs\n")
    with pytest.raises(InvalidAnnotationsError):
        model_with_data.import_annotations(csv)


def test_import_annotations_outside_range_does_not_change_existing(
    model_with_data, tmp_path
):
    """When an invalid file is rejected, pre-existing annotations are unchanged."""
    model_with_data.current["data"].set_annotations(
        Annotations([2.0], [0.25], ["EXISTING"])
    )
    csv = tmp_path / "out_of_range.csv"
    _write_annotations_csv(csv, [("BAD", 9999.0, 1.0)])
    with pytest.raises(InvalidAnnotationsError):
        model_with_data.import_annotations(csv)
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 1
    assert annots.description[0] == "EXISTING"


def test_import_annotations_no_type_column(model_with_data, tmp_path):
    """A two-column file (onset,duration) uses the supplied description."""
    csv = tmp_path / "no_type.csv"
    with open(csv, "w") as f:
        f.write("onset,duration\n")
        f.write("1.0,0.5\n")
        f.write("5.0,1.0\n")
    model_with_data.import_annotations(csv, description="BAD")
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 2
    assert list(annots.description) == ["BAD", "BAD"]
    np.testing.assert_allclose(annots.onset, [1.0, 5.0])
    np.testing.assert_allclose(annots.duration, [0.5, 1.0])


def test_import_annotations_no_type_column_default_description(
    model_with_data, tmp_path
):
    """A two-column file without a supplied description defaults to 'annotation'."""
    csv = tmp_path / "no_type.csv"
    with open(csv, "w") as f:
        f.write("onset,duration\n")
        f.write("1.0,0.5\n")
    model_with_data.import_annotations(csv, description=None)
    annots = model_with_data.current["data"].annotations
    assert annots.description[0] == "annotation"


def test_import_annotations_in_samples(model_with_data, tmp_path):
    """When unit='samples', onset and duration are divided by sfreq."""
    fs = model_with_data.current["data"].info["sfreq"]  # 256 Hz
    csv = tmp_path / "samples.csv"
    _write_annotations_csv(csv, [("BAD", int(1.0 * fs), int(0.5 * fs))])
    model_with_data.import_annotations(csv, unit="samples")
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 1
    np.testing.assert_allclose(annots.onset, [1.0], rtol=1e-6)
    np.testing.assert_allclose(annots.duration, [0.5], rtol=1e-6)


def test_import_annotations_in_samples_no_type_column(model_with_data, tmp_path):
    """unit='samples' works with two-column files as well."""
    fs = model_with_data.current["data"].info["sfreq"]
    csv = tmp_path / "samples_no_type.csv"
    with open(csv, "w") as f:
        f.write("onset,duration\n")
        f.write(f"{int(2.0 * fs)},{int(1.0 * fs)}\n")
    model_with_data.import_annotations(csv, description="STIM", unit="samples")
    annots = model_with_data.current["data"].annotations
    assert len(annots) == 1
    assert annots.description[0] == "STIM"
    np.testing.assert_allclose(annots.onset, [2.0], rtol=1e-6)
    np.testing.assert_allclose(annots.duration, [1.0], rtol=1e-6)


@pytest.fixture
def model_two_datasets(edf_files):
    """Model with two EDF files loaded (indices 0 and 1)."""
    model = Model()
    for path in edf_files[:2]:
        model.load(path)
    model.index = 0
    return model


def test_evict_reload_reuses_cache(model_two_datasets):
    """Eviction writes a cache that reload and later eviction can reuse."""
    model = model_two_datasets
    model.evict_dataset(0)

    assert model.data[0]["data"] is None
    cache = model.data[0]["_cache_path"]
    assert cache is not None
    assert Path(cache).exists()

    model.reload_dataset(0)
    assert model.data[0]["data"] is not None
    assert model.data[0]["_cache_path"] == cache

    model.evict_dataset(0)
    assert model.data[0]["data"] is None
    assert model.data[0]["_cache_path"] == cache


def test_cache_invalidated_after_modify(model_two_datasets):
    """Modifying a reloaded dataset invalidates the cache path."""
    model = model_two_datasets
    model.evict_dataset(0)
    model.reload_dataset(0)
    old_cache = model.data[0]["_cache_path"]

    model.index = 0
    model.crop(0, 5)  # modifying op — invalidates cache

    assert model.current["_cache_path"] is None
    # old temp file is kept on disk (MNE holds a reference to it); cleanup() removes it
    assert Path(old_cache).exists()

    # a fresh eviction now must write a new cache
    model.evict_dataset(0)
    new_cache = model.data[0]["_cache_path"]
    assert new_cache is not None
    assert new_cache != old_cache
    assert Path(new_cache).exists()


def test_cleanup_removes_temp_files(model_two_datasets):
    """cleanup() deletes all temporary cache files."""
    model = model_two_datasets
    model.evict_dataset(0)
    cache = model.data[0]["_cache_path"]
    assert Path(cache).exists()

    model.cleanup()

    assert not Path(cache).exists()
    assert len(model._temp_files) == 0


def test_nbytes_skips_evicted_datasets(model_two_datasets):
    """nbytes does not crash when some datasets are evicted."""
    model = model_two_datasets
    full_bytes = model.nbytes
    model.evict_dataset(0)
    # nbytes should equal only the in-memory dataset
    assert model.nbytes < full_bytes
    assert model.nbytes > 0


def test_duplicate_does_not_share_parent_cache(model_two_datasets):
    """Child dataset gets its own cache path, not the parent's."""
    model = model_two_datasets
    model.index = 0

    # evict then reload so the parent has a valid _cache_path
    model.evict_dataset(0)
    model.reload_dataset(0)
    parent_cache = model.data[0]["_cache_path"]
    assert parent_cache is not None

    # duplicate: child must not inherit the parent's cache path
    model.duplicate_data()
    child_index = model.index
    assert model.data[child_index]["_cache_path"] is None

    # deleting parent removes its cache file; child must still be evictable/reloadable
    parent_index = child_index - 1
    model._cleanup_dataset_cache(model.data[parent_index])
    assert not Path(parent_cache).exists()

    model.evict_dataset(child_index)
    new_child_cache = model.data[child_index]["_cache_path"]
    assert new_child_cache is not None
    assert new_child_cache != parent_cache
    assert Path(new_child_cache).exists()

    model.reload_dataset(child_index)
    assert model.data[child_index]["data"] is not None


def test_set_annotations_after_crop_keeps_onsets():
    """Editing annotations of cropped data does not shift them."""
    info = mne.create_info(["EEG 001"], 100, ch_types="eeg")
    raw = mne.io.RawArray(np.zeros((1, 3000)), info)
    raw.set_meas_date(1_700_000_000)
    raw.set_annotations(Annotations([15.0, 20.0], [1.0, 1.0], ["A", "B"]))
    raw.crop(10, None)
    model = Model()
    model.insert_data({"name": "Cropped", "data": raw, "_cache_path": None})
    annotations = raw.annotations

    model.set_annotations(
        annotations.onset.tolist(),
        annotations.duration.tolist(),
        ["C", "B"],
        row_ids=[0, 1],
    )

    np.testing.assert_allclose(raw.annotations.onset, [15.0, 20.0])
    assert raw.annotations.description.tolist() == ["C", "B"]


def test_history_header_imports():
    """The History of a new model starts with imports that exist."""
    exec("\n".join(Model().history), {})  # noqa: S102


@pytest.mark.parametrize("with_nan", [False, True])
def test_resample_events(edf_files, with_nan):
    """Test that events keep their time and that the history reproduces them."""
    model = Model()
    model.load(edf_files[0])
    raw = model.current["data"]
    if with_nan:
        raw._data[0, 500:510] = np.nan
    events = np.array([[256, 0, 1], [1000, 0, 2], [2560, 0, 1]])
    model.set_events(events)
    before = raw.copy()
    before.events = events.copy()

    model.resample(64)

    np.testing.assert_array_equal(
        model.current["events"], [[64, 0, 1], [250, 0, 2], [640, 0, 1]]
    )
    np.testing.assert_array_equal(events[:, 0], [256, 1000, 2560])
    namespace = {"data": before, "np": np, "resample_with_nan": resample_with_nan}
    exec("\n".join(model.history[-2:]), namespace)  # noqa: S102
    np.testing.assert_array_equal(before.events, model.current["events"])
    np.testing.assert_array_equal(before.get_data(), raw.get_data())
