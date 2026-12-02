# Use of force data codebook

Authors of this codebook: Urwa Irfan, Melanie T. Huynh, Anh Tran

Updated November 28, 2026.

*The descriptions below are based on our interpretation of the original field names and our experience during the cleaning and preprocessing phase of the dataset.*

This is a codebook for the `data\clean\use_of_force_data.csv`, explored using `scripts\force_data_eda.ipynb` and cleaned using `force_data_processing.ipynb`. The raw data comes from the Berkeley Police Department's Transparency Hub and is described below:

| **File Name** | **Data Name** | **Source** | **Data Structure** |
|----|----|----|----|
|`use_of_force.csv`|Berkeley PD - Use of Force Data (2021 – 2026)|[Link](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/datasets/589c81d7e33f49748525c9c9df751ab7/about)|CSV|

This dataset is structured in **long format** (`Incident × Subject × Force Action`), filtered to incidents occurring within the City of Berkeley between `2021-03-01` and `2026-04-30` (7,530 rows across 1,561 unique incidents , 5,851 unique force actions**, and 1,541 unique subjects). In multi-subject or multi-action incidents, subject records repeat across each force action and force actions repeat across each subject on scene; analyses should deduplicate by `use_of_force_number` (for action-level counts) or `(incident_number, subject_incident_number)` (for subject-level counts).

`NaN` types do exist as entries in the dataset and are interpreted as missing values (raw `"Unknown"` and `"Not Appl"` strings were standardized to `NaN` during preprocessing). Columns marked with * have a longer list of categories, noted at the end of this file.

| **Column Title** | **Data Type** | **Data Description** |
|----|----|----|
| `occurred_date` | `string` | Date and timestamp of the incident standardized to UTC, in the format `%Y-%m-%d %H:%M:%S+00`. |
| `block_address` | `string` | Hundred-block street address where the incident occurred (e.g., `200 Block of Marina`). `NaN` if unrecorded. |
| `city` | `string` | City where the incident occurred, filtered strictly to `Berkeley`. |
| `incident_number` | `integer` | Unique numeric ID assigned by Berkeley PD to a police event/incident where force occurred. |
| `subject_incident_number` | `integer` | Unique numeric ID for an individual subject involved in an incident. `NaN` in 31 rows (across 12 incidents) where no subject was detained or identified. |
| `sex` | `string` | Recorded sex of the subject, with 3 categories: `Male`, `Female`, `Non-Binary`. `NaN` if unknown/unrecorded. |
| `race` | `string` | Recorded race/ethnicity of the subject, with 8 categories: `Black`, `White`, `Hispanic`, `Asian`, `Bi-Racial`, `Indian`, `Native American`, `Other`. `NaN` if unknown/unrecorded. |
| `subject_role*` | `string` | Initial role or status of the subject in the incident as recorded by Berkeley PD (e.g., `Arrested`, `Suspect`, `Involved Party`, `Witness`, `Reporting Party`). `NaN` if unknown. |
| `subject_age` | `integer` | Recorded age of the subject in years. `NaN` if unknown/unrecorded. |
| `use_of_force_number` | `integer` | Unique numeric ID for a single deployed force technique by an officer during an incident. |
| `officer_incident_number` | `integer` | Unique numeric ID identifying the officer deploying the force action within the incident. |
| `officer_role*` | `string` | Role of the officer deploying the force action (e.g., `Primary Officer`, `Cover Officer`, `Supervisor`). `NaN` if unrecorded. |
| `use_of_force_level` | `string` | Berkeley PD's 4-tier force severity classification, with 4 categories: `Level 1` (lowest; control holds, grabs, bodyweight), `Level 2` (takedowns, pointed firearms), `Level 3` (strikes, impact weapons, less-lethal), and `Level 4` (highest; officer-involved shooting). Matches the `Level X` prefix in `use_of_force_type` 100% of the time. `NaN` if marked `Not Appl` (8 rows). |
| `use_of_force_type*` | `string` | Specific physical technique or weapon deployed by the officer, including its severity prefix (e.g., `Level 1 Grab`, `Level 2 Handgun Pointed`). Raw spelling (`Levle 3`) and spacing (`Bodyweight`) inconsistencies standardized during cleaning. `NaN` if marked `Not Appl`. |
| `subject_arrested` | `string` | Outcome indicator recording whether the subject was arrested during the incident, with 2 categories: `Yes`, `No`. |
| `use_of_force_reason*` | `string` | Observable justification for deploying force (e.g., `Effect an Arrest`, `5150 Detention`, `Resisting Arrest`, `Fleeing`, `Reported as Armed`, `Combative`). `NaN` if unrecorded. |
| `subject_altered_state*` | `string` | Officer-recorded indicator of whether the subject appeared to be under the influence of substances or experiencing a behavioral crisis (e.g., `None detected`, `Alcohol`). `NaN` if unknown/unrecorded. |
| `non_berkeley_address` | `bool` | Boolean indicating whether the incident address fell outside Berkeley |
| `force_level_num` | `integer` | Derived numeric encoding of `use_of_force_level` (`1`, `2`, `3`, `4`), created for severity ordering and incident-level aggregation. `NaN` if `use_of_force_level` is `NaN`. |
| `force_technique` | `string` | Derived force technique name with the `Level X ` prefix stripped from `use_of_force_type` (e.g., `Grab`, `Control Hold PCT`, `Body Weight`). `NaN` if `use_of_force_type` is `NaN`. |
| `subject_arrested_bool` | `bool` | Derived boolean encoding of `subject_arrested` (`True` if `Yes`, `False` if `No`). |
| `n_subjects_in_incident` | `integer` |  Derived count of unique `subject_incident_number` values associated with the `incident_number` (`1` for single-subject encounters; `>1` for multi-subject cross-joined encounters; `0` when `subject_incident_number` is `NaN`). |
| `LocationType` | `string` | Standardized spatial classification: `block`, `intersection`, `address`, `coordinates`, or `other`. `coordinates` indicates a recognized embedded coordinate pair or usable supplied coordinates without location text. `other` includes unsupported descriptions and rows whose coordinates remain unresolved. | 
| `NormalizedLocation` | `string` | Normalized input location description used for spatial processing. Text is uppercased, extra whitespace is removed, blocks use `NUMBER BLOCK OF STREET`, and intersections use `STREET & STREET`. Recognized embedded coordinates use `latitude;longitude`. |
| `Latitude` | `float` | Final decimal latitude under the WGS84/EPSG:4326 coordinate convention. A usable supplied coordinate pair is retained; otherwise an accepted geocoder result or recognized embedded pair supplies the coordinates. `NaN` if no coordinate pair is accepted. |
| `Longitude` | `float` | Final decimal longitude paired with `Latitude`, under the WGS84/EPSG:4326 coordinate convention. Uses the same coordinate-selection rules as `Latitude`. `NaN` if no coordinate pair is accepted. |

