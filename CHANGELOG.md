## [UNRELEASED] · YYYY-MM-DD
### 🔧 Fixed
- Fix event positions after resampling raw data ([#724](https://github.com/cbrnr/mnelab/pull/724) by [Ranjan Sharma](https://github.com/Konseptt))
- Fix an error when creating annotations between events if no start event is followed by an end event ([#725](https://github.com/cbrnr/mnelab/pull/725) by [Ranjan Sharma](https://github.com/Konseptt))
- Keep the events of all data sets when appending data and fix the corresponding history commands ([#726](https://github.com/cbrnr/mnelab/pull/726) by [Ranjan Sharma](https://github.com/Konseptt))

## [1.7.1] · 2026-10-19
### 🌀 Changed
- Select channels, event types, and annotation types with checkboxes (Shift-click checks a range, the header checkbox checks all) ([#718](https://github.com/cbrnr/mnelab/pull/718) by [Clemens Brunner](https://github.com/cbrnr))
- Use the native window background instead of a dated gray in the title bar, toolbar, and main window on macOS ([#716](https://github.com/cbrnr/mnelab/pull/716) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix resampling turning all samples into NaN if the data contain NaN ([#719](https://github.com/cbrnr/mnelab/pull/719) by [Clemens Brunner](https://github.com/cbrnr))
- Fix an error when opening actions after canceling a file import with memory saving enabled ([#717](https://github.com/cbrnr/mnelab/pull/717) by [Clemens Brunner](https://github.com/cbrnr))
- Align numbers in numeric columns and input fields by using tabular digits, which were proportional on macOS ([#716](https://github.com/cbrnr/mnelab/pull/716) by [Clemens Brunner](https://github.com/cbrnr))

## [1.7.0] · 2026-10-14
### ✨ Added
- Choose the window length, overlap, frequency tolerance, and annotations to skip in the Remove Line Noise dialog using the new options of MNEXTEND 0.5.0 ([#712](https://github.com/cbrnr/mnelab/pull/712) by [Clemens Brunner](https://github.com/cbrnr))
- Choose whether to import each XDF stream as continuous channels, discrete channels (such as trigger codes, which are neither filtered nor altered by resampling), or annotations using the stream modes of MNEXTEND 0.5.0 ([#711](https://github.com/cbrnr/mnelab/pull/711) by [Clemens Brunner](https://github.com/cbrnr))
- Add settings profiles that can be imported and exported in the Settings dialog and applied from the command line with `--settings` ([#707](https://github.com/cbrnr/mnelab/pull/707) by [Clemens Brunner](https://github.com/cbrnr))
- Add a button to collapse and expand all streams in the XDF Metadata dialog ([#713](https://github.com/cbrnr/mnelab/pull/713) by [Clemens Brunner](https://github.com/cbrnr))
- Show keyboard shortcuts, recent files, and a link to the documentation as clickable links in the info widget if no data set is open ([#714](https://github.com/cbrnr/mnelab/pull/714) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Open the documentation for the latest version in development versions and for the stable version otherwise ([#714](https://github.com/cbrnr/mnelab/pull/714) by [Clemens Brunner](https://github.com/cbrnr))
- Sort the streams in the XDF Metadata dialog by ID ([#713](https://github.com/cbrnr/mnelab/pull/713) by [Clemens Brunner](https://github.com/cbrnr))
- Make the collapse button in the sidebar alternate between collapsing and expanding all items ([#713](https://github.com/cbrnr/mnelab/pull/713) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Import numeric XDF streams with a nominal sampling rate of 0 Hz as annotations by default and suggest the sampling rate of the XDF stream with the most channels ([#711](https://github.com/cbrnr/mnelab/pull/711) by [Clemens Brunner](https://github.com/cbrnr))
- Support more units in XDF files via MNEXTEND 0.4.0, which scales more data types correctly ([#709](https://github.com/cbrnr/mnelab/pull/709) by [Clemens Brunner](https://github.com/cbrnr))

## [1.6.0] · 2026-10-06
### ✨ Added
- Add pipelines with support for common processing actions ([#700](https://github.com/cbrnr/mnelab/pull/700) by [Clemens Brunner](https://github.com/cbrnr))
- Add tooltips in many places ([#694](https://github.com/cbrnr/mnelab/pull/694) by [Clemens Brunner](https://github.com/cbrnr))
- Add History entries for editing events or annotations ([#695](https://github.com/cbrnr/mnelab/pull/695) by [Clemens Brunner](https://github.com/cbrnr))
- Add a Remove Line Noise action using MNEXTEND ([#697](https://github.com/cbrnr/mnelab/pull/697) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Validate generated history syntax during tests ([#696](https://github.com/cbrnr/mnelab/pull/696) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Duplicate file-backed data sets and ask whether to duplicate or overwrite derived data sets when changing channel, marker, or ICA metadata ([#705](https://github.com/cbrnr/mnelab/pull/705) by [Clemens Brunner](https://github.com/cbrnr))
- Apply the selected Number of Components setting when running ICA ([#694](https://github.com/cbrnr/mnelab/pull/694) by [Clemens Brunner](https://github.com/cbrnr))
- Record compact History entries when batch-renaming channels ([#696](https://github.com/cbrnr/mnelab/pull/696) by [Clemens Brunner](https://github.com/cbrnr))
- Create a new data set before batch-renaming channels ([#696](https://github.com/cbrnr/mnelab/pull/696) by [Clemens Brunner](https://github.com/cbrnr))
- Hide main window hover controls while a modal dialog is open ([#701](https://github.com/cbrnr/mnelab/pull/701) by [Clemens Brunner](https://github.com/cbrnr))
- Preserve annotation times when editing annotations of cropped data ([#706](https://github.com/cbrnr/mnelab/pull/706) by [Clemens Brunner](https://github.com/cbrnr))
- Round annotation onsets and durations to the nearest sample in the annotations editor ([#706](https://github.com/cbrnr/mnelab/pull/706) by [Clemens Brunner](https://github.com/cbrnr))
- Select the original data set again after a failed import, epoching, interpolation, or re-referencing ([#706](https://github.com/cbrnr/mnelab/pull/706) by [Clemens Brunner](https://github.com/cbrnr))
- Import the correct artifact detection functions at the top of the History ([#706](https://github.com/cbrnr/mnelab/pull/706) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.7] · 2026-08-31
### 🌀 Changed
- Use MNEXTEND's `resolve_streams()` and `read_bvrf_header()` instead of depending on PyXDF and PyBVRF directly ([#679](https://github.com/cbrnr/mnelab/pull/679) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove fNIRS functions ([#684](https://github.com/cbrnr/mnelab/pull/684) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Handle invalid files gracefully when importing bad channels ([#686](https://github.com/cbrnr/mnelab/pull/686) by [Clemens Brunner](https://github.com/cbrnr))
- Add missing ONNX model to standalone releases to fix the broken "Label ICs" functionality ([#692](https://github.com/cbrnr/mnelab/pull/692) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.6] · 2026-07-06
### 🔧 Fixed
- Fix a regression where marker streams were not shown in the selection dialog and never converted to annotations when loading XDF files ([#678](https://github.com/cbrnr/mnelab/pull/678) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.5] · 2026-07-02
### ✨ Added
- Add a "Channel Scaling" option to the plotting settings page to choose between auto-scaling (based on the 99.5th percentile of the data) and fixed scaling (MNE defaults per channel type) ([#675](https://github.com/cbrnr/mnelab/pull/675) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for XDF string streams with more than one channel and/or regular sampling rates ([#671](https://github.com/cbrnr/mnelab/pull/671) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Do not show .GZ for XDF.GZ and FIF.GZ file types in the info widget (just show XDF and FIF) ([#672](https://github.com/cbrnr/mnelab/pull/672) by [Clemens Brunner](https://github.com/cbrnr))
- Move readers, writers, and ICLabel into the new [MNExtend](https://github.com/cbrnr/mnextend) package and use it as a dependency ([#674](https://github.com/cbrnr/mnelab/pull/674) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.4] · 2026-06-16
### 🌀 Changed
- The plus/minus buttons in the filter dialog now increase/decrease the cutoff frequencies by 0.5 Hz instead of 1 Hz ([#670](https://github.com/cbrnr/mnelab/pull/670) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix bug where files could not be opened via drag and drop onto the sidebar ([#666](https://github.com/cbrnr/mnelab/pull/666) by [Clemens Brunner](https://github.com/cbrnr))
- Fix crash when plotting ICA components that were computed before a montage was set ([#667](https://github.com/cbrnr/mnelab/pull/667) by [Clemens Brunner](https://github.com/cbrnr))
- Fix a bug where plotting fewer than 21 ICA components would display an error message ([#668](https://github.com/cbrnr/mnelab/pull/668) by [Clemens Brunner](https://github.com/cbrnr))
- Gracefully handle closing a plot when the underlying dataset has already been closed ([#669](https://github.com/cbrnr/mnelab/pull/669) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.3] · 2026-05-29
### ✨ Added
- Add a "Resample Data" action for resampling Raw and Epochs data ([#663](https://github.com/cbrnr/mnelab/pull/663) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Show an overwrite confirmation dialog when an export target file already exists instead of raising an error ([#660](https://github.com/cbrnr/mnelab/pull/660) by [Clemens Brunner](https://github.com/cbrnr))
- Fix a regression where the hamburger menu would not be shown after clicking "OK" in the Settings dialog ([#662](https://github.com/cbrnr/mnelab/pull/662) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.2] · 2026-05-28
### ✨ Added
- Add a "Toolbar" page to the Settings dialog that allows users to customize the toolbar ([#654](https://github.com/cbrnr/mnelab/pull/654) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Always show the toolbar ([#659](https://github.com/cbrnr/mnelab/pull/659) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Properly import channel locations from EEGLAB files ([#655](https://github.com/cbrnr/mnelab/pull/655) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.1] · 2026-05-21
### 🔧 Fixed
- Fix a bug where a dataset could not be closed in the sidebar ([#653](https://github.com/cbrnr/mnelab/pull/653) by [Clemens Brunner](https://github.com/cbrnr))

## [1.5.0] · 2026-05-21
### ✨ Added
- Add a "Save Memory" setting that evicts inactive datasets from RAM and reloads them on demand ([#647](https://github.com/cbrnr/mnelab/pull/647) by [Clemens Brunner](https://github.com/cbrnr))
- Add icons for "Change Reference", "Interpolate Bad Channels", and "Documentation" actions ([#650](https://github.com/cbrnr/mnelab/pull/650) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Switch to a tree-based sidebar ([#643](https://github.com/cbrnr/mnelab/pull/643) and [#649](https://github.com/cbrnr/mnelab/pull/649) by [Clemens Brunner](https://github.com/cbrnr))
- Improve table header alignment across various dialogs ([#640](https://github.com/cbrnr/mnelab/pull/640) by [Clemens Brunner](https://github.com/cbrnr))
- Title-case all dialog titles and labels ([#641](https://github.com/cbrnr/mnelab/pull/641) and [#644](https://github.com/cbrnr/mnelab/pull/644) by [Clemens Brunner](https://github.com/cbrnr))
- Improved the info area by adding icons and clickable buttons for shortcuts to actions like channel properties, event editing, annotation editing, montage settings, and reference settings ([#651](https://github.com/cbrnr/mnelab/pull/651) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Enforce minimum sidebar and info widget widths so they can no longer be hidden ([#642](https://github.com/cbrnr/mnelab/pull/642) by [Clemens Brunner](https://github.com/cbrnr))
- Fix sorting in the "Channel Statistics" dialog ([#640](https://github.com/cbrnr/mnelab/pull/640) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.6] · 2026-05-12
### ✨ Added
- Reorganize the Settings dialog with a sidebar layout and add a new "Displayed epochs" option ([#639](https://github.com/cbrnr/mnelab/pull/639) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix epochs plot not working ([#639](https://github.com/cbrnr/mnelab/pull/639) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.5] · 2026-05-12
### ✨ Added
- Add support for opening FIFF files containing epochs (in addition to continuous raw data) ([#629](https://github.com/cbrnr/mnelab/pull/629) by [Clemens Brunner](https://github.com/cbrnr))
- Add line numbers in the history dialog ([#632](https://github.com/cbrnr/mnelab/pull/632) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove manual Light/Dark theme options as this did not work reliably; the app now always follows the system theme ([#623](https://github.com/cbrnr/mnelab/pull/623) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix the sidebar background color on Windows and Linux ([#622](https://github.com/cbrnr/mnelab/pull/622) and [#623](https://github.com/cbrnr/mnelab/pull/623) by [Clemens Brunner](https://github.com/cbrnr))
- Improve history syntax highlighting in dark mode ([#631](https://github.com/cbrnr/mnelab/pull/631) by [Clemens Brunner](https://github.com/cbrnr))
- Fix "Menubar" checkbox icon ([#634](https://github.com/cbrnr/mnelab/pull/634) by [Clemens Brunner](https://github.com/cbrnr))
- Fix hamburger menu style ([#635](https://github.com/cbrnr/mnelab/pull/635) and [#637](https://github.com/cbrnr/mnelab/pull/637) by [Clemens Brunner](https://github.com/cbrnr))
- Improve Channel Properties dialog layout ([#638](https://github.com/cbrnr/mnelab/pull/638) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.4] · 2026-04-21
### ✨ Added
- Add icons to menu actions ([#620](https://github.com/cbrnr/mnelab/pull/620) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for custom annotation colors via Markers – Annotation Colors ([#621](https://github.com/cbrnr/mnelab/pull/621) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.3] · 2026-04-14
### ✨ Added
- Add support for importing annotations from CSV files without a "type" column (assuming a single type) and for files where onset and duration are specified in samples ([#613](https://github.com/cbrnr/mnelab/pull/613) by [Clemens Brunner](https://github.com/cbrnr))
- Add option to change the theme (Auto/Light/Dark) ([#615](https://github.com/cbrnr/mnelab/pull/615) by [Clemens Brunner](https://github.com/cbrnr))
- Add "Menu icons" setting to enable or disable icons in menus on all platforms ([#617](https://github.com/cbrnr/mnelab/pull/617) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Restructure main menu (replace Edit and Tools with dedicated Channels, Markers, Process, and Epochs menus) for a more intuitive EEG workflow ([#616](https://github.com/cbrnr/mnelab/pull/616) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove poorly integrated fNIRS actions ([#616](https://github.com/cbrnr/mnelab/pull/616) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Improve startup time in standalone releases by properly reusing the Matplotlib font cache directory ([#618](https://github.com/cbrnr/mnelab/pull/618) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.2] · 2026-03-24
### ✨ Added
- Add option to toggle between showing the menubar and using a hamburger menu (View – Menubar) on Windows and Linux ([#603](https://github.com/cbrnr/mnelab/pull/603) and [#606](https://github.com/cbrnr/mnelab/pull/606) by [Clemens Brunner](https://github.com/cbrnr))
- Add a "Check for Updates" option ([#604](https://github.com/cbrnr/mnelab/pull/604) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix sidebar hover effects on Linux and Windows ([#605](https://github.com/cbrnr/mnelab/pull/605) and [#607](https://github.com/cbrnr/mnelab/pull/607) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.1] · 2026-03-19
### 🗑️ Removed
- Remove support for Python 3.10 and 3.11 ([#600](https://github.com/cbrnr/mnelab/pull/600) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix a bug where the sidebar would not be visible after loading a dataset ([#601](https://github.com/cbrnr/mnelab/pull/601) by [Clemens Brunner](https://github.com/cbrnr))
- Fix an issue where importing annotations and creating annotations from events would overwrite existing annotations instead of adding to them ([#602](https://github.com/cbrnr/mnelab/pull/602) by [Clemens Brunner](https://github.com/cbrnr))

## [1.4.0] · 2026-03-17
### ✨ Added
- The dataset pane now contains badges that make it easy to recognize the data type of each entry (these can be toggled in the settings) ([#576](https://github.com/cbrnr/mnelab/pull/576) and [#598](https://github.com/cbrnr/mnelab/pull/598) by [Richard Höchenberger](https://github.com/hoechenberger) and [Clemens Brunner](https://github.com/cbrnr))
- Add mask argument to Find Events dialog, which is useful for parsing events in BDF files ([#584](https://github.com/cbrnr/mnelab/pull/584) by [Clemens Brunner](https://github.com/cbrnr))
- The info pane now displays a copy button when hovering over the file name ([#578](https://github.com/cbrnr/mnelab/pull/578) and [#581](https://github.com/cbrnr/mnelab/pull/581) by [Richard Höchenberger](https://github.com/hoechenberger))
- Remember the last directory used for opening and saving files ([#592](https://github.com/cbrnr/mnelab/pull/592) by [Clemens Brunner](https://github.com/cbrnr))
- Add a setting for the default duration shown in the raw plot ([#594](https://github.com/cbrnr/mnelab/pull/594) by [Clemens Brunner](https://github.com/cbrnr))
- Add an info message to the ICA dialog reminding users to high-pass filter their data before running ICA ([#595](https://github.com/cbrnr/mnelab/pull/595) by [Clemens Brunner](https://github.com/cbrnr))
- Add an annotation type selection dialog for export and import when multiple annotation types are present ([#599](https://github.com/cbrnr/mnelab/pull/599) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Consistently focus the OK button in all dialogs ([#586](https://github.com/cbrnr/mnelab/pull/586) by [Clemens Brunner](https://github.com/cbrnr))
- Use custom spinbox widgets with inline step buttons (− / +) for a more consistent look ([#589](https://github.com/cbrnr/mnelab/pull/589) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix toolbar button hover effects on macOS ([#565](https://github.com/cbrnr/mnelab/pull/565) by [Clemens Brunner](https://github.com/cbrnr))
- Add option to navigate between datasets in the sidebar with the up and down arrow keys ([#573](https://github.com/cbrnr/mnelab/pull/573) by [Richard Höchenberger](https://github.com/hoechenberger))
- Improve sidebar styling ([#573](https://github.com/cbrnr/mnelab/pull/573) by [Richard Höchenberger](https://github.com/hoechenberger))
- Improve dark mode theme for the Artifact Detection preview dialog ([#585](https://github.com/cbrnr/mnelab/pull/585) by [Fabian Schellander](https://github.com/SchellanderF))
- Improve settings dialog layout and include the splitter position when resetting to defaults ([#590](https://github.com/cbrnr/mnelab/pull/590) by [Clemens Brunner](https://github.com/cbrnr))
- Data traces are not clipped in the raw plot anymore ([#594](https://github.com/cbrnr/mnelab/pull/594) by [Clemens Brunner](https://github.com/cbrnr))
- Work around an issue where "Plot IC properties…" (inside the "Label ICs…" dialog) would not work ([#596](https://github.com/cbrnr/mnelab/pull/596) by [Clemens Brunner](https://github.com/cbrnr))

## [1.3.1] · 2026-02-25
### 🔧 Fixed
- Fix PyBVRF import in standalone releases ([#564](https://github.com/cbrnr/mnelab/pull/564)) by [Clemens Brunner](https://github.com/cbrnr))

## [1.3.0] · 2026-02-25
### ✨ Added
- Add dialog for automatic epoch artifact detection with configurable methods ([#558](https://github.com/cbrnr/mnelab/pull/558) by [Fabian Schellander](https://github.com/SchellanderF))
- Add MNE log messages viewer to history dialog ([#561](https://github.com/cbrnr/mnelab/pull/561) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix dependency detection in standalone versions that could have caused some features to not work ([#562](https://github.com/cbrnr/mnelab/pull/562)) by [Clemens Brunner](https://github.com/cbrnr))

## [1.2.0] · 2026-02-17
### ✨ Added
- Add support for BVRF import via PyBVRF ([#560](https://github.com/cbrnr/mnelab/pull/560) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Force epoch indexes to start at 0 and be consecutive instead of using the original event indexes ([#555](https://github.com/cbrnr/mnelab/pull/555) by [Clemens Brunner](https://github.com/cbrnr))
- Make XDF chunk dialog resizable and show prettified XML for XML chunk contents ([#557](https://github.com/cbrnr/mnelab/pull/557) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix macOS app icon to support light and dark mode ([#553](https://github.com/cbrnr/mnelab/pull/553) by [Clemens Brunner](https://github.com/cbrnr))
- Prevent MNE-Qt-Browser from changing the app icon on macOS ([#554](https://github.com/cbrnr/mnelab/pull/554) by [Clemens Brunner](https://github.com/cbrnr))

## [1.1.0] · 2026-01-23
### ✨ Added
- Add dialog to create annotations from events or between specific events ([#534](https://github.com/cbrnr/mnelab/pull/534) and [#539](https://github.com/cbrnr/mnelab/pull/539) by [Fabian Schellander](https://github.com/SchellanderF))
- Format history (using black/isort) ([#540](https://github.com/cbrnr/mnelab/pull/540) by [Clemens Brunner](https://github.com/cbrnr))
- Add ICLabel integration for automatic ICA component classification ([#543](https://github.com/cbrnr/mnelab/pull/543) by [Fabian Schellander](https://github.com/SchellanderF) and [Clemens Brunner](https://github.com/cbrnr))
- Add ICA property plots with probability histograms in the 'Label ICs' dialog ([#545](https://github.com/cbrnr/mnelab/pull/545) by [Fabian Schellander](https://github.com/SchellanderF))
- Add option to save history to a Python file ([#550](https://github.com/cbrnr/mnelab/pull/550) by [Clemens Brunner](https://github.com/cbrnr))
- Add option to save channel stats to CSV file ([#551](https://github.com/cbrnr/mnelab/pull/551) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- PySide6 >= 6.10.0 can now also be used on macOS since the performance regression has been fixed with a new PyQtGraph 0.14.0 release ([#533](https://github.com/cbrnr/mnelab/pull/533) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix ERDS maps and evoked topomaps plotting ([#530](https://github.com/cbrnr/mnelab/pull/530) by [Fabian Schellander](https://github.com/SchellanderF))
- Disable "Counts" button in Events dialog when no events are present ([#529](https://github.com/cbrnr/mnelab/pull/529) by [Fabian Schellander](https://github.com/SchellanderF))
- Validate inputs in the "Drop bad epochs" dialog ([#532](https://github.com/cbrnr/mnelab/pull/532) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.8] · 2025-11-06
### 🔧 Fixed
- Fix ICA calculation in standalone releases ([#525](https://github.com/cbrnr/mnelab/pull/525) by [Clemens Brunner](https://github.com/cbrnr))
- Fix opening .mat and .xdf files from the command line ([#527](https://github.com/cbrnr/mnelab/pull/527) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.7] · 2025-11-03
### ✨ Added
- Add Python 3.14 support ([#517](https://github.com/cbrnr/mnelab/pull/517) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix issue where NaNs were inserted into all streams instead of only those with missing data ([#518](https://github.com/cbrnr/mnelab/pull/518) by [Clemens Brunner](https://github.com/cbrnr))
- Fix performance issue when using the Qt plotting backend on macOS ([#519](https://github.com/cbrnr/mnelab/pull/519) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.6] · 2025-10-28
### ✨ Added
- Support for writing Biosemi Data Format (BDF) files ([#513](https://github.com/cbrnr/mnelab/pull/513) by [Clemens Brunner](https://github.com/cbrnr))
- Support for reading XDF files with gaps/interruptions in the data ([#510](https://github.com/cbrnr/mnelab/pull/510) by [Clemens Brunner](https://github.com/cbrnr), [Benedikt Ehinger](https://github.com/behinger), and [Benedikt Klöckl](https://github.com/bkloeckl))

## [1.0.5] · 2025-07-29
### 🔧 Fixed
- Fix settings file locations that could have been inconsistent and incorrect when using MNE-Qt-Browser as a plotting backend ([#506](https://github.com/cbrnr/mnelab/pull/506) by [Clemens Brunner](https://github.com/cbrnr))
- Fix MNE-Qt-Browser not working as a backend in standalone releases ([#507](https://github.com/cbrnr/mnelab/pull/507) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.4] · 2025-07-28
### ✨ Added
- Sign and notarize macOS app ([#505](https://github.com/cbrnr/mnelab/pull/505) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix issues with the standalone versions ([#503](https://github.com/cbrnr/mnelab/pull/503) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.3] · 2025-07-15
### ✨ Added
- Add infrastructure to create standalone releases ([#481](https://github.com/cbrnr/mnelab/pull/481) by [Clemens Brunner](https://github.com/cbrnr))
- Add clickable links to MNELAB and MNE-Python settings files in the Settings dialog ([#500](https://github.com/cbrnr/mnelab/pull/500) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.2] · 2025-06-25
### ✨ Added
- Add PSD dialog with options to set frequency bounds, show bad channels (in red) or exclude them, and use spatial colors if a montage is set ([#493](https://github.com/cbrnr/mnelab/pull/493) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove `mode` and `origin` parameters from channel interpolation and use the defaults ([#492](https://github.com/cbrnr/mnelab/pull/492) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix cutoff frequency labels in filter dialog ([#491](https://github.com/cbrnr/mnelab/pull/491) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.1] · 2025-05-09
### ✨ Added
- Add counts dialog for events and annotations to show the number of unique event/annotation types ([#483](https://github.com/cbrnr/mnelab/pull/483) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Streamline settings (by using INI format on all platforms) as well as the settings dialog ([#482](https://github.com/cbrnr/mnelab/pull/482) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix a bug where converting events to annotations would not work ([#483](https://github.com/cbrnr/mnelab/pull/483) by [Clemens Brunner](https://github.com/cbrnr))

## [1.0.0] · 2025-02-04
### ✨ Added
- Add close icon to sidebar on hover ([#454](https://github.com/cbrnr/mnelab/pull/454) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Add Python 3.13 support ([#457](https://github.com/cbrnr/mnelab/pull/457) by [Clemens Brunner](https://github.com/cbrnr))
- XDF reader now parses measurement date ([#470](https://github.com/cbrnr/mnelab/pull/470) by [Stefan Appelhoff](https://stefanappelhoff.com))
- Add support for loading custom montage files ([#468](https://github.com/cbrnr/mnelab/pull/468) by [Benedikt Klöckl](https://github.com/bkloeckl) and [Clemens Brunner](https://github.com/cbrnr))
- Add new filter dialog option for notch filter and improve UI ([#469](https://github.com/cbrnr/mnelab/pull/469) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Add functionality to display channel stats ([#462](https://github.com/cbrnr/mnelab/pull/462) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Add option to ignore marker types (and only use marker descriptions) when importing BrainVision files ([#417](https://github.com/cbrnr/mnelab/pull/417) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Change the append dialog appearance to include original indices used for identifying the data ([#449](https://github.com/cbrnr/mnelab/pull/449) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Include unique dataset indices in sidebar ([#454](https://github.com/cbrnr/mnelab/pull/454) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Show a montage preview in the channel montage dialog ([#459](https://github.com/cbrnr/mnelab/pull/459) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Hide sidebar when no datasets are loaded ([#463](https://github.com/cbrnr/mnelab/pull/463) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Exporting data to BrainVision now uses annotations "as is" (i.e., no conversion to "S  1", etc.) instead of events ([#417](https://github.com/cbrnr/mnelab/pull/417) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove Python 3.9 support ([#457](https://github.com/cbrnr/mnelab/pull/457) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix a bug where appending data would not be correctly displayed in the history ([#446](https://github.com/cbrnr/mnelab/pull/446) by [Benedikt Klöckl](https://github.com/bkloeckl))
- Fix resetting the settings to default values ([#456](https://github.com/cbrnr/mnelab/pull/456) by [Clemens Brunner](https://github.com/cbrnr))
- Fix an issue where the channel montage figure could not be closed on macOS ([#459](https://github.com/cbrnr/mnelab/pull/459) by [Benedikt Klöckl](https://github.com/bkloeckl))

## [0.9.2] · 2024-10-20
### ✨ Added
- Add initial number of displayed channels in the raw plot to settings dialog and set default to 32 channels ([#428](https://github.com/cbrnr/mnelab/pull/428) by [Dennis Wambacher](https://github.com/d3njo))

### 🌀 Changed
- Add [edfio](https://edfio.readthedocs.io/en/stable/index.html) as core dependency and replace pyedflib, which means that EDF export is now supported out of the box ([#425](https://github.com/cbrnr/mnelab/pull/425) by [Clemens Brunner](https://github.com/cbrnr))
- Add pybv to required dependencies ([#429](https://github.com/cbrnr/mnelab/pull/429) by [Dennis Wambacher](https://github.com/d3njo))
- Refactor readers to subclass `BaseRaw` ([#434](https://github.com/cbrnr/mnelab/pull/434) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove support for exporting to BDF ([#425](https://github.com/cbrnr/mnelab/pull/425) by [Clemens Brunner](https://github.com/cbrnr))

## [0.9.1] · 2024-05-13
### ✨ Added
- Add option to select browser backend in settings ([#415](https://github.com/cbrnr/mnelab/pull/415) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Prepare support for plotting raw data with MNE-Qt-Browser ([#403](https://github.com/cbrnr/mnelab/pull/403) by [Martin Schulz](https://github.com/marsipu) and [Clemens Brunner](https://github.com/cbrnr))
- Fix drag and drop for PySide ≥ 6.7.0 ([#422](https://github.com/cbrnr/mnelab/pull/422) by [Clemens Brunner](https://github.com/cbrnr))

## [0.9.0] · 2024-01-19
### ✨ Added
- Add automatic light/dark theme switching on Windows ([#398](https://github.com/cbrnr/mnelab/pull/398) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for importing .npy files ([#213](https://github.com/cbrnr/mnelab/pull/213) by [jgcaffari1](https://github.com/jgcaffari1) and [Clemens Brunner](https://github.com/cbrnr))
- Add ability to import selected XDF marker streams (previously, all marker streams were automatically imported) ([#395](https://github.com/cbrnr/mnelab/pull/395) by [Clemens Brunner](https://github.com/cbrnr))

### 🗑️ Removed
- Remove support for Python 3.8 ([#396](https://github.com/cbrnr/mnelab/pull/396) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Correctly scale data when exporting to BrainVision ([#376](https://github.com/cbrnr/mnelab/pull/376) by [Clemens Brunner](https://github.com/cbrnr))
- Fix ERDS maps plotting not working for MNE ≥ 1.1 ([#382](https://github.com/cbrnr/mnelab/pull/382) by [Jérémy Frey](https://github.com/jfrey-xx))

## [0.8.6] · 2023-04-05
### ✨ Added
- Add Python 3.11 support ([#364](https://github.com/cbrnr/mnelab/pull/364) by [Clemens Brunner](https://github.com/cbrnr))
- Support more microvolt unit abbreviations in XDF import ([#365](https://github.com/cbrnr/mnelab/pull/365) by [Clemens Brunner](https://github.com/cbrnr))

## [0.8.5] · 2022-10-08
### ✨ Added
- Show some keyboard shortcuts when no file is open ([#350](https://github.com/cbrnr/mnelab/pull/350) by [Clemens Brunner](https://github.com/cbrnr))
- Always show a notification when running the dev version ([#351](https://github.com/cbrnr/mnelab/pull/351) by [Clemens Brunner](https://github.com/cbrnr))
- Helpful error message when opening an unsupported file type ([#360](https://github.com/cbrnr/mnelab/pull/360) by [Clemens Brunner](https://github.com/cbrnr))

## [0.8.4] · 2022-05-05
### ✨ Added
- Support importing 1D arrays from .mat files ([#348](https://github.com/cbrnr/mnelab/pull/348) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Restrict XDF marker channels to irregular sampling rate and a single channel (but arbitrary data type) ([#349](https://github.com/cbrnr/mnelab/pull/349) by [Clemens Brunner](https://github.com/cbrnr))

## [0.8.3] · 2022-04-21
### 🔧 Fixed
- Fix XDF marker stream regression ([#346](https://github.com/cbrnr/mnelab/pull/346) by [Clemens Brunner](https://github.com/cbrnr))

## [0.8.2] · 2022-04-13
### ✨ Added
- Change the default cursor to a spinning wheel when the data is changed ([#341](https://github.com/cbrnr/mnelab/pull/341) by [Guillaume Favelier](https://github.com/GuillaumeFavelier))

### 🔧 Fixed
- Fix XDF marker stream detection and loading ([#345](https://github.com/cbrnr/mnelab/pull/345) by [Clemens Brunner](https://github.com/cbrnr))

## [0.8.1] · 2022-03-29
### 🔧 Fixed
- Fix loading of application icon ([#339](https://github.com/cbrnr/mnelab/pull/339) by [Guillaume Favelier](https://github.com/GuillaumeFavelier))

## [0.8.0] · 2022-03-25
### ✨ Added
- Add support to select and load multiple files at once ([#257](https://github.com/cbrnr/mnelab/pull/257) by [Florian Hofer](https://github.com/hofaflo))
- Add drag and drop reordering to sidebar ([#261](https://github.com/cbrnr/mnelab/pull/261) by [Florian Hofer](https://github.com/hofaflo))
- Add support for plotting evoked potentials averaged over channels (Plot – Evoked comparison…) ([#256](https://github.com/cbrnr/mnelab/pull/256) by [Florian Hofer](https://github.com/hofaflo))
- Exceptions are now shown in an error message box instead of being silently caught ([#268](https://github.com/cbrnr/mnelab/pull/268) by [Florian Hofer](https://github.com/hofaflo))
- Add "Details" button to "Select XDF Stream" dialog ([#266](https://github.com/cbrnr/mnelab/pull/266) by [Florian Hofer](https://github.com/hofaflo))
- Add support for plotting evoked potentials for individual channels including topomaps (Plot – Evoked…) ([#264](https://github.com/cbrnr/mnelab/pull/264) by [Florian Hofer](https://github.com/hofaflo))
- Add support for plotting topomaps of evoked potentials (Plot – Evoked topomaps…) ([#277](https://github.com/cbrnr/mnelab/pull/277) by [Florian Hofer](https://github.com/hofaflo))
- Add montage name and location count to infowidget ([#271](https://github.com/cbrnr/mnelab/pull/271) by [Florian Hofer](https://github.com/hofaflo))
- Add possibility to specify `match_case`, `match_alias`, and `on_missing` to "Set montage…" ([#271](https://github.com/cbrnr/mnelab/pull/271) by [Florian Hofer](https://github.com/hofaflo))
- Add "Clear montage" to "Edit" menu ([#271](https://github.com/cbrnr/mnelab/pull/271) by [Florian Hofer](https://github.com/hofaflo))
- Add ability to pick channels by channel type ([#285](https://github.com/cbrnr/mnelab/pull/285) by [Florian Hofer](https://github.com/hofaflo))
- Add a settings menu (File – Settings…) ([#289](https://github.com/cbrnr/mnelab/pull/289) by [Florian Hofer](https://github.com/hofaflo))
- Add ability to import events from FIF files ([#284](https://github.com/cbrnr/mnelab/pull/284) by [Florian Hofer](https://github.com/hofaflo))
- Add support for plotting ERDS topomaps (Plot – ERDS topomaps…) ([#278](https://github.com/cbrnr/mnelab/pull/278) by [Florian Hofer](https://github.com/hofaflo))
- Add possibility to apply significance masks to ERDS plots ([#279](https://github.com/cbrnr/mnelab/pull/279) by [Florian Hofer](https://github.com/hofaflo))
- Add basic batch renaming of channels "Edit – Rename channels…") ([#303](https://github.com/cbrnr/mnelab/pull/303) by [Florian Hofer](https://github.com/hofaflo))
- Add support for loading data from .MAT files ([#314](https://github.com/cbrnr/mnelab/pull/314) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for reading multiple XDF streams (via resampling) ([#313](https://github.com/cbrnr/mnelab/pull/313) by [Florian Hofer](https://github.com/hofaflo))
- Add app icon ([#319](https://github.com/cbrnr/mnelab/pull/319) by [Clemens Brunner](https://github.com/cbrnr))
- Add dialog to modify mapping between event IDs and labels (Edit – Events…) ([#302](https://github.com/cbrnr/mnelab/pull/302) by [Florian Hofer](https://github.com/hofaflo) and [Clemens Brunner](https://github.com/cbrnr))
- Add complete history for Find Events dialog ([#333](https://github.com/cbrnr/mnelab/pull/333) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Simplify rereferencing workflow ([#258](https://github.com/cbrnr/mnelab/pull/258) by [Florian Hofer](https://github.com/hofaflo))
- Move "Show information…" from toolbar to "File" menu and rename to "Show XDF metadata" ([#266](https://github.com/cbrnr/mnelab/pull/266) by [Florian Hofer](https://github.com/hofaflo) and [#318](https://github.com/cbrnr/mnelab/pull/318) by [Clemens Brunner](https://github.com/cbrnr))
- Replace `utils.has_location` with `utils.count_locations`, which returns the number of locations instead of a boolean ([#271](https://github.com/cbrnr/mnelab/pull/271) by [Florian Hofer](https://github.com/hofaflo))
- Stop requiring existing annotations or events to enable editing them ([#283](https://github.com/cbrnr/mnelab/pull/283) by [Florian Hofer](https://github.com/hofaflo))
- Replace "(channels dropped)" suffix with "(channels picked)" and use `pick_channels` instead of `drop_channels` ([#285](https://github.com/cbrnr/mnelab/pull/285) by [Florian Hofer](https://github.com/hofaflo))
- The overwrite confirmation dialog is now fail-safe because it defaults to creating a new dataset ([#304](https://github.com/cbrnr/mnelab/pull/304) by [Clemens Brunner](https://github.com/cbrnr))
- Show signal length in hours, minutes, and seconds ([#334](https://github.com/cbrnr/mnelab/pull/334) by [Clemens Brunner](https://github.com/cbrnr))
- Show unique event counts if there are no more than seven unique event types in the main window ([#335](https://github.com/cbrnr/mnelab/pull/335) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix splitting name and extension for compatibility with Python 3.8 ([#252](https://github.com/cbrnr/mnelab/pull/252) by [Johan Medrano](https://github.com/johmedr))
- Fix exporting to BrainVision with annotations starting with "BAD" or "EDGE" ([#276](https://github.com/cbrnr/mnelab/pull/276) by [Clemens Brunner](https://github.com/cbrnr))
- Exporting to .fif.gz now uses the correct extension on macOS ([#301](https://github.com/cbrnr/mnelab/pull/301) by [Clemens Brunner](https://github.com/cbrnr))
- Round physical minima and maxima to integers in EDF export ([#310](https://github.com/cbrnr/mnelab/pull/310) by [Clemens Brunner](https://github.com/cbrnr))
- Fix crop limit could exceed the signal length ([#336](https://github.com/cbrnr/mnelab/pull/336) by [Clemens Brunner](https://github.com/cbrnr))

## [0.7.0] · 2021-12-29
### ✨ Added
- Switch to [PySide6](https://www.qt.io/qt-for-python) ([#237](https://github.com/cbrnr/mnelab/pull/237) by [Clemens Brunner](https://github.com/cbrnr))
- Add button in Append dialog that simplifies moving data between source and destination lists ([#242](https://github.com/cbrnr/mnelab/pull/242) by [Clemens Brunner](https://github.com/cbrnr))
- Add dialog (File – Show XDF chunks…) which displays chunk information for (possibly corrupted) XDF files ([#245](https://github.com/cbrnr/mnelab/pull/245) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix loading of XDF files that contained additional dots in their file names ([#244](https://github.com/cbrnr/mnelab/pull/244) and [#246](https://github.com/cbrnr/mnelab/pull/246) by [Clemens Brunner](https://github.com/cbrnr))
- Improve microvolts unit detection in XDF files ([#247](https://github.com/cbrnr/mnelab/pull/247) by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.6] · 2021-11-19
### ✨ Added
- Add option to use effective sampling rate when importing XDF files ([#236](https://github.com/cbrnr/mnelab/pull/236) by [Clemens Brunner](https://github.com/cbrnr))
- Add option to disambiguate markers with identical names in different marker streams with the `prefix_markers` parameter ([#239](https://github.com/cbrnr/mnelab/pull/239) and [#240](https://github.com/cbrnr/mnelab/pull/240) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix history for importing XDF files and dropping channels ([#234](https://github.com/cbrnr/mnelab/pull/234) by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.5] · 2021-11-08
### 🌀 Changed
- Remove support for Python 3.6 and 3.7 and add support for Python 3.10 ([#233](https://github.com/cbrnr/mnelab/pull/233) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix EDF/BDF export of data containing stim channels ([#230](https://github.com/cbrnr/mnelab/pull/230) by [Clemens Brunner](https://github.com/cbrnr))
- Close EDF/BDF file in export ([#232](https://github.com/cbrnr/mnelab/pull/232) by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.4] · 2021-10-19
### 🔧 Fixed
- Remove auto-installation of `PySide2` when using `pip` ([#196](https://github.com/cbrnr/mnelab/pull/196) by [Clemens Brunner](https://github.com/cbrnr))
- Removing annotations and events is now as fast as it should be ([#206](https://github.com/cbrnr/mnelab/pull/206) and [#207](https://github.com/cbrnr/mnelab/pull/207) by [Clemens Brunner](https://github.com/cbrnr))
- Supported files can now be opened even if their extension is not all lower case (e.g. EDF) ([#212](https://github.com/cbrnr/mnelab/pull/212) by [Clemens Brunner](https://github.com/cbrnr))
- XDF files with missing channel units can now be imported ([#225](https://github.com/cbrnr/mnelab/pull/225) by [Clemens Brunner](https://github.com/cbrnr))
- Fix export to BrainVision files for newer versions of `pybv` ([#226](https://github.com/cbrnr/mnelab/pull/226) by [Clemens Brunner](https://github.com/cbrnr))
- XDF files containing channels in microvolts are now correctly scaled during import ([#227](https://github.com/cbrnr/mnelab/pull/227) by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.3] · 2021-01-05
### ✨ Added
- Add Python 3.9 support ([#190](https://github.com/cbrnr/mnelab/pull/190) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- PySide2 installed by default if wrapped Qt bindings (PyQt5, PySide2) are not found ([#187](https://github.com/cbrnr/mnelab/pull/187) by [Guillaume Dollé](https://github.com/gdolle))

### 🔧 Fixed
- Fix export functionality ([#184](https://github.com/cbrnr/mnelab/pull/184) by [Guillaume Dollé](https://github.com/gdolle))
- Fix ICA computation in separate process ([#192](https://github.com/cbrnr/mnelab/pull/192) by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.2] · 2020-10-30
### 🔧 Fixed
- Include `requirements-extras.txt` in MANIFEST.in (by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.1] · 2020-10-30
### 🔧 Fixed
- Include `requirements.txt` in MANIFEST.in (by [Clemens Brunner](https://github.com/cbrnr))

## [0.6.0] · 2020-10-30
### ✨ Added
- Add option to convert events to annotations ([#166](https://github.com/cbrnr/mnelab/pull/166) by [Alberto Barradas](https://github.com/abcsds))
- Retain annotation descriptions when converting to events ([#170](https://github.com/cbrnr/mnelab/pull/170) by [Alberto Barradas](https://github.com/abcsds) and [Clemens Brunner](https://github.com/cbrnr))
- Add support for basic ERDS maps ([#174](https://github.com/cbrnr/mnelab/pull/174) by [Clemens Brunner](https://github.com/cbrnr))
- Add syntax highlighting in history dialog ([#179](https://github.com/cbrnr/mnelab/pull/179) by [Clemens Brunner](https://github.com/cbrnr))
- Add copy to clipboard in history dialog ([#180](https://github.com/cbrnr/mnelab/pull/180) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Required dependencies are now listed only in one place (requirements.txt) ([#172](https://github.com/cbrnr/mnelab/pull/172) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Show correct signal length in seconds ([#168](https://github.com/cbrnr/mnelab/pull/168) by [Clemens Brunner](https://github.com/cbrnr))
- Fix export functionality ([#177](https://github.com/cbrnr/mnelab/pull/177) by [Guillaume Dollé](https://github.com/gdolle) and [Clemens Brunner](https://github.com/cbrnr))

## [0.5.7] · 2020-07-13
### 🔧 Fixed
- Include missing icons in package ([#158](https://github.com/cbrnr/mnelab/pull/158) by [Clemens Brunner](https://github.com/cbrnr))

## [0.5.6] · 2020-06-12
### ✨ Added
- Add support for automatic light/dark mode switching on macOS ([#152](https://github.com/cbrnr/mnelab/pull/152) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix bug that prevented exporting data ([#156](https://github.com/cbrnr/mnelab/pull/156) by [Clemens Brunner](https://github.com/cbrnr))

## [0.5.5] · 2020-06-03
### ✨ Added
- Add support for appending continuous raw data ([#108](https://github.com/cbrnr/mnelab/pull/108) by Lukas Stranger and [Clemens Brunner](https://github.com/cbrnr))
- Add support for appending epoched data ([#135](https://github.com/cbrnr/mnelab/pull/135) by Lukas Stranger)
- Add support for NIRS data and conversion to optical density and hemoglobin ([#145](https://github.com/cbrnr/mnelab/pull/145) by [Robert Luke](https://github.com/rob-luke) and [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Use [QtPy](https://github.com/spyder-ide/qtpy) to support both PyQt5 and PySide2 ([#118](https://github.com/cbrnr/mnelab/pull/118) by [Clemens Brunner](https://github.com/cbrnr))
- Remove resource file and include icons directly ([#125](https://github.com/cbrnr/mnelab/pull/125) by [Clemens Brunner](https://github.com/cbrnr))
- Improve internal logic of the ICA dialog ([#136](https://github.com/cbrnr/mnelab/pull/136) by Lukas Stranger and [Clemens Brunner](https://github.com/cbrnr))
- Remove Pebble again and use `multiprocessing.Pool` ([#140](https://github.com/cbrnr/mnelab/pull/140) by [Clemens Brunner](https://github.com/cbrnr))
- Require MNE ≥ 0.20 ([#146](https://github.com/cbrnr/mnelab/pull/146) by [Clemens Brunner](https://github.com/cbrnr))
- Add function `utils.has_locations` to determine if channel locations are available ([#147](https://github.com/cbrnr/mnelab/pull/147) by [Clemens Brunner](https://github.com/cbrnr))
- Refactor readers and writers ([#148](https://github.com/cbrnr/mnelab/pull/148) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix loading of BrainVision files that have an extension other than .eeg ([#142](https://github.com/cbrnr/mnelab/pull/142) by [Clemens Brunner](https://github.com/cbrnr))

## [0.5.3] · 2020-02-03
### ✨ Added
- Add history for setting reference ([#100](https://github.com/cbrnr/mnelab/pull/100) by [Clemens Brunner](https://github.com/cbrnr))
- Add history for setting montage, switching/duplicating data sets, plot PSD, and plotting data with events ([#109](https://github.com/cbrnr/mnelab/pull/109) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- Use environment markers in `setup.py` for `install_requires` ([#105](https://github.com/cbrnr/mnelab/pull/105) by [Clemens Brunner](https://github.com/cbrnr))
- Bump required minimum MNE version to 0.19 ([#107](https://github.com/cbrnr/mnelab/pull/107) by [Clemens Brunner](https://github.com/cbrnr))
- Spawn ICA process pool via `Pebble` instead of `multiprocessing` to avoid Python segfaulting on macOS `conda` installations ([#119](https://github.com/cbrnr/mnelab/pull/119) by [Richard Höchenberger](https://github.com/hoechenberger))

### 🔧 Fixed
- Fix blurry icons on macOS HiDPI screens ([#102](https://github.com/cbrnr/mnelab/pull/102) by [Clemens Brunner](https://github.com/cbrnr))
- Use `mne.channels.make_standard_montage` instead of deprecated `mne.channels.read_montage` ([#107](https://github.com/cbrnr/mnelab/pull/107) by [Clemens Brunner](https://github.com/cbrnr))
- Ensure MNELAB is run using a "framework build" of Python on `conda` installations on macOS ([#119](https://github.com/cbrnr/mnelab/pull/119) by [Richard Höchenberger](https://github.com/hoechenberger))

## [0.5.2] · 2019-10-30
### 🔧 Fixed
- Fix multiprocessing runtime error (context has already been set) ([#98](https://github.com/cbrnr/mnelab/pull/98) by [Clemens Brunner](https://github.com/cbrnr))

## [0.5.1] · 2019-10-24
### 🔧 Fixed
- Remove binary wheel on PyPI because of a macOS-only package dependency ([#95](https://github.com/cbrnr/mnelab/pull/95) by [Clemens Brunner](https://github.com/cbrnr))

## [0.5.0] · 2019-10-23
### ✨ Added
- MNELAB is now shown as an app name in the menu bar on macOS ([#83](https://github.com/cbrnr/mnelab/pull/83) by [Clemens Brunner](https://github.com/cbrnr))
- The About dialog now lists all package dependencies ([#88](https://github.com/cbrnr/mnelab/pull/88) by [Clemens Brunner](https://github.com/cbrnr))
- Added a dialog (File – Show Information) that shows XDF meta information (stream headers and footers) ([#92](https://github.com/cbrnr/mnelab/pull/92) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fixed dropping XDF files on MNELAB and loading XDF files without channel labels ([#86](https://github.com/cbrnr/mnelab/pull/86) by [Clemens Brunner](https://github.com/cbrnr))
- Disable XDF streams of type string in selection dialog ([#90](https://github.com/cbrnr/mnelab/pull/90) by [Clemens Brunner](https://github.com/cbrnr))

## [0.4.0] · 2019-09-04
### ✨ Added
- Add MNELAB logo to About dialog (by [Clemens Brunner](https://github.com/cbrnr))
- Export data is split into submenus with a separate entry for each supported export format ([#66](https://github.com/cbrnr/mnelab/pull/66) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for exporting to BrainVision files ([#68](https://github.com/cbrnr/mnelab/pull/68) and [#75](https://github.com/cbrnr/mnelab/pull/75) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for loading .fif.gz files ([#74](https://github.com/cbrnr/mnelab/pull/74) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for loading Neuroscan .cnt, EGI Netstation .mff, and Nexstim eXimia .nxe file formats ([#77](https://github.com/cbrnr/mnelab/pull/77) by [Clemens Brunner](https://github.com/cbrnr))
- Add support for cropping data ([#78](https://github.com/cbrnr/mnelab/pull/78) by [Clemens Brunner](https://github.com/cbrnr))

### 🌀 Changed
- The internally used ``have`` dictionary now contains version numbers for existing modules ([#76](https://github.com/cbrnr/mnelab/pull/76) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Correctly report file size for BrainVision data ([#69](https://github.com/cbrnr/mnelab/pull/69) by [Clemens Brunner](https://github.com/cbrnr))
- Retain events when creating epochs ([#73](https://github.com/cbrnr/mnelab/pull/73) by [Clemens Brunner](https://github.com/cbrnr))
- Better handling of file extensions (especially when there are multiple extensions such as .fif.gz) ([#74](https://github.com/cbrnr/mnelab/pull/74) by [Clemens Brunner](https://github.com/cbrnr))

## [0.3.0] · 2019-08-13
### ✨ Added
- Add option to interpolate bad channels ([#55](https://github.com/cbrnr/mnelab/pull/55) by [Victor Férat](https://github.com/vferat))
- Add dialog to show the command history ([#58](https://github.com/cbrnr/mnelab/pull/58) by [Clemens Brunner](https://github.com/cbrnr))
- Add history when changing channel properties (e.g. bads, channel names, channel types) ([#59](https://github.com/cbrnr/mnelab/pull/59) by [Clemens Brunner](https://github.com/cbrnr))
- Add toolbar ([#61](https://github.com/cbrnr/mnelab/pull/61) by [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Update view when all bads have been deselected in channel properties dialog (by [Clemens Brunner](https://github.com/cbrnr))
- Fix visual glitch in info widget when showing error dialogs ([#57](https://github.com/cbrnr/mnelab/pull/57) by [Clemens Brunner](https://github.com/cbrnr))

## [0.2.0] · 2019-07-11
### ✨ Added
- Show version number in About dialog ([#28](https://github.com/cbrnr/mnelab/pull/28) by [Clemens Brunner](https://github.com/cbrnr))
- Add "Apply ICA" to Tools menu that allows users to apply a fitted ICA solution to the current dataset ([#43](https://github.com/cbrnr/mnelab/pull/43) by [Victor Férat](https://github.com/vferat))
- Plot raw shows the dataset name in the title (instead of "Raw data") (by [Clemens Brunner](https://github.com/cbrnr))
- Add option to convert annotations to events ([#50](https://github.com/cbrnr/mnelab/pull/50) by [Clemens Brunner](https://github.com/cbrnr))
- Enable epoching of continuous data ([#45](https://github.com/cbrnr/mnelab/pull/45) by [Tanguy Vivier](https://github.com/TyWR) and [Clemens Brunner](https://github.com/cbrnr))

### 🔧 Fixed
- Fix crash when no channel labels are present in XDF file (by [Clemens Brunner](https://github.com/cbrnr))
- Fix crash when opening a file from the Recent menu that doesn't exist anymore ([#37](https://github.com/cbrnr/mnelab/pull/37) by [Clemens Brunner](https://github.com/cbrnr))
- Fix crash when opening a BrainVision VHDR file where the EEG and/or VMRK file(s) are missing ([#46](https://github.com/cbrnr/mnelab/pull/46) by [Clemens Brunner](https://github.com/cbrnr))
- Fix crash when dropping channels (when using MNE < 0.19) ([#49](https://github.com/cbrnr/mnelab/pull/49) by [Clemens Brunner](https://github.com/cbrnr))
- Fix crash when importing annotations ([#54](https://github.com/cbrnr/mnelab/pull/54) by [Clemens Brunner](https://github.com/cbrnr))

## [0.1.0] · 2019-06-27
### ✨ Added
- Initial release (by [Clemens Brunner](https://github.com/cbrnr))
