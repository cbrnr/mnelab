# © MNELAB developers
#
# License: BSD (3-clause)

import multiprocessing as mp
import os
import tempfile
from collections import Counter, defaultdict
from copy import deepcopy
from functools import wraps
from os.path import getsize
from pathlib import Path

import mne
import numpy as np
from mnextend import (
    read_epochs,
    read_raw,
    remove_line_noise,
    run_iclabel,
    split_name_ext,
    write_epochs,
    write_raw,
)
from mnextend.io.readers import raw_readers

from mnelab.pipeline import (
    FILE_IMPORTS,
    LINE_NOISE_DEFAULTS,
    pipeline_step,
    resolve_file_spec,
    serialize_import,
    serialize_montage,
    validate_for_data,
)
from mnelab.utils import Montage, count_locations, resample_with_nan
from mnelab.utils.marker_history import annotations_history, events_history


class LabelsNotFoundError(Exception):
    pass


class InvalidBadChannelsError(Exception):
    pass


class InvalidAnnotationsError(Exception):
    pass


def read_bad_channels(fname):
    """Read bad channel names from a CSV file."""
    try:
        with open(fname) as file:
            content = file.read()
    except UnicodeDecodeError:
        raise InvalidBadChannelsError(
            "The file contains binary data and cannot be read as CSV."
        )
    lines = [line for line in content.splitlines() if line.strip()]
    if len(lines) > 1:
        raise InvalidBadChannelsError(
            "Invalid bad channels file (expected a single line with a "
            "comma-separated list of channel labels)."
        )
    bads = [label.strip() for label in content.replace(" ", "").split(",")]
    bads = [label for label in bads if label]
    if not bads:
        raise InvalidBadChannelsError("The file does not contain any channel labels.")
    return bads


def read_imported_events(fname):
    """Read event rows and the CSV merge behavior from a file."""
    if fname.lower().endswith(".csv"):
        pos, desc = [], []
        with open(fname) as file:
            file.readline()
            for line in file:
                p, d = (int(token.strip()) for token in line.split(","))
                pos.append(p)
                desc.append(d)
        events = np.column_stack((pos, desc))
        events = np.insert(events, 1, 0, axis=1)
        merge = True
    elif fname.lower().endswith(".fif"):
        events = mne.read_events(fname)
        merge = False
    else:
        raise ValueError(f"Unsupported event file: {fname}")
    return {"events": events.tolist(), "merge": merge}


def read_imported_annotations(fname, types=None, description=None):
    """Read selected annotation rows in their original file units."""
    rows = []
    try:
        with open(fname) as file:
            header = file.readline().strip()
            has_type_col = header == "type,onset,duration"
            if not has_type_col and header != "onset,duration":
                raise InvalidAnnotationsError(
                    "Invalid annotations file (expected header: "
                    "'type,onset,duration' or 'onset,duration')."
                )
            for line in file:
                annot = line.split(",")
                if has_type_col:
                    if len(annot) < 3:
                        continue
                    desc = annot[0].strip()
                    onset_str, duration_str = annot[1:3]
                else:
                    if len(annot) < 2:
                        continue
                    desc = description if description is not None else "annotation"
                    onset_str, duration_str = annot[:2]
                if types is not None and desc not in types:
                    continue
                try:
                    onset = float(onset_str.strip())
                    duration = float(duration_str.strip())
                except ValueError:
                    raise InvalidAnnotationsError(
                        "One or more annotations have invalid onset or duration values."
                    )
                rows.append([desc, onset, duration])
    except InvalidAnnotationsError:
        raise
    except UnicodeDecodeError:
        raise InvalidAnnotationsError(
            "The file contains binary data and cannot be read as CSV."
        )
    return rows


class AddReferenceError(Exception):
    pass


def _fit_ica(data, n_components, method, fit_params, exclude_bad_segments):
    """Fit ICA on a dataset in this process or a worker process."""
    ica = mne.preprocessing.ICA(
        n_components=n_components, method=method, fit_params=fit_params
    )
    return ica.fit(data, reject_by_annotation=exclude_bad_segments)


class _ICAJob:
    """Keep an ICA worker and its fitting settings together."""

    def __init__(self, pool, result, settings):
        self.pool = pool
        self.result = result
        self.settings = settings

    def cancel(self):
        """Stop a running ICA fit."""
        self.pool.terminate()
        self.pool.join()

    def get(self):
        """Return the fitted ICA and release the worker."""
        try:
            return self.result.get()
        finally:
            self.pool.join()


def data_changed(_func=None, *, invalidate_cache=True):
    """Call view.data_changed() after f(), optionally invalidating cache."""

    def decorator(f):
        @wraps(f)
        def wrapper(self, *args, **kwargs):
            if invalidate_cache and self.current is not None:
                self._invalidate_cache()
            if self.view is not None:
                result = f(self, *args, **kwargs)
                self.view.data_changed()
            else:
                result = f(self, *args, **kwargs)
            return result

        return wrapper

    if _func is not None:
        return decorator(_func)
    return decorator


