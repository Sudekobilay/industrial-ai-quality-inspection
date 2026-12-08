# Dataset Policy

## Current status

No dataset is included or downloaded by this repository foundation. Dataset acquisition is planned for M1a, not Phase 0.

## MVTec AD

The consolidated project plan identifies MVTec AD as CC BY-NC-SA 4.0. It is the accepted primary dataset, with `metal_nut` as the initial category. Verify the licence and dataset details against the official source at acquisition time and retain attribution. The project code's MIT licence does not relicense MVTec AD or any other data.

Commercial usability of models trained on MVTec AD data must not be assumed from the code's MIT licence or from access to the dataset. Dataset and model licensing must be evaluated separately according to their applicable terms.

Official source: <https://www.mvtec.com/company/research/datasets/mvtec-ad>

When acquired in M1a, record the source URL, licence, download date, checksums, citation, and verified file counts. Do not commit images, masks, derived image files, or dataset copies. Publish split identifiers, seed, and manifest hash rather than copies of data.

## Storage boundary

Keep downloaded data outside the Git repository in the sibling `insp-data/` workspace directory. Runs, bundles, and later blob data also remain outside Git. The data-root environment variable and `.env.example` are deferred to M1a, when the first environment variable is introduced.

Other datasets listed in the project plan remain postponed; check their licence status again before any future use.
