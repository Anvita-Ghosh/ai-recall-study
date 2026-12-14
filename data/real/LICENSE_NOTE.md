# REAL data: license and provenance note

Dataset: Penn Electrophysiology of Encoding and Retrieval Study (PEERS),
OpenNeuro ds004395, version 2.0.0, doi:10.18112/openneuro.ds004395.v2.0.0.
Authors (from the dataset's dataset_description.json): Kahana, M. J.,
Rudoler, J. H., Lohnas, L. J., Healey, K., Aka, A., Broitman, A., Crutchley,
E., Crutchley, P., Alm, K. H., Katerman, B. S., Miller, N. E., Kuhn, J. R.,
Li, Y., Long, N. M., Miller, J., Paron, M. D., Pazdera, J. K., Pedisich, I.,
Weidemann, C. T.

License: CC0 (public domain dedication), as stated in dataset_description.json.
Accessed: 2026-12-14 from https://s3.amazonaws.com/openneuro.org/ds004395/
Identifiers: pseudonymous subject codes; age, sex, handedness. Session
timestamps are reduced to day offsets by src/fetch_peers.py.

Collected by others for a different purpose (EEG correlates of free recall).
It contains no AI condition.

Nothing from the raw dataset is committed to this repository. Run
`python src/fetch_peers.py` to download the behavioural files (~225 MB) into
data/real/raw/ and rebuild peers_lists.csv and peers_sessions.csv; compare
with CHECKSUMS.sha256.