class Model:
    """Data model for MNELAB."""

    def __init__(self):
        self.view = None  # current view
        self.data = []  # list of data sets
        self.index = -1  # index of currently active data set
        self._next_id = 1  # monotonically increasing dataset ID counter
        self._temp_files = set()  # paths of temporary .fif cache files
        self._replaying_pipeline = False
        self.log = []  # captured MNE log messages
        self.history = [
            "from copy import deepcopy",
            "import mne",
            "from mnextend import read_raw, remove_line_noise, run_iclabel",
            "from mnelab.utils import annotations_between_events, resample_with_nan",
            "import numpy as np",
            (
                "from mnelab.utils import ("
                "find_bad_epochs_amplitude,"
                "find_bad_epochs_autoreject,"
                "find_bad_epochs_kurtosis,"
                "find_bad_epochs_ptp,"
                ")"
            ),
            "",
            "datasets = []",
        ]

    def mark_pipeline_unsupported(self, operation):
        """Keep a derived pipeline from silently omitting an operation."""
        self.current.setdefault("pipeline_steps", []).append(
            {"op": operation, "unsupported": True}
        )

    @data_changed(invalidate_cache=False)
    def insert_data(self, dataset, parent_id=None):
        """Insert data set after current index."""
        dataset["id"] = self._next_id
        dataset["parent_id"] = parent_id
        self._next_id += 1
        self.index += 1
        self.data.insert(self.index, dataset)
        self.history.append(f"datasets.insert({self.index}, data)")

    @data_changed(invalidate_cache=False)
    def update_data(self, dataset):
        """Update/overwrite data set at current index."""
        self.current = dataset

    @data_changed(invalidate_cache=False)
    def remove_data(self, index=-1):
        """Remove data set at current index."""
        if index == -1:
            index = self.index

        self._cleanup_dataset_cache(self.data[index])
        self.data.pop(index)
        self.history.append(f"datasets.pop({index})")

        if self.index >= len(self.data):  # if last entry was removed
            self.index = len(self.data) - 1  # reset index to last entry

    @data_changed(invalidate_cache=False)
    def duplicate_data(self):
        """Duplicate current data set."""
        parent_id = self.current["id"]
        self.insert_data(deepcopy(self.current), parent_id=parent_id)
        self.history[-1] = self.history[-1][:-5] + "deepcopy(data))"
        self.history.append(f"data = datasets[{self.index}]")
        self.current["fname"] = None
        self.current["ftype"] = None
        self.current["_cache_path"] = None  # don't share the parent's cache file

    @property
    def names(self):
        """Return list of all data set names."""
        return [item["name"] for item in self.data]

    @property
    def nbytes(self):
        """Return size (in bytes) of all data sets."""
        return sum(
            item["data"].get_data().nbytes
            for item in self.data
            if item["data"] is not None
        )

    @property
    def current(self):
        """Return current data set."""
        if self.index > -1:
            return self.data[self.index]
        return None

    @current.setter
    def current(self, value):
        self.data[self.index] = value

    def __len__(self):
        """Return number of data sets."""
        return len(self.data)

    def find_index_by_id(self, dataset_id):
        """Return the list index of the dataset with the given stable ID."""
        for i, dataset in enumerate(self.data):
            if dataset["id"] == dataset_id:
                return i
        return -1

    def find_descendants(self, dataset_id):
        """Return all datasets that are direct or indirect children of dataset_id."""
        descendants = []
        queue = [dataset_id]
        while queue:
            cur = queue.pop(0)
            for ds in self.data:
                if ds["parent_id"] == cur:
                    descendants.append(ds)
                    queue.append(ds["id"])
        return descendants

    @data_changed(invalidate_cache=False)
    def remove_data_cascade(self, dataset_id):
        """Remove a dataset and all its descendants."""
        ids_to_remove = set()
        queue = [dataset_id]
        while queue:
            cur = queue.pop(0)
            ids_to_remove.add(cur)
            queue.extend(ds["id"] for ds in self.data if ds["parent_id"] == cur)
        # remove from highest index to lowest to keep earlier indices valid
        indices = sorted(
            [i for i, ds in enumerate(self.data) if ds["id"] in ids_to_remove],
            reverse=True,
        )
        for i in indices:
            self._cleanup_dataset_cache(self.data[i])
            self.data.pop(i)
            self.history.append(f"datasets.pop({i})")
        if self.index >= len(self.data):
            self.index = len(self.data) - 1

    @data_changed(invalidate_cache=False)
    def load_data(self, data, fname, name=None):
        """Load a Raw or Epochs object as a new dataset.

        Parameters
        ----------
        data : mne.io.Raw | mne.Epochs
            The data object to load.
        fname : str
            The file path.
        name : str, optional
            Custom name for the dataset. If None, uses the filename.
        """
        fname = str(Path(fname).resolve().as_posix())
        fsize = getsize(fname) / 1024**2  # convert to MB
        if name is None:
            name, ext = split_name_ext(fname, raw_readers)
        else:
            _, ext = split_name_ext(fname, raw_readers)
        if isinstance(data, mne.BaseEpochs):
            dtype = "epochs"
            events = data.events
            # invert event_id from {label: id} to {id: label} for event_mapping
            event_mapping = defaultdict(str, {v: k for k, v in data.event_id.items()})
        else:
            dtype = "raw"
            events = np.empty((0, 3), dtype=int)
            event_mapping = defaultdict(str)
        dig_montage = data.get_montage()
        montage = (
            Montage(dig_montage, "Custom", embedded=True)
            if dig_montage is not None
            else None
        )
        self.insert_data(
            defaultdict(
                lambda: None,
                name=name,
                fname=fname,
                source_fname=fname,
                ftype=ext.upper()[1:],
                fsize=fsize,
                data=data,
                dtype=dtype,
                montage=montage,
                events=events,
                event_mapping=event_mapping,
                pipeline_steps=[],
                _cache_path=None,
            )
        )
        if dtype == "raw":
            data.events = events
            self.history.append("data.events = np.empty((0, 3), dtype=int)")

    @data_changed(invalidate_cache=False)
    def load(self, fname, *args, **kwargs):
        """Load data set from file."""
        fname = str(Path(fname).resolve().as_posix())
        try:
            data = read_raw(fname, *args, **kwargs, preload=True)
        except ValueError as e:
            try:
                data = read_epochs(fname, *args, **kwargs, preload=True)
            except ValueError:
                raise e
            self.history.append(
                f'data = read_epochs("{fname}", preload=True)'.replace("'", '"')
            )
        else:
            argstr = ", " + f"{', '.join(f'{v}' for v in args)}" if args else ""
            if kwargs:
                kwargstr = (
                    ", " + f"{', '.join(f'{k}={v!r}' for k, v in kwargs.items())}"
                )
            else:
                kwargstr = ""
            self.history.append(
                f'data = read_raw("{fname}"{argstr}{kwargstr}, preload=True)'.replace(
                    "'", '"'
                )
            )
        name, _ = split_name_ext(fname, raw_readers)
        self.load_data(data, fname, name=name)

    @data_changed
    @pipeline_step
    def find_events(
        self,
        stim_channel,
        consecutive=True,
        initial_event=False,
        mask=None,
        min_duration=0,
        shortest_event=0,
    ):
        """Find events in raw data."""
        events = mne.find_events(
            self.current["data"],
            stim_channel=stim_channel,
            consecutive=consecutive,
            initial_event=initial_event,
            mask=mask,
            min_duration=min_duration,
            shortest_event=shortest_event,
        )
        if events.shape[0] > 0:  # if events were found
            self.current["events"] = events
            self.current["data"].events = events
            hist = "data.events = mne.find_events(data"
            hist += f", stim_channel={stim_channel!r}"
            if consecutive != "increasing":
                hist += f", consecutive={consecutive!r}"
            if initial_event:
                hist += f", initial_event={initial_event!r}"
            if mask is not None:
                hist += f", mask={mask!r}"
            if min_duration > 0:
                hist += f", min_duration={min_duration!r}"
            if shortest_event != 2:
                hist += f", shortest_event={shortest_event!r}"
            hist += ")"
            self.history.append(hist)

    @data_changed
    @pipeline_step
    def events_from_annotations(self):
        """Convert annotations to events."""
        events, mapping = mne.events_from_annotations(self.current["data"])
        if events.shape[0] > 0:
            # swap mapping for annotations from {str: int} to {int: str}
            mapping = {v: k for k, v in mapping.items()}
            self.current["events"] = events
            self.current["data"].events = events
            self.current["event_mapping"] = mapping
            self.history.append("data.events, _ = mne.events_from_annotations(data)")

    @data_changed
    @pipeline_step
    def annotations_from_events(self):
        """Convert events to annotations."""
        unique_events = {
            int(v): str(v) for v in np.unique(self.current["events"][:, 2])
        }
        event_mapping = {
            k: v for k, v in self.current.get("event_mapping").items() if v
        }
        mapping = {**unique_events, **event_mapping}
        annots = mne.annotations_from_events(
            self.current["events"],
            self.current["data"].info["sfreq"],
            event_desc=mapping,
        )
        if len(annots) > 0:
            annots = mne.Annotations(
                onset=annots.onset,
                duration=annots.duration,
                description=annots.description,
                orig_time=self.current["data"].annotations.orig_time,
            )
            self.current["data"].set_annotations(
                self.current["data"].annotations + annots
            )
            hist = (
                'annots = mne.annotations_from_events(data.events, data.info["sfreq"]'
            )
            if mapping is not None:
                hist += f", event_desc={mapping}"
            hist += ")\n"
            hist += "data.set_annotations(data.annotations + annots)"
            self.history.append(hist)

    def export_data(self, fname):
        """Export data to file."""
        if isinstance(self.current["data"], mne.BaseEpochs):
            write_epochs(fname, self.current["data"])
        else:
            write_raw(fname, self.current["data"])

    def export_bads(self, fname):
        """Export bad channels info to a CSV file."""
        with open(fname, "w") as f:
            f.write(",".join(self.current["data"].info["bads"]))

    def export_events(self, fname):
        """Export events to a CSV file."""
        np.savetxt(
            fname,
            self.current["events"][:, [0, 2]],
            fmt="%d",
            delimiter=",",
            header="pos,type",
            comments="",
        )

    def export_annotations(self, fname, types=None):
        """Export annotations to a CSV file.

        Parameters
        ----------
        fname : str
            Destination file path.
        types : list of str or None
            Annotation types (descriptions) to export.  If `None`, all types are
            exported.
        """
        annots = self.current["data"].annotations
        with open(fname, "w") as f:
            f.write("type,onset,duration\n")
            for desc, onset, duration in zip(
                annots.description, annots.onset, annots.duration
            ):
                if types is None or desc in types:
                    f.write(",".join([desc, str(onset), str(duration)]))
                    f.write("\n")

    def export_ica(self, fname):
        """Export ICA solution to file."""
        self.current["ica"].save(fname, overwrite=True)

    @data_changed
    @pipeline_step(serialize=serialize_import)
    def import_bads(self, fname):
        """Import bad channels info from a CSV file."""
        bads = read_bad_channels(fname)
        self._set_bad_channels(bads)
        return bads

    def _set_bad_channels(self, bads):
        """Apply imported bad channel names to the current dataset."""
        unknown = sorted(set(bads) - set(self.current["data"].info["ch_names"]))
        if unknown:
            preview = ", ".join(unknown[:10])
            if len(unknown) > 10:
                preview += f", … ({len(unknown) - 10} more)"
            raise LabelsNotFoundError(
                "The following imported channel labels are not contained in the "
                "data: " + preview
            )
        self.current["data"].info["bads"] = bads
        self.history.append(f'data.info["bads"] = {bads}')

    @data_changed
    @pipeline_step(serialize=serialize_import)
    def import_events(self, fname):
        """Import events from a CSV or FIF file."""
        payload = read_imported_events(fname)
        self._set_imported_events(payload)
        return payload

    def _set_imported_events(self, payload):
        """Add CSV events or replace events from a FIF snapshot."""
        events = np.asarray(payload["events"], dtype=int).reshape(-1, 3)
        if payload["merge"] and self.current["events"] is not None:
            events = np.vstack((self.current["events"], events))
            events = np.unique(events, axis=0)
        self.current["events"] = events
        self.current["data"].events = self.current["events"]
        self.history.append(
            f"data.events = np.array({self.current['events'].tolist()}, dtype=int)"
        )

    @data_changed
    @pipeline_step(serialize=serialize_import)
    def import_annotations(self, fname, types=None, description=None, unit="seconds"):
        """Import annotations from a CSV file.

        Parameters
        ----------
        fname : str
            Source file path.
        types : list of str or None
            Annotation types to import. `None` imports all types.
        description : str or None
            Label assigned to every annotation when the file has no type column. Ignored
            when the type column is present.
        unit : str
            `"seconds"` (default) or `"samples"`. When `"samples"`, onset and duration
            values are divided by `sfreq` to convert them to seconds.
        """
        rows = read_imported_annotations(fname, types, description)
        self._set_imported_annotations(rows, unit)
        return rows

    def _set_imported_annotations(self, rows, unit):
        """Add imported annotation rows using the target sampling frequency."""
        descs, onsets, durations = [], [], []
        fs = self.current["data"].info["sfreq"]
        for desc, onset, duration in rows:
            if unit == "samples":
                onset /= fs
                duration /= fs
            if onset > self.current["data"].n_times / fs:
                raise InvalidAnnotationsError(
                    "One or more annotations are outside the data range."
                )
            descs.append(desc)
            onsets.append(onset)
            durations.append(duration)
        existing = self.current["data"].annotations
        new = mne.Annotations(onsets, durations, descs, orig_time=existing.orig_time)
        self.current["data"].set_annotations(existing + new)
        self.history.append(
            "data.set_annotations(data.annotations + mne.Annotations("
            f"{onsets}, {durations}, {descs}, orig_time=data.annotations.orig_time))"
        )

    @data_changed
    @pipeline_step(serialize=serialize_import)
    def import_ica(self, fname):
        """Import ICA solution from file."""
        self.current["ica"] = mne.preprocessing.read_ica(fname)
        self.current["iclabel"] = None
        self.history.append(f"ica = mne.preprocessing.read_ica({fname!r})")

    def get_info(self):
        """Get basic information on current data set.

        Returns
        -------
        info : dict
            Dictionary with information on current data set.
        """
        if self.current["data"] is None:
            self.reload_dataset(self.index)
        data = self.current["data"]
        fname = self.current["fname"]
        ftype = self.current["ftype"]
        fsize = self.current["fsize"]
        dtype = self.current["dtype"].capitalize()
        reference = self.current["reference"]
        events = self.current["events"]
        montage = self.current["montage"]
        ica = self.current["ica"]

        fs = data.info["sfreq"]
        n_samples = len(data.times)
        samples = f"{n_samples:,}".replace(",", "\u2009")

        seconds = n_samples / fs
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        hours, minutes = int(hours), int(minutes)
        if hours > 0:
            length = f"{hours}\u2009h {minutes}\u2009m {seconds:.3g}\u2009s"
        elif minutes > 0:
            length = f"{minutes}\u2009m {seconds:.3g}\u2009s"
        else:
            length = f"{seconds:.3g}\u2009s"

        if self.current["dtype"] == "epochs":  # add epoch count
            length = f"{self.current['data'].events.shape[0]} x {length}"
            samples = f"{self.current['data'].events.shape[0]} x {samples}"

        if data.info["bads"]:
            nbads = len(data.info["bads"])
            nchan = f"{data.info['nchan']} ({nbads} bad)"
        else:
            nchan = data.info["nchan"]
        chans = Counter(
            [mne.channel_type(data.info, i) for i in range(data.info["nchan"])]
        )
        # sort by channel type (always move "stim" to end of list)
        chans = sorted(dict(chans).items(), key=lambda x: (x[0] == "stim", x[0]))
        chans = ", ".join([" ".join([str(v), k.upper()]) for k, v in chans])

        if events is not None and events.shape[0] > 0:
            unique, counts = np.unique(events[:, 2], return_counts=True)
            events = f"{events.shape[0]} ("
            if len(unique) < 8:
                events += ", ".join([f"{u}: {c}" for u, c in zip(unique, counts)])
            elif 8 <= len(unique) <= 12:
                events += ", ".join([f"{u}" for u in unique])
            else:
                first = ", ".join([f"{u}" for u in unique[:6]])
                last = ", ".join([f"{u}" for u in unique[-6:]])
                events += f"{first}, ..., {last}"
            events += ")"
        else:
            events = "–"

        if isinstance(reference, list):
            reference = ",".join(reference)

        locations = count_locations(self.current["data"].info)

        if montage is None and not locations:
            montage_text = "–"
        elif montage is None and locations:
            montage_text = f"custom ({locations}/{data.info['nchan']} locations)"
        else:
            montage_text = (
                f"{montage.name} ({locations}/{data.info['nchan']} locations)"
            )
        if ica is not None:
            method = ica.method.title()
            if method == "Fastica":
                method = "FastICA"
            n_active = ica.n_components_ - len(ica.exclude)
            ica = f"{method} ({n_active}/{ica.n_components_} components)"
        else:
            ica = "–"

        size_disk = f"{fsize:.2f}\u2009MB" if fname else "–"

        if hasattr(data, "annotations") and data.annotations is not None:
            annots = len(data.annotations.description)
            if annots == 0:
                annots = "–"
        else:
            annots = "–"
        return {
            "File Name": fname if fname else "–",
            "File Type": ftype.removesuffix(".GZ") if ftype else "–",
            "Data Type": dtype,
            "Size on Disk": size_disk,
            "Size in Memory": f"{data.get_data().nbytes / 1024**2:.2f}\u2009MB",
            "Channels": f"{nchan} (" + chans + ")",
            "Samples": samples,
            "Sampling Frequency": f"{fs:.6g}\u2009Hz",
            "Length": length,
            "Events": events,
            "Annotations": annots,
            "Reference": reference if reference else "–",
            "Montage": montage_text,
            "ICA": ica,
        }

    @data_changed
    @pipeline_step
    def pick_channels(self, picks):
        self.current["data"] = self.current["data"].pick(picks)
        self.current["name"] += " (channels picked)"
        self.history.append(f"data.pick({picks})")

    @data_changed
    @pipeline_step
    def set_channel_properties(self, bads=None, names=None, types=None):
        if bads != self.current["data"].info["bads"]:
            self.current["data"].info["bads"] = bads
            self.history.append(f"data.info['bads'] = {bads}")
        if names:
            mne.rename_channels(self.current["data"].info, names)
            self.history.append(f"mne.rename_channels(data.info, {names})")
        if types:
            self.current["data"].set_channel_types(types)
            self.history.append(f"data.set_channel_types({types})")

    @data_changed
    @pipeline_step(unsupported=True)
    def rename_channels(self, mapping, history_mapping):
        old_names = self.current["data"].info["ch_names"]
        if all(mapping(name) == name for name in old_names):
            return
        mne.rename_channels(self.current["data"].info, mapping)
        self.history.append(f"mne.rename_channels(data.info, {history_mapping})")

    @data_changed
    @pipeline_step(serialize=serialize_montage)
    def set_montage(
        self,
        montage,
        match_case=False,
        match_alias=False,
        on_missing="raise",
    ):
        self.current["montage"] = montage
        self.current["data"].set_montage(
            montage=montage.montage if montage is not None else None,
            match_case=match_case,
            match_alias=match_alias,
            on_missing=on_missing,
        )
        if self.current["ica"] is not None:
            self.current["ica"].info.set_montage(
                montage=montage.montage if montage is not None else None,
                match_case=match_case,
                match_alias=match_alias,
                on_missing="ignore",
            )
        if montage is None:
            self.history.append("data.set_montage(None)")
        else:
            if montage.path is not None:
                self.history.append(
                    f"montage = mne.channels.read_custom_montage({str(montage.path)!r})"
                )
            elif (
                not montage.embedded
                and montage.name in mne.channels.get_builtin_montages()
            ):
                self.history.append(
                    f"montage = mne.channels.make_standard_montage({montage.name!r})"
                )
            else:
                positions = serialize_montage(
                    {
                        "montage": montage,
                        "match_case": match_case,
                        "match_alias": match_alias,
                        "on_missing": on_missing,
                    }
                )["montage_positions"]
                self.history.append(
                    f"montage = mne.channels.make_dig_montage(**{positions!r})"
                )
            self.history.append(
                f"data.set_montage(montage, match_case={match_case}, "
                f"match_alias={match_alias}, on_missing={on_missing!r})"
            )
            self.current["iclabel"] = None

    @data_changed
    @pipeline_step
    def filter(self, lower=None, upper=None, notch=None):
        """Apply filters to the current data based on provided parameters."""
        if lower is not None and upper is not None:  # bandpass filter
            self.current["data"].filter(lower, upper)
            self.current["name"] += f" ({lower}-{upper}\u2009Hz)"
            self.history.append(f"data.filter({lower}, {upper})")
        elif lower is not None:  # highpass filter
            self.current["data"].filter(lower, None)
            self.current["name"] += f" (>{lower}\u2009Hz)"
            self.history.append(f"data.filter({lower}, None)")
        elif upper is not None:  # lowpass filter
            self.current["data"].filter(None, upper)
            self.current["name"] += f" (<{upper}\u2009Hz)"
            self.history.append(f"data.filter(None, {upper})")
        elif notch is not None:  # notch filter
            self.current["data"].notch_filter(notch)
            self.current["name"] += f" (notch {notch}\u2009Hz)"
            self.history.append(f"data.notch_filter({notch})")

    @data_changed
    @pipeline_step
    def remove_line_noise(
        self,
        line_freq,
        include_harmonics=LINE_NOISE_DEFAULTS["include_harmonics"],
        window_length=LINE_NOISE_DEFAULTS["window_length"],
        overlap=LINE_NOISE_DEFAULTS["overlap"],
        freq_tolerance=LINE_NOISE_DEFAULTS["freq_tolerance"],
        skip_by_annotation=LINE_NOISE_DEFAULTS["skip_by_annotation"],
    ):
        """Remove line noise from the current data."""
        options = {
            "include_harmonics": include_harmonics,
            "window_length": window_length,
            "overlap": overlap,
            "freq_tolerance": freq_tolerance,
            "skip_by_annotation": list(skip_by_annotation),
        }
        remove_line_noise(self.current["data"], line_freq, **options)
        self.current["name"] += " (line noise removed)"
        # only list options that differ from the MNEXTEND defaults
        arguments = "".join(
            f", {key}={value!r}"
            for key, value in options.items()
            if value != LINE_NOISE_DEFAULTS[key]
        )
        self.history.append(f"remove_line_noise(data, {line_freq}{arguments})")

    @data_changed
    @pipeline_step
    def resample(self, sfreq):
        old_sfreq = self.current["data"].info["sfreq"]
        has_nan = resample_with_nan(self.current["data"], sfreq)
        self.current["name"] += f" ({sfreq}\u2009Hz)"
        # plain resampling would spread NaN over all samples
        func = "resample_with_nan(data, " if has_nan else "data.resample("
        self.history.append(f"{func}{sfreq})")
        events = self.current["events"]
        if self.current["dtype"] == "raw" and events is not None and len(events) > 0:
            events = events.copy()
            events[:, 0] = np.round(events[:, 0] * sfreq / old_sfreq).astype(int)
            self.current["events"] = events
            self.current["data"].events = events
            self.history.append(
                "data.events[:, 0] = "
                f"np.round(data.events[:, 0] * {sfreq} / {old_sfreq}).astype(int)"
            )

    @data_changed
    @pipeline_step
    def crop(self, start, stop):
        self.current["data"].crop(start, stop)
        self.current["name"] += " (cropped)"
        self.history.append(f"data.crop({start}, {stop})")

    def apply_pipeline(self, steps):
        """Apply all steps to a copy and insert it only after they succeed."""
        if not steps:
            raise ValueError("The pipeline has no steps.")
        if any(step.get("unsupported") for step in steps):
            raise ValueError("Remove operations that cannot be replayed first.")
        parent_id = self.current["id"]
        source_fname = self.current.get("source_fname") or self.current.get("fname")
        ancestor_id = self.current.get("parent_id")
        while source_fname is None and ancestor_id is not None:
            ancestor = next((d for d in self.data if d["id"] == ancestor_id), None)
            if ancestor is None:
                break
            source_fname = ancestor.get("source_fname") or ancestor.get("fname")
            ancestor_id = ancestor.get("parent_id")
        staged = Model()
        staged.data = [deepcopy(self.current)]
        staged.index = 0
        staged.history = []
        staged._replaying_pipeline = True
        staged.current["source_fname"] = source_fname
        embedded_montage = staged.current["montage"]
        if embedded_montage is not None and not embedded_montage.embedded:
            embedded_montage = None
        staged.current["fname"] = None
        staged.current["ftype"] = None
        staged.current["_cache_path"] = None
        for number, step in enumerate(steps, 1):
            try:
                op = validate_for_data(
                    step, staged.current["data"], staged.current["dtype"]
                )
                params = deepcopy(step["params"])
                if op == "epoch_data" and params["baseline"] is not None:
                    params["baseline"] = tuple(params["baseline"])
                if op == "crop" and params["start"] is None:
                    params["start"] = 0
                handled = False
                if op in FILE_IMPORTS:
                    file_spec = params.pop("file")
                    if file_spec["mode"] == "embedded":
                        data = file_spec["data"]
                        if op == "import_bads":
                            staged._set_bad_channels(data)
                        elif op == "import_events":
                            staged._set_imported_events(data)
                        else:
                            staged._set_imported_annotations(data, params["unit"])
                        handled = True
                    else:
                        params["fname"] = str(
                            resolve_file_spec(file_spec, source_fname)
                        )
                if op == "set_montage":
                    name = params.pop("montage_name")
                    positions = params.pop("montage_positions")
                    if positions == "embedded":
                        if embedded_montage is None:
                            raise ValueError("Target dataset has no embedded montage.")
                        montage = embedded_montage
                    elif isinstance(positions, dict) and "file" in positions:
                        path = resolve_file_spec(positions["file"], source_fname)
                        montage = Montage(
                            mne.channels.read_custom_montage(path), path.name, path
                        )
                    elif positions is None:
                        montage = (
                            Montage(mne.channels.make_standard_montage(name), name)
                            if name is not None
                            else None
                        )
                    else:
                        montage = Montage(
                            mne.channels.make_dig_montage(**positions),
                            name,
                        )
                    params["montage"] = montage
                if op == "apply_ica" and staged.current["ica"] is None:
                    raise ValueError("Import an ICA solution before applying ICA.")
                if not handled:
                    getattr(staged, op)(**params)
                staged.current.setdefault("pipeline_steps", []).append(deepcopy(step))
                if (
                    op == "set_montage"
                    and montage is not None
                    and not count_locations(staged.current["data"].info)
                ):
                    raise ValueError("No channel locations match the montage.")
            except Exception as error:
                raise ValueError(f"Step {number} failed: {error}") from error
        staged.current["name"] += " (pipeline)"
        self.insert_data(staged.current, parent_id=parent_id)
        self.history[-1] = f"datasets.insert({self.index}, deepcopy(data))"
        self.history.append(f"data = datasets[{self.index}]")
        for entry in staged.history:
            self.history.append(entry)

    def get_compatibles(self):
        """Return indices and names of datasets compatible with the current one.

        Checks which datasets can be appended to the current dataset.

        Returns
        -------
        list of tuple of (int, str)
            Indices and names of compatible datasets.
        """
        compatibles = []
        data = self.current["data"]
        for idx, d in enumerate(self.data):
            if idx == self.index:  # skip current dataset
                continue
            if d["dtype"] not in ("raw", "epochs"):
                continue
            if d["dtype"] != self.current["dtype"]:
                continue
            d_info = d["data"].info if d["data"] is not None else d["_evict_info"]
            if d_info["nchan"] != data.info["nchan"]:
                continue
            if set(d_info["ch_names"]) != set(data.info["ch_names"]):
                continue
            if d_info["bads"] != data.info["bads"]:
                continue
            if not np.isclose(d_info["sfreq"], data.info["sfreq"]):
                continue
            if not np.isclose(d_info["highpass"], data.info["highpass"]):
                continue
            if not np.isclose(d_info["lowpass"], data.info["lowpass"]):
                continue
            if d["dtype"] == "raw":
                d_cals = d["data"]._cals if d["data"] is not None else d["_evict_cals"]
                if any(d_cals != data._cals):
                    continue
            if d["dtype"] == "epochs":
                if d["data"] is not None:
                    d_tmin = d["data"].tmin
                    d_tmax = d["data"].tmax
                    d_baseline = d["data"].baseline
                else:
                    d_tmin = d["_evict_tmin"]
                    d_tmax = d["_evict_tmax"]
                    d_baseline = d["_evict_baseline"]
                if d_tmin != data.tmin:
                    continue
                if d_tmax != data.tmax:
                    continue
                if d_baseline != data.baseline:
                    continue
            compatibles.append((idx, d["name"]))
        return compatibles

    @data_changed
    @pipeline_step(unsupported=True)
    def append_data(self, selected_idx):
        """Append the given raw data sets."""
        for idx in selected_idx:  # ensure all source datasets are in memory
            self.reload_dataset(idx)
        self.current["name"] += " (appended)"
        datasets = [self.current, *(self.data[idx] for idx in selected_idx)]
        data = [dataset["data"] for dataset in datasets]
        names = ", ".join(["data", *(f"datasets[{idx}]" for idx in selected_idx)])

        if self.current["dtype"] == "raw":
            self.current["data"], self.current["events"] = mne.concatenate_raws(
                data, events_list=[dataset["events"] for dataset in datasets]
            )
            self.current["data"].events = self.current["events"]
            self.history.append(
                f"data, data.events = mne.concatenate_raws([{names}], "
                f"events_list=[d.events for d in [{names}]])"
            )
        elif self.current["dtype"] == "epochs":
            self.current["data"] = mne.concatenate_epochs(data)
            self.current["events"] = self.current["data"].events
            self.history.append(f"data = mne.concatenate_epochs([{names}])")

    def start_ica(
        self, n_components, method, fit_params, exclude_bad_segments, callback
    ):
        """Fit ICA in a worker and call back when it finishes or fails."""
        settings = (n_components, method, fit_params, exclude_bad_segments)
        pool = mp.Pool(processes=1)
        try:
            result = pool.apply_async(
                _fit_ica,
                args=(self.current["data"], *settings),
                callback=callback,
                error_callback=callback,
            )
        except Exception:
            pool.terminate()
            pool.join()
            raise
        pool.close()
        return _ICAJob(pool, result, settings)

    def finish_ica(self, job):
        """Store a completed worker fit and mark it unavailable for replay."""
        n_components, method, fit_params, exclude_bad_segments = job.settings
        self.current["ica"] = job.get()
        self.current["iclabel"] = None
        self.mark_pipeline_unsupported("run_ica")
        self.history.append(
            "ica = mne.preprocessing.ICA("
            f"n_components={n_components}, method={method!r}, "
            f"fit_params={fit_params!r})"
        )
        self.history.append(
            f"ica.fit(inst=data, reject_by_annotation={exclude_bad_segments})"
        )

    @data_changed
    @pipeline_step
    def apply_ica(self):
        self.current["ica"].apply(self.current["data"])
        self.history.append(
            f"ica.apply(inst=data, exclude={self.current['ica'].exclude})"
        )
        self.current["name"] += " (ICA)"

    @data_changed(invalidate_cache=False)
    def get_iclabels(self):
        """Get ICLabel classifications for current ICA solution."""
        if self.current["iclabel"] is None:
            if self.current["data"].get_montage() is None:
                raise ValueError("Montage must be set before ICLabel classification.")
            if self.current["ica"] is None:
                raise ValueError("No ICA solution found in current data set.")
            probs = run_iclabel(self.current["data"], self.current["ica"])
            self.current["iclabel"] = probs
            self.history.append("probs = run_iclabel(data, ica)")
        return self.current["iclabel"]

    @data_changed
    @pipeline_step
    def interpolate_bads(self):
        self.current["data"].interpolate_bads()
        self.history.append("data.interpolate_bads()")
        self.current["name"] += " (interpolated)"

    @data_changed
    @pipeline_step
    def epoch_data(self, event_id, tmin, tmax, baseline):
        epochs = mne.Epochs(
            self.current["data"],
            self.current["events"][np.isin(self.current["events"][:, 2], event_id)],
            tmin=tmin,
            tmax=tmax,
            baseline=baseline,
            preload=True,
        )
        self.history.append(
            "data = mne.Epochs(data, "
            f"data.events[np.isin(data.events[:, 2], {event_id})], "
            f"tmin={tmin}, tmax={tmax}, baseline={baseline}, preload=True)"
        )
        self.current["data"] = epochs
        self.current["dtype"] = "epochs"
        self.current["events"] = self.current["data"].events

    @data_changed
    @pipeline_step
    def drop_bad_epochs(self, reject, flat):
        self.current["data"].drop_bad(reject, flat)
        self.current["name"] += " (dropped bad epochs)"
        self.history.append(f"data.drop_bad({reject}, {flat})")

    @data_changed
    @pipeline_step(unsupported=True)
    def drop_detected_artifacts(self, indices):
        self.current["data"].drop(indices, reason="ARTIFACT_DETECTION")
        self.current["name"] += " (dropped detected epochs)"

    @data_changed
    @pipeline_step
    def change_reference(self, add, ref):
        self.current["reference"] = ref
        if add:
            mne.add_reference_channels(self.current["data"], add, copy=False)
            self.history.append(f"mne.add_reference_channels(data, {add}, copy=False)")
        if ref is None:
            return

        self.current["reference"] = ref
        if ref == "average":
            self.current["name"] += " (average ref)"
        else:
            self.current["name"] += " (" + ",".join(ref) + ")"
        self.current["data"].set_eeg_reference(ref)
        self.history.append(f"data.set_eeg_reference({ref!r})")

    @data_changed
    @pipeline_step(unsupported=True)
    def set_events(self, events, row_ids=None):
        old = self.current["events"].copy()
        self.current["events"] = events
        self.current["data"].events = events
        if row_ids is None:
            return
        history = events_history(old, events, row_ids)
        if history is not None:
            self.history.append(history)

    @data_changed
    @pipeline_step(unsupported=True)
    def set_annotations(self, onset, duration, description, row_ids=None):
        old = self.current["data"].annotations.copy()
        if row_ids is not None:
            order = sorted(
                range(len(row_ids)),
                key=lambda index: (onset[index], duration[index], index),
            )
            row_ids = [row_ids[index] for index in order]
        self.current["data"].set_annotations(
            mne.Annotations(onset, duration, description, orig_time=old.orig_time)
        )
        if row_ids is not None:
            history = annotations_history(
                old, self.current["data"].annotations, row_ids
            )
            if history is not None:
                self.history.append(history)

    @data_changed(invalidate_cache=False)
    def move_data(self, source, target):
        """Change the position of a single data set in `self.data`.

        Parameters
        ----------
        source : int
            The data set's initial index.
        target : int
            The index the data set should be moved to.
        """

        # pop and save
        item = self.data.pop(source)
        self.history.append(f"item = datasets.pop({source})")

        # insert
        self.data.insert(target, item)
        self.history.append(f"datasets.insert({target}, item)")

        # select
        self.index = target
        self.history.append(f"data = datasets[{target}]")

    def _cleanup_dataset_cache(self, dataset):
        """Delete the temp cache file for a dataset, if one exists."""
        path = dataset["_cache_path"]
        if path:
            Path(path).unlink(missing_ok=True)
            self._temp_files.discard(path)
            dataset["_cache_path"] = None

    def _invalidate_cache(self):
        """Mark the current dataset's cache as stale.

        The cache path is cleared so the next eviction will write a fresh file. The old
        temp file (if any) is left on disk and collected by `cleanup()`.
        """
        self.current["_cache_path"] = None

    def evict_dataset(self, index):
        """Remove the in-memory data for the dataset at index.

        If no cache file exists yet the data is saved to a temporary FIF file first. If
        a valid cache already exists (e.g. from a previous eviction cycle) the write is
        skipped.
        """
        dataset = self.data[index]
        if dataset["data"] is None:
            return  # already evicted
        if dataset["_cache_path"] is None:
            suffix = "_raw.fif" if dataset["dtype"] == "raw" else "_epo.fif"
            fd, path = tempfile.mkstemp(suffix=suffix, prefix="mnelab_")
            os.close(fd)
            dataset["data"].save(path, overwrite=True)
            dataset["_cache_path"] = path
            self._temp_files.add(path)
        # snapshot fields needed to check compatibility while evicted
        dataset["_evict_info"] = dataset["data"].info
        if dataset["dtype"] == "raw":
            dataset["_evict_cals"] = dataset["data"]._cals.copy()
        else:
            dataset["_evict_tmin"] = dataset["data"].tmin
            dataset["_evict_tmax"] = dataset["data"].tmax
            dataset["_evict_baseline"] = dataset["data"].baseline
        dataset["data"] = None

    def reload_dataset(self, index):
        """Restore in-memory data for the dataset at index from its cache.

        Parameters
        ----------
        index : int
            Index into `self.data`.

        Raises
        ------
        RuntimeError
            If no cache file exists for the dataset.
        """
        dataset = self.data[index]
        if dataset["data"] is not None:
            return  # already in memory
        path = dataset["_cache_path"]
        if path is None:
            raise RuntimeError(
                f"Dataset at index {index} has no cache file to reload from."
            )
        if dataset["dtype"] == "raw":
            dataset["data"] = mne.io.read_raw_fif(path, preload=True)
            dataset["data"].events = dataset["events"]
        else:
            dataset["data"] = mne.read_epochs(path, preload=True)

    def cleanup(self):
        """Delete all temporary cache files created during this session."""
        for path in list(self._temp_files):
            Path(path).unlink(missing_ok=True)
        self._temp_files.clear()