`subject_role` categories (7 total):

- Arrested
- Involved Party
- Other Party
- Refused to Identify Self
- Reporting Party
- Suspect
- Witness

`officer_role` categories (8 total):

- Booking Officer
- Cover Officer
- FTO
- Primary Officer
- Supervisor
- Trainee
- Watch Commander
- Witness Officer

`use_of_force_type` categories (39 total):

- Level 1 Body Weight
- Level 1 Control Hold PCT
- Level 1 Grab
- Level 1 Leverage
- Level 1 Lowered TGSP
- Level 1 Push
- Level 1 Strike/Kick
- Level 1 Takedown
- Level 2 Body Weight
- Level 2 Control Hold PCT
- Level 2 Firearm DNP
- Level 2 Firearm Pointed
- Level 2 Grab
- Level 2 Handgun DNP
- Level 2 Handgun Pointed
- Level 2 Leverage
- Level 2 Pressure Point
- Level 2 Push
- Level 2 Rifle Pointed
- Level 2 Shotgun Pointed
- Level 2 Slung Rifle DNP
- Level 2 Strike/Kick
- Level 2 Takedown
- Level 3 Body Weight
- Level 3 Control Hold PCT
- Level 3 Firearm Pointed
- Level 3 Grab
- Level 3 Handgun DNP
- Level 3 Handgun Pointed
- Level 3 Impact Weapon
- Level 3 Less than Lethal
- Level 3 Leverage
- Level 3 OC
- Level 3 Personal Body W
- Level 3 Push
- Level 3 Rifle Pointed
- Level 3 Strike/Kick
- Level 3 Takedown
- Level 4 OIS

`use_of_force_reason` categories (18 total):

- 5150 Detention
- Assault on Citizen
- Assault on Officer
- Block Search
- Brandishing a Weapon
- Clearing Outdoor Area
- Clearing a Structure
- Clearing a Vehicle
- Combative
- Damaging Property
- Effect an Arrest
- Fleeing
- Forced DUI Blood Draw
- Perceived as Armed
- Reported as Armed
- Resisting Arrest
- Resisting DNA Buccal Swab
- Resisting Jail Transfer

`subject_altered_state` categories (7 total):

- Alchohol
- Alchohol and unknown drugs
- Alcohol
- Alcohol and unknown drugs
- Mentally unstable
- None detected
- Unknown Drugs
